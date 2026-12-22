#!/usr/bin/env python3
# Generated from dated Verizon facts, as of 2017-08-04.

TICKER = 'VZ'
COMPANY = 'Verizon Communications Inc.'
EXCHANGE = 'NYSE'
AS_OF = '2017-08-04'
PRICE_DATE = '2017-08-04'
METHODOLOGY = 'house v2 (EPP-distance adjustment), 6-section format, retro method r2, Verizon rule T'
SOURCES = [{'id': 'MERGER', 'published': '2000-09-13', 'title': 'Verizon 8-K/A filed 2000-09-13', 'accepted': 'accepted 2000-09-13 (EDGAR gives the date only; treated as before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000095013400007863/0000950134-00-007863.txt', 'supports': 'Merger-era comparative figures and issuer results before special items.'}, {'id': 'K2000', 'published': '2001-03-23', 'title': 'Verizon FY2000 10-K405', 'accepted': 'accepted 2001-03-23 (EDGAR gives the date only; treated as before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000095010901000760/0000950109-01-000760.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'K2001', 'published': '2002-03-20', 'title': 'Verizon FY2001 10-K', 'accepted': 'accepted 2002-03-20 (EDGAR gives the date only; treated as before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000095010902001438/0000950109-02-001438.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'K2002', 'published': '2003-03-14', 'title': 'Verizon FY2002 10-K', 'accepted': 'accepted 2003-03-14 14:12 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000095013403003953/0000950134-03-003953.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'B2000', 'published': '2001-02-01', 'title': 'Verizon 8-K filed 2001-02-01', 'accepted': 'accepted 2001-02-01 (EDGAR gives the date only; treated as before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000095013401000656/0000950134-01-000656.txt', 'supports': 'Merger-era comparative figures and issuer results before special items.'}, {'id': 'K2003', 'published': '2004-03-12', 'title': 'Verizon FY2003 10-K', 'accepted': 'accepted 2004-03-12 14:13 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312504040305/0001193125-04-040305.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'B2001', 'published': '2002-02-01', 'title': 'Verizon 8-K filed 2002-02-01', 'accepted': 'accepted 2002-02-01 (EDGAR gives the date only; treated as before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000095013402000735/0000950134-02-000735.txt', 'supports': 'Merger-era comparative figures and issuer results before special items.'}, {'id': 'K2004', 'published': '2005-03-14', 'title': 'Verizon FY2004 10-K', 'accepted': 'accepted 2005-03-14 12:13 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312505049044/0001193125-05-049044.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'B2002', 'published': '2003-01-29', 'title': 'Verizon 8-K filed 2003-01-29', 'accepted': 'accepted 2003-01-29 11:49 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000095013403001165/0000950134-03-001165.txt', 'supports': 'Merger-era comparative figures and issuer results before special items.'}, {'id': 'K2005', 'published': '2006-03-15', 'title': 'Verizon FY2005 10-K', 'accepted': 'accepted 2006-03-14 16:16 ET (after the close), so dated the next trading day', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312506053710/0001193125-06-053710.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'B2003', 'published': '2004-01-29', 'title': 'Verizon 8-K filed 2004-01-29', 'accepted': 'accepted 2004-01-29 07:01 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000095013404000836/0000950134-04-000836.txt', 'supports': 'Merger-era comparative figures and issuer results before special items.'}, {'id': 'K2006', 'published': '2007-03-01', 'title': 'Verizon FY2006 10-K', 'accepted': 'accepted 2007-03-01 14:23 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312507044126/0001193125-07-044126.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'B2004', 'published': '2005-01-27', 'title': 'Verizon 8-K filed 2005-01-27', 'accepted': 'accepted 2005-01-27 08:21 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312505012767/0001193125-05-012767.txt', 'supports': 'Merger-era comparative figures and issuer results before special items.'}, {'id': 'B2005', 'published': '2006-01-26', 'title': 'Verizon 8-K filed 2006-01-26', 'accepted': 'accepted 2006-01-26 08:03 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312506012332/0001193125-06-012332.txt', 'supports': 'Merger-era comparative figures and issuer results before special items.'}, {'id': 'Q4_2006', 'published': '2007-01-29', 'title': 'Verizon Q4 FY2006 results (earnings release)', 'accepted': 'accepted 2007-01-29 07:38 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312507014634/0001193125-07-014634.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'Q4_2007', 'published': '2008-01-28', 'title': 'Verizon Q4 FY2007 results (earnings release)', 'accepted': 'accepted 2008-01-28 07:56 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312508012808/0001193125-08-012808.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'K2007', 'published': '2008-02-29', 'title': 'Verizon FY2007 10-K', 'accepted': 'accepted 2008-02-28 17:18 ET (after the close), so dated the next trading day', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312508042027/0001193125-08-042027.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'Q4_2008', 'published': '2009-01-27', 'title': 'Verizon Q4 FY2008 results (earnings release)', 'accepted': 'accepted 2009-01-27 07:43 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312509011571/0001193125-09-011571.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'K2008', 'published': '2009-02-25', 'title': 'Verizon FY2008 10-K', 'accepted': 'accepted 2009-02-24 17:25 ET (after the close), so dated the next trading day', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312509036349/0001193125-09-036349.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'R20091102', 'published': '2009-11-03', 'title': 'Verizon 8-K filed 2009-11-02', 'accepted': 'accepted 2009-11-02 17:12 ET (after the close), so dated the next trading day', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312509220579/0001193125-09-220579.txt', 'supports': 'Historical financial schedules and the effect of changes in segment or expense presentation.'}, {'id': 'K2009', 'published': '2010-02-26', 'title': 'Verizon FY2009 10-K', 'accepted': 'accepted 2010-02-26 08:02 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312510041685/0001193125-10-041685.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'R20101229', 'published': '2010-12-30', 'title': 'Verizon 8-K filed 2010-12-29', 'accepted': 'accepted 2010-12-29 16:58 ET (after the close), so dated the next trading day', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312510290314/0001193125-10-290314.txt', 'supports': 'Historical financial schedules and the effect of changes in segment or expense presentation.'}, {'id': 'K2010', 'published': '2011-02-28', 'title': 'Verizon FY2010 10-K', 'accepted': 'accepted 2011-02-28 14:32 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312511049476/0001193125-11-049476.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'K2011', 'published': '2012-02-24', 'title': 'Verizon FY2011 10-K', 'accepted': 'accepted 2012-02-24 15:10 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312512077846/0001193125-12-077846.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'Q4_2009', 'published': '2010-01-26', 'title': 'Verizon Q4 FY2009 results (earnings release)', 'accepted': 'accepted 2010-01-26 08:00 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312510012517/0001193125-10-012517.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'K2012', 'published': '2013-02-26', 'title': 'Verizon FY2012 10-K', 'accepted': 'accepted 2013-02-26 10:36 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312513075713/0001193125-13-075713.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'R20100910', 'published': '2010-09-13', 'title': 'Verizon 8-K filed 2010-09-10', 'accepted': 'accepted 2010-09-10 16:27 ET (after the close), so dated the next trading day', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312510208126/0001193125-10-208126.txt', 'supports': 'Historical financial schedules and the effect of changes in segment or expense presentation.'}, {'id': 'R20110121', 'published': '2011-01-21', 'title': 'Verizon 8-K filed 2011-01-21', 'accepted': 'accepted 2011-01-21 07:34 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312511011532/0001193125-11-011532.txt', 'supports': 'Historical financial schedules and the effect of changes in segment or expense presentation.'}, {'id': 'Q4_2010', 'published': '2011-01-25', 'title': 'Verizon Q4 FY2010 results (earnings release)', 'accepted': 'accepted 2011-01-25 06:30 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312511013427/0001193125-11-013427.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'K2013', 'published': '2014-02-28', 'title': 'Verizon FY2013 10-K', 'accepted': 'accepted 2014-02-27 16:47 ET (after the close), so dated the next trading day', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312514073266/0001193125-14-073266.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'G20110127', 'published': '2011-01-28', 'title': 'Verizon FY2011 outlook filed 2011-01-27', 'accepted': 'accepted 2011-01-27 16:05 ET (after the close), so dated the next trading day', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312511015961/0001193125-11-015961.txt', 'supports': 'Issuer guidance and scope of the published target.'}, {'id': 'Q4_2011', 'published': '2012-01-24', 'title': 'Verizon Q4 FY2011 results (earnings release)', 'accepted': 'accepted 2012-01-24 07:48 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312512021066/0001193125-12-021066.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'K2014', 'published': '2015-02-23', 'title': 'Verizon FY2014 10-K', 'accepted': 'accepted 2015-02-23 13:10 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312515057710/0001193125-15-057710.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'Q4_2012', 'published': '2013-01-22', 'title': 'Verizon Q4 FY2012 results (earnings release)', 'accepted': 'accepted 2013-01-22 06:28 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312513018168/0001193125-13-018168.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'K2015', 'published': '2016-02-23', 'title': 'Verizon FY2015 10-K', 'accepted': 'accepted 2016-02-23 15:09 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312516473367/0001193125-16-473367.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'R20160729', 'published': '2016-07-29', 'title': 'Verizon 8-K filed 2016-07-29', 'accepted': 'accepted 2016-07-29 14:22 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312516664170/0001193125-16-664170.txt', 'supports': 'Historical financial schedules and the effect of changes in segment or expense presentation.'}, {'id': 'Q4_2013', 'published': '2014-01-21', 'title': 'Verizon Q4 FY2013 results (earnings release)', 'accepted': 'accepted 2014-01-21 07:35 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312514015206/0001193125-14-015206.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'K2016', 'published': '2017-02-21', 'title': 'Verizon FY2016 10-K', 'accepted': 'accepted 2017-02-21 15:21 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312517050292/0001193125-17-050292.txt', 'supports': 'Annual consolidated accounts, selected data where provided and business risks.'}, {'id': 'Q4_2014', 'published': '2015-01-22', 'title': 'Verizon Q4 FY2014 results (earnings release)', 'accepted': 'accepted 2015-01-22 07:14 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312515016804/0001193125-15-016804.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'Q4_2015', 'published': '2016-01-21', 'title': 'Verizon Q4 FY2015 results (earnings release)', 'accepted': 'accepted 2016-01-21 07:10 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312516433999/0001193125-16-433999.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'R20160628', 'published': '2016-06-28', 'title': 'Verizon 8-K filed 2016-06-28', 'accepted': 'accepted 2016-06-28 07:50 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312516633746/0001193125-16-633746.txt', 'supports': 'Historical financial schedules and the effect of changes in segment or expense presentation.'}, {'id': 'Q4_2016', 'published': '2017-01-24', 'title': 'Verizon Q4 FY2016 results (earnings release)', 'accepted': 'accepted 2017-01-24 07:07 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312517015837/0001193125-17-015837.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'Q2_2017', 'published': '2017-07-27', 'title': 'Verizon Q2 FY2017 results (earnings release)', 'accepted': 'accepted 2017-07-27 06:32 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312517237279/0001193125-17-237279.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'R2_2017', 'published': '2017-08-03', 'title': 'Verizon Q2 FY2017 10-Q', 'accepted': 'accepted 2017-08-03 13:47 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312517247167/0001193125-17-247167.txt', 'supports': 'Both income statement columns checked against the earnings release.'}, {'id': 'Q1_2017', 'published': '2017-04-20', 'title': 'Verizon Q1 FY2017 results (earnings release)', 'accepted': 'accepted 2017-04-20 07:33 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312517129739/0001193125-17-129739.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'R1_2017', 'published': '2017-04-27', 'title': 'Verizon Q1 FY2017 10-Q', 'accepted': 'accepted 2017-04-27 12:13 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312517141799/0001193125-17-141799.txt', 'supports': 'Both income statement columns checked against the earnings release.'}, {'id': 'C20170601', 'published': '2017-06-02', 'title': 'Verizon dividend declaration 2017-06-01', 'url': 'https://www.verizon.com/about/investors/dividend-history', 'supports': 'Board declaration date and cash amount per share.', 'declared': '2017-06-01', 'accepted': 'declared 2017-06-01 with no time of day; enters the next trading session (2017-06-02)'}, {'id': 'D2008', 'published': '2008-04-01', 'title': 'FairPoint distribution', 'accepted': 'accepted 2008-03-31 16:37 ET (after the close), so dated the next trading day', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312508071174/0001193125-08-071174.txt', 'supports': 'Completion and regular-way trading. Existing common shares continue unchanged.'}, {'id': 'D2010', 'published': '2010-07-01', 'title': 'Frontier distribution', 'accepted': 'accepted 2010-07-01 10:33 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312510152205/0001193125-10-152205.txt', 'supports': 'Completion and regular-way trading. Existing common shares continue unchanged.'}, {'id': 'E20090109', 'published': '2009-01-12', 'title': 'Verizon transaction or reorganization filed 2009-01-09', 'accepted': 'accepted 2009-01-09 16:39 ET (after the close), so dated the next trading day', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312509004119/0001193125-09-004119.txt', 'supports': 'Change in business perimeter, ownership or segment reporting.'}, {'id': 'E20130903', 'published': '2013-09-03', 'title': 'Verizon transaction or reorganization filed 2013-09-03', 'accepted': 'accepted 2013-09-03 06:10 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312513354730/0001193125-13-354730.txt', 'supports': 'Change in business perimeter, ownership or segment reporting.'}, {'id': 'E20140221', 'published': '2014-02-21', 'title': 'Verizon transaction or reorganization filed 2014-02-21', 'accepted': 'accepted 2014-02-21 11:09 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312514062161/0001193125-14-062161.txt', 'supports': 'Change in business perimeter, ownership or segment reporting.'}, {'id': 'E20141208', 'published': '2014-12-09', 'title': 'Verizon transaction or reorganization filed 2014-12-08', 'accepted': 'accepted 2014-12-08 16:28 ET (after the close), so dated the next trading day', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312514436403/0001193125-14-436403.txt', 'supports': 'Change in business perimeter, ownership or segment reporting.'}, {'id': 'E20160401', 'published': '2016-04-01', 'title': 'Verizon transaction or reorganization filed 2016-04-01', 'accepted': 'accepted 2016-04-01 10:55 ET (during market hours)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312516527195/0001193125-16-527195.txt', 'supports': 'Change in business perimeter, ownership or segment reporting.'}, {'id': 'E20170727', 'published': '2017-07-27', 'title': 'Verizon transaction or reorganization filed 2017-07-27', 'accepted': 'accepted 2017-07-27 06:32 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312517237279/0001193125-17-237279.txt', 'supports': 'Change in business perimeter, ownership or segment reporting.'}, {'id': 'Q2_2016', 'published': '2016-07-26', 'title': 'Verizon Q2 FY2016 results (earnings release)', 'accepted': 'accepted 2016-07-26 07:10 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312516657235/0001193125-16-657235.txt', 'supports': 'Current and year-ago results, diluted shares, wireless measures and outlook. December statements include annual comparatives.'}, {'id': 'G20170124', 'published': '2017-01-24', 'title': 'Verizon FY2017 outlook filed 2017-01-24', 'accepted': 'accepted 2017-01-24 07:07 ET (before the open)', 'url': 'https://www.sec.gov/Archives/edgar/data/732712/000119312517015837/0001193125-17-015837.txt', 'supports': 'Issuer guidance and scope of the published target.'}, {'id': 'Y0', 'published': '2017-08-04', 'title': 'Yahoo Finance daily VZ and S&P 500 prices', 'url': 'https://finance.yahoo.com/quote/VZ/history', 'supports': 'Closing price, high and low, realized volatility, beta and historical P/E through the valuation date.'}]
PIT_PROFILE = {'kind': 'DURABLE', 'risk': 2, 'why': 'Verizon bills wireless and fixed connections monthly (FY2016 revenue $126.0bn; Wireless 71%, Wireline 25%); a rival national network is costly to build, but price competition and technology shifts can compress margins. Verizon describes video carried over its networks; a risk to bundled TV is an inference (FY2016 10-K, 2017-02-21: “launch of video streaming products and services”). No dated evidence shows the market repricing Verizon for it. Risk factor, FY2016 10-K (2017-02-21): “…delay full implementation of service offerings or reduce their use of services”.', 'theme_watch': [{'theme': 'STREAMING', 'status': 'company evidence, no market read', 'reason': 'Verizon describes video carried over its networks; a risk to bundled TV is an inference (FY2016 10-K, 2017-02-21: “launch of video streaming products and services”). No dated evidence shows the market repricing Verizon for it.', 'evidence': ['K2016']}], 'evidence': ['K2016']}
FILING_RISK = 'Risk factor, FY2016 10-K (2017-02-21): “…delay full implementation of service offerings or reduce their use of services”.'
REQUIRED_RETURN = 0.15
HORIZON_YEARS = 2
CURRENT_PRICE = 48.91
PE_PCTL = {'p5': 11.6, 'p10': 12.1, 'p25': 13.3, 'median': 15.1, 'p75': 17.0, 'p90': 18.3, 'max': 21.1}
PE_NOW_PCTL = 51
WINDOW_LABEL = '10-yr'
YEARLY_MIN_PE = [('2007', 17.0, '2007-08-16'), ('2008', 9.9, '2008-10-24'), ('2009', 10.9, '2009-03-09'), ('2010', 12.1, '2010-05-26'), ('2011', 15.4, '2011-08-08'), ('2012', 16.4, '2012-04-10'), ('2013', 14.6, '2013-01-16'), ('2014', 13.6, '2014-12-15'), ('2015', 10.7, '2015-10-02'), ('2016', 13.8, '2016-01-13'), ('2017', 13.4, '2017-07-11')]
VOL_ANNUAL_PCT = 0.172
VOL_BETA = 0.69
VOL_52W_LOW = 42.8
VOL_52W_HIGH = 54.83
REF_LOW = 42.89
REF_LOW_LABEL = 'July'
EPS_NORM = {2007: 2.36, 2008: 2.54, 2009: 2.4, 2010: 2.08, 2011: 2.15, 2012: 2.24, 2013: 2.84, 2014: 3.35, 2015: 3.99, 2016: 3.21}
REVENUE_HIST = {2007: 93.469, 2008: 97.354, 2009: 107.808, 2010: 106.565, 2011: 110.875, 2012: 115.846, 2013: 120.55, 2014: 127.079, 2015: 131.62, 2016: 125.98}
SHARES_HIST = {2007: 2902, 2008: 2849, 2009: 2841, 2010: 2833, 2011: 2839, 2012: 2862, 2013: 2874, 2014: 3981, 2015: 4093, 2016: 4086}
FY_E = 'FY2017E'
FY_E_S = 'FY17E'
FY_H = 'FY2019E'
FY_PREV = 'FY2016'
PREV_FY_MARGIN = 21.47880615970789
CHECK_NET_MARGIN = 10.411224003810128
CHECK_FY = 'FY2016'
CHECK_EPS = 3.21
CHECK_REVENUE_B = 125.98
CHECK_SHARES_B = 4.086
CONS_DIVIDEND = 2.31
VOL_DIVIDEND = 2.31
RULE_T = {'sales_pct': (-4, 1, 6, 27), 'da_bp': (410, 200, -20, -310), 'interest_bp': (220, 90, -40, -80), 'dilution_pct': (8, 4, 1, -1), 'margin_bp': (-660, -340, -10, 680)}
LATEST = {'sales_pct': 0.052404035110709124, 'da_bp': 59.87733119087704, 'interest_bp': 66.93372630755809, 'dilution_pct': 0.04895960832314028, 'margin_bp': 1203.2255860419857, 'margin': 26.947754353803848, 'da_pct': 13.64082755008511, 'interest_pct': 3.987167736021998, 'quarter': 'Q2 FY2017', 'release': '2017-07-27', 'sales_b': 30.548, 'eps_q': 1.07, 'eps_q_prior': 0.17, 'seq_pct': 2.461930636613663}
PREV_SALES = (-7.326474153740947, 'Q1 FY2017')
EPP_TODAY_EPS = 3.21
EPS_LABEL = 'No FY2017 EPS guide; FY2016 EPS reported carried forward'
MULTIPLE_BASIS = 'FY2016 reported EPS carried forward'
FWD_GUIDE = (0.1, 0.1)
FWD_PERIOD = 'Q2 FY2017'
FWD_GUIDE_LABEL = 'Q2 FY2017 reported growth'
FWD_BASIS_SHORT = 'Q2 FY2017 reported growth'
GUIDE_TEXT = 'FY2017 outlook (Q4 FY2016 release, 2017-01-24): “full-year 2017 consolidated adjusted EPS trends to be similar to consolidated revenue trends”. Organic sales and adjusted earnings trends are qualitative. No numeric consolidated revenue outlook; BASE uses Q2 FY2017 revenue growth of +0.1%.'
FY_REVENUE_B = 126.10597999999999
REVENUE_BASE_B = 125.98
FY_REVENUE_LABEL = 'Q2 FY2017 reported growth'
MARGIN_GUIDED = False
FY_MARGIN_BASE = 21.47880615970789
MARGIN_BASIS = 'as reported'
SHARES_DIL_B = 4.087
GROUPS = [('Wireless', 89.186, -2.7203315881326406), ('Wireline', 31.345, -2.3337695519411783), ('Corporate and eliminations', 5.449, 'Reconciling line, not a segment: $5.45bn in FY2016 vs $7.85bn in FY2015')]
GROUPS_BASIS = 'FY2016 segment revenue weights including eliminations'
EPS_STEP_NOTES = {2010: 'a change of basis: FY2010’s $2.08 also removes businesses divested in 2010, FY2009’s $2.40 does not', 2016: 'a change of basis: FY2016 is reported EPS, FY2015 is before special items'}
NEXT_PRINT = 'Q3 FY2017 release (late October)'
NEXT_PRINT_EPS = '; no numeric FY2017 EPS guide'
SHARE_GAIN_TEXT = 'Franchise: Retail postpaid churn 0.94% in Q2 FY2017; FY2016 revenue $126.0bn, -4.3% on FY2015'
WIRELESS_READ = 'Retail postpaid churn 0.94% in Q2 FY2017 (release, 2017-07-27): +0 bp vs Q2 FY2016 and -21 bp vs Q1 FY2017 on the same measure.'
BALANCE_TEXT = 'Debt service only (the fact sheet has no balance-sheet data): Q2 FY2017 interest $1,218m, 4.0% of revenue (+66.9bp YoY)'
REVENUE_TEXT = 'FY2016 EPS is reported, $3.21; no full-year figure before special items has been published yet. Prices before the FairPoint (2008-04-01) and Frontier (2010-07-02) distributions are used as traded, without the vendor’s distribution adjustment, where the year’s EPS includes the distributed business. FY2010 EPS excludes the business distributed to Frontier (8-K, 2011-01-28), so those years’ days use the adjusted price: one perimeter for each P/E reading. 8-K, 2016-04-01: The Frontier landline sale changes wireline comparisons. Verizon shareholders receive no new stock from this sale. 8-K, 2017-07-27: The sale of data centers and the acquisition of Yahoo affect year-ago comparisons.'
QUARTER_TABLE = 'Operating income $8,232m (margin as reported), D&A $4,167m, interest $1,218m (Q2 FY2017 release, 2017-07-27).'
CAPITAL_RETURN = 'quarterly dividend $0.5775 declared 2017-06-01, $2.31 a year'
THEME_FACTORS = [('Streaming opportunity: more video carried on Verizon’s networks (FY2016 10-K: “launch of video streaming products and services”)', 0.2, 0.1), ('Streaming risk: fewer bundled pay-TV subscribers (an inference from the same 10-K)', -0.2, 0.1)]
THEME_SIGNAL_NAME = 'Watch bundled video'
THEME_SIGNAL_TRIGGER = 'Loss of paid video subscribers'
THEME_SUMMARY = 'bundled video on watch without a market read'
CATALYST_3 = '(3) Retail postpaid churn 0.94% in Q2 FY2017 (+0 bp YoY): check whether retention improves as equipment sales and prices change.'
CATALYST_4 = '(4) FY2016 10-K risk — compare wireline volume losses with new wireless connections.'
BASIS_CHECK = []


# ═════════════════════════════════════════════════════════════════════════════
# ENGINE — identical in every retrospective; everything above is dated facts.
# FROZEN RULES (retro method r2): scenario inputs are derived from the facts
# above, never chosen by hand, so no later knowledge can enter through them.
# Telecommunications sibling of ms_engine.py.tmpl. Rules R1-R5, scoring,
# robustness and export are the same. Verizon’s five signals use its own filings.
# ═════════════════════════════════════════════════════════════════════════════
import math

def _cagr(a, b, years):
    return (b / a) ** (1 / years) - 1

def _median(v):
    v = sorted(v); n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2

def _pct_range(lo, hi):
    return f"{lo:+g}%" if lo == hi else f"+{lo:g}-{hi:g}%" if lo >= 0 else f"{lo:+g}% to {hi:+g}%"   # "+6%", "+6-7%", "-1% to +1%"

def _ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"

def _now(v, u):
    return "n/r" if v is None else f"{v:+.1f}{u}"

def _usd(v):
    return f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"    # a loss per share in parentheses, as the filings print it

# Where a rule cannot be measured, use its own bound: BEAR's 0% cap,
# BULL's BASE floor, XBULL's BULL floor, no buyback, and a flat bridge.
_FY = sorted(EPS_NORM)     # a year excluded from the history (a distorted year, method r2) leaves a gap: growth is measured
                            # only between years in it (one-year changes between consecutive years, two-year runs between two)
EPS_YOY           = [EPS_NORM[y] / EPS_NORM[y - 1] - 1 for y in _FY[1:] if y - 1 in EPS_NORM]
_RY               = sorted(REVENUE_HIST)
REV_YOY           = [REVENUE_HIST[y] / REVENUE_HIST[y - 1] - 1 for y in _RY[1:] if y - 1 in REVENUE_HIST]
REV_MEDIAN_GROWTH = _median(REV_YOY) if REV_YOY else None                          # median revenue growth over the history
REV_CAGR_10Y      = _cagr(REVENUE_HIST[_RY[0]], REVENUE_HIST[_RY[-1]], _RY[-1] - _RY[0]) if len(_RY) > 1 else 0.0
MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0   # guided margin step, as EPS growth
_SY               = sorted(SHARES_HIST)
BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0
FWD_MID           = sum(FWD_GUIDE) / 2 / 100                                         # forward revenue growth (guide, else latest quarter)
_SPAN             = f"FY{_FY[0] % 100:02d}-FY{_FY[-1] % 100:02d}" + "".join(f" ex-FY{y % 100:02d}" for y in range(_FY[0], _FY[-1]) if y not in EPS_NORM)
_CAGR_ALL         = _cagr(EPS_NORM[_FY[0]], EPS_NORM[_FY[-1]], _FY[-1] - _FY[0]) if len(_FY) > 1 else None
_RUNS             = [_cagr(EPS_NORM[y - 2], EPS_NORM[y], 2) for y in _FY[1:] if y - 2 in EPS_NORM]   # runs whose ends are both in it

# R1  scenario EPS growth, current FY -> FY+2 (per year)
SCENARIO_CAGR = {
    "BEAR":  min([0.0] + EPS_YOY),                                      # worst year of the history, capped at 0
    "BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,                        # latest forward guide carried forward
    "BULL":  _CAGR_ALL if _CAGR_ALL is not None else -math.inf,          # EPS CAGR over the history (none: BASE's, below)
    "XBULL": max(_RUNS) if _RUNS else -math.inf,                         # best 2-yr run of the history (none: BULL's, below)
}
SCENARIO_CAGR["BULL"]  = max(SCENARIO_CAGR["BULL"], SCENARIO_CAGR["BASE"])
SCENARIO_CAGR["XBULL"] = max(SCENARIO_CAGR["XBULL"], SCENARIO_CAGR["BULL"])
SCENARIO_EPS = {k: round(EPP_TODAY_EPS * (1 + g) ** 2, 2) for k, g in SCENARIO_CAGR.items()}
# R2  scenario P/E = percentile band of the stock's own P/E over the window (up to 10 yr; from the listing, the listing rule)
SCENARIO_PE  = {"BEAR": PE_PCTL["p10"], "BASE": PE_PCTL["median"], "BULL": PE_PCTL["p75"], "XBULL": PE_PCTL["p90"]}
SCENARIO_TXT = {
    "BEAR":  (f"EPS {SCENARIO_CAGR['BEAR']*100:+.1f}%/yr (worst year {_SPAN}, capped at 0%); P/E to its 10th pct" if EPS_YOY else
              f"Flat EPS (no EPS change in {_SPAN} to measure: the 0% cap); P/E to its 10th pct"),
    "BASE":  f"EPS {SCENARIO_CAGR['BASE']*100:+.1f}%/yr ({FWD_BASIS_SHORT} + margin + buyback); P/E at its {WINDOW_LABEL} median",
    "BULL":  (f"EPS {SCENARIO_CAGR['BULL']*100:+.1f}%/yr ({_SPAN} CAGR, at least BASE); P/E holds its 75th pct" if _CAGR_ALL is not None else
              f"EPS {SCENARIO_CAGR['BULL']*100:+.1f}%/yr (no {_SPAN} CAGR to measure: BASE's rate); P/E holds its 75th pct"),
    "XBULL": (f"EPS {SCENARIO_CAGR['XBULL']*100:+.1f}%/yr (best 2-yr run {_SPAN}, at least BULL); P/E at its 90th pct" if _RUNS else
              f"EPS {SCENARIO_CAGR['XBULL']*100:+.1f}%/yr (no 2-yr run in {_SPAN}: BULL's rate); P/E at its 90th pct"),
}
# R3  EPP floor P/E = median of the calendar-year P/E lows, rounded down
EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))
# R4  structural factors: valuation and growth are mechanical, the rest are constant across dates
PE_NOW          = CURRENT_PRICE / EPP_TODAY_EPS
VALUATION_SCORE = round(max(-0.5, min(0.5, -(PE_NOW_PCTL - 50) / 60)), 2)    # >=80th pct -0.5, median 0, <=20th +0.5
GROWTH_SCORE    = (round(max(-0.5, min(0.5, (FWD_MID - REV_MEDIAN_GROWTH) * 10)), 2)   # 0.1 per pp vs own history
                   if REV_MEDIAN_GROWTH is not None else 0.0)                  # no revenue change in the history yet: neutral
_CORE_FACTORS = [
    (SHARE_GAIN_TEXT, 0.4, 0.20),
    (f"Multiple: {PE_NOW:.1f}x {MULTIPLE_BASIS} vs a {PE_PCTL['median']}x {WINDOW_LABEL} median ({_ordinal(PE_NOW_PCTL)} percentile of its own range)",
     VALUATION_SCORE, 0.25),
    ((f"Growth vs own history: {FWD_GUIDE_LABEL} {_pct_range(*FWD_GUIDE)} "
      f"vs a {REV_MEDIAN_GROWTH*100:.1f}% {len(REV_YOY)}-yr median") if REV_MEDIAN_GROWTH is not None else
     (f"Growth vs own history: {FWD_GUIDE_LABEL} {_pct_range(*FWD_GUIDE)}; no revenue change in the history "
      f"(FY{_RY[0] % 100:02d} only) to compare it with"), GROWTH_SCORE, 0.20),
    (BALANCE_TEXT, 0.3, 0.15),
]
STRUCTURAL_FACTORS = _CORE_FACTORS + [tuple(f) for f in THEME_FACTORS]   # the theme pair nets to exactly zero
# R5  conservative case: base growth minus 2pp, exit at the median P/E (rounded down), signals at their BASE floor
CONS_EPS_CAGR = max(0.0, SCENARIO_CAGR["BASE"] - 0.02)
CONS_EXIT_PE  = float(math.floor(PE_PCTL["median"]))

# ── SIGNALS (thresholds frozen; values are the latest reported quarter) ───────
# Rule T thresholds are frozen from the era's dated annual comparisons.
SIGNALS = [
    ('Operating revenue growth', '% YoY', *RULE_T['sales_pct'], LATEST['sales_pct'], True,
     'Weaker demand or pricing'),
    ('D&A share of revenue', 'bp YoY', *RULE_T['da_bp'], LATEST['da_bp'], False,
     'Capital costs outpace sales'),
    ('Interest share of revenue', 'bp YoY', *RULE_T['interest_bp'], LATEST['interest_bp'], False,
     'Debt service absorbs more revenue'),
    ('Diluted share growth', '% YoY', *RULE_T['dilution_pct'], LATEST['dilution_pct'], False,
     'New issuance dilutes each share'),
    ('Operating margin change', 'bp YoY', *RULE_T['margin_bp'], LATEST['margin_bp'], True,
     'Operating costs absorb more revenue'),
    (THEME_SIGNAL_NAME, '/4', 1.0, 2.0, 3.0, 4.0, 2.0, True, THEME_SIGNAL_TRIGGER),
]
WEIGHTS = [0.20, 0.20, 0.15, 0.15, 0.15, 0.15]
CONS_SIGNALS = [(i, s[3], f'BASE floor (vs {_now(s[6], s[1].split()[0])} now)') for i, s in enumerate(SIGNALS)]

# ── SEGMENT BRIDGE (current-FY revenues split pro rata to the latest annual actuals; bear flat, bull at the historical revenue CAGR) ──
_basis = sum(v for _, v, _ in GROUPS)
SEGMENTS = [(n, (lc if isinstance(lc, str) else                           # a reconciling line or a recast year: its note
                 f"{lc:+.1f}% revenue in {GROUPS_BASIS.split()[0]}"),
             round(FY_REVENUE_B * v / _basis, 2),
             round(FY_REVENUE_B * v / _basis, 2), round(FY_REVENUE_B * v / _basis * (1 + REV_CAGR_10Y) ** 2, 2))
            for n, v, lc in GROUPS]
CHECK_MARGIN = {"CUR": CHECK_NET_MARGIN / 100, "BEAR": CHECK_NET_MARGIN / 100, "BULL": CHECK_NET_MARGIN / 100 + 0.004}
SHARES_HORIZON_B = SHARES_DIL_B * (1 - BUYBACK) ** 2

# ── SCORING ───────────────────────────────────────────────────────────────────
def score_signal(val, base_f, bull_f, xbull_f, hib):
    if val is None:                       # no published value: BASE
        return 2
    if hib:
        if val >= xbull_f: return 4
        if val >= bull_f:  return 3
        if val >= base_f:  return 2
        return 1
    else:
        if val <= xbull_f: return 4
        if val <= bull_f:  return 3
        if val <= base_f:  return 2
        return 1

ICONS = {4: "★ XBULL", 3: "▲ BULL", 2: "◦ BASE", 1: "⚠ BEAR"}

def softmax_probs(composite, T=0.60):
    centres = {"BEAR": 1.25, "BASE": 2.0, "BULL": 2.75, "XBULL": 3.75}
    raw = {k: math.exp(-abs(composite - c) / T) for k, c in centres.items()}
    tot = sum(raw.values())
    return {k: v / tot for k, v in raw.items()}

def expected_price(probs, scenarios):
    return sum(probs[k] * scenarios[k][2] for k in probs)

def market_implied_composite(target_ev, scenarios):
    best_c, best_probs, best_diff = None, None, None
    for c in [x / 100 for x in range(100, 401)]:
        probs = softmax_probs(c)
        diff = abs(expected_price(probs, scenarios) - target_ev)
        if best_diff is None or diff < best_diff:
            best_c, best_probs, best_diff = c, probs, diff
    return best_c, best_probs

def build_scenarios(eps_mult=1.0, pe=None):
    pe = pe or SCENARIO_PE
    return {k: (round(SCENARIO_EPS[k] * eps_mult, 2), pe[k], round(SCENARIO_EPS[k] * eps_mult * pe[k], 2), SCENARIO_TXT[k])
            for k in SCENARIO_EPS}

def legacy_tier(rb):
    if rb < 0.75: return "BUY", "◉ BUY"
    if rb < 1.10: return "ACCUMULATE", "◎ ACCUMULATE"
    if rb < 1.75: return "WATCHLIST", "◐ WATCHLIST"
    return "AVOID", "✕ AVOID"

def verdict_of(gap):
    if   gap >  0.50: return "UNDERVALUED"
    elif gap >  0.20: return "MODESTLY UNDERVALUED"
    elif gap > -0.20: return "FAIRLY VALUED"
    elif gap > -0.50: return "MODESTLY OVERVALUED"
    return "OVERVALUED"

def epp_adjustment(gap_pct):
    # ── EPP-DISTANCE ADJUSTMENT (methodology v2) ──────────────────────────────
    # Distance above the panic floor = drawdown room. LOWER IS BETTER; below floor
    # is the deep-value zone. Far above the floor penalizes the composite.
    if   gap_pct <=   0: return  0.20   # below panic floor — deep value
    elif gap_pct <=  40: return  0.00   # moderate distance — neutral
    elif gap_pct <= 100: return -0.10
    elif gap_pct <= 200: return -0.20
    return -0.30                        # far above floor — large drawdown room

def evaluate(scenarios, sca_shift=0.0, epp_pe=EPP_MIN_PE, hurdle=REQUIRED_RETURN):
    """Ratio B, adj gap and verdict for one set of assumptions (main case + robustness)."""
    proxy = sum(score_signal(cv, bf, blf, xf, hib) * w
                for (_, _, _, bf, blf, xf, cv, hib, _), w in zip(SIGNALS, WEIGHTS))
    sca = (sum(s * w for _, s, w in _CORE_FACTORS)                        # the theme pair is summed apart, so its
           + sum(s * w for _, s, w in STRUCTURAL_FACTORS[len(_CORE_FACTORS):])  # exact zero leaves the SCA unchanged
           + sca_shift)
    epp = EPP_TODAY_EPS * epp_pe
    gap_pct = (CURRENT_PRICE - epp) / epp * 100
    e_adj = epp_adjustment(gap_pct)
    adj = proxy + sca + e_adj
    mkt, _ = market_implied_composite(CURRENT_PRICE * (1 + hurdle) ** HORIZON_YEARS, scenarios)
    bear, bull = scenarios["BEAR"][2], scenarios["BULL"][2]
    down, up = (CURRENT_PRICE - bear) / CURRENT_PRICE, (bull - CURRENT_PRICE) / CURRENT_PRICE
    rb = round(down / up, 2) if up > 0 else float("inf")
    return {"proxy": proxy, "sca": sca, "epp": epp, "epp_gap_pct": gap_pct, "epp_adj": e_adj,
            "adj": adj, "mkt": mkt, "gap": round(adj - mkt, 2), "verdict": verdict_of(adj - mkt),
            "rb": rb, "down": down, "up": up}

# ── COMPUTE ───────────────────────────────────────────────────────────────────
W = 72
CUR = "$"

SCENARIOS = build_scenarios()
scored = [
    (name, unit, bv, bf, blf, xf, cv, hib, narr,
     score_signal(cv, bf, blf, xf, hib), w)
    for (name, unit, bv, bf, blf, xf, cv, hib, narr), w
    in zip(SIGNALS, WEIGHTS)
]
ev = evaluate(SCENARIOS)
proxy_composite  = ev["proxy"]
bear_composite   = sum(score_signal(bv, bf, blf, xf, hib) * w
                       for (_, __, bv, bf, blf, xf, ___, hib, ____), w
                       in zip(SIGNALS, WEIGHTS))
sca              = ev["sca"]
proxy_probs      = softmax_probs(proxy_composite)
bear_probs       = softmax_probs(bear_composite)
proxy_ev         = expected_price(proxy_probs, SCENARIOS)

market_target_ev = CURRENT_PRICE * ((1 + REQUIRED_RETURN) ** HORIZON_YEARS)
mkt_composite, mkt_probs = market_implied_composite(market_target_ev, SCENARIOS)
mkt_ev = expected_price(mkt_probs, SCENARIOS)

epp_updated     = ev["epp"]
epp_gap_pct     = ev["epp_gap_pct"]
bear_vs_epp_pct = (SCENARIOS["BEAR"][2] - epp_updated) / epp_updated * 100

cons_eps_2yr    = EPP_TODAY_EPS * ((1 + CONS_EPS_CAGR) ** 2)
cons_price_2yr  = cons_eps_2yr * CONS_EXIT_PE
cons_div_2yr    = CONS_DIVIDEND * 2.06
cons_total_ret  = (cons_price_2yr - CURRENT_PRICE + cons_div_2yr) / CURRENT_PRICE * 100
cons_annual_ret = ((1 + cons_total_ret / 100) ** (1 / HORIZON_YEARS) - 1) * 100

sigma_1yr         = CURRENT_PRICE * VOL_ANNUAL_PCT
sigma_needed_bear = (CURRENT_PRICE - SCENARIOS["BEAR"][2]) / sigma_1yr

epp_adj = ev["epp_adj"]
adj_composite = ev["adj"]
epp_label = ("✓ BELOW panic floor — deep-value zone" if epp_gap_pct <= 0
             else "moderate distance to floor" if epp_gap_pct <= 40
             else "⚠ far above floor — large drawdown room")

adj_gap  = ev["gap"]
_verdict = ev["verdict"]
ratio_b  = ev["rb"]
signal_short, signal_full = legacy_tier(ratio_b)
L = LATEST
_rev_move = (f"operating revenue went from {_now(PREV_SALES[0], '%')} ({PREV_SALES[1]}) to "
             f"{_now(L['sales_pct'], '%')} YoY ({L['quarter']}), {_now(L['seq_pct'], '%')} QoQ")

# ── OUTPUT ────────────────────────────────────────────────────────────────────
print()
print("═" * W)
print(f"  {TICKER}  ·  {COMPANY}  ·  {CUR}{CURRENT_PRICE:,.2f}  ·  RETROSPECTIVE as of {AS_OF}")
print(f"  Signal: {signal_full}   Ratio B: {ratio_b:.2f}x   Adj gap: {adj_gap:+.2f}  [{_verdict}]")
print(f"  Point-in-time: {len(SOURCES)} sources, latest published {max(s['published'] for s in SOURCES)}; latest print {L['quarter']} ({L['release']})")
print("═" * W)

print(f"\n  SEGMENT REVENUE BRIDGE  ({FY_E} revenue, USD bn  →  {FY_H} BEAR / BULL)")
print("  " + "─" * (W-2))
print(f"  {'Segment':<28}  {FY_E:>8}  {'Bear':>7}  {'Bull':>7}   Δ Bear   Δ Bull")
print("  " + "─" * (W-2))
tot_now = tot_bear = tot_bull = 0.0
for seg_name, seg_desc, s_now, s_bear, s_bull in SEGMENTS:
    tot_now += s_now; tot_bear += s_bear; tot_bull += s_bull
    seg_name = seg_name.removesuffix(' Group')
    print(f"  {seg_name[:28]:<28}  {CUR}{s_now:>6.2f}  {CUR}{s_bear:>5.2f}  {CUR}{s_bull:>5.2f}   "
          f"{s_bear-s_now:>+6.2f}   {s_bull-s_now:>+6.2f}")
    print(f"    {seg_desc}")
print("  " + "─" * (W-2))
print(f"  {'TOTAL':<28}  {CUR}{tot_now:>6.2f}  {CUR}{tot_bear:>5.2f}  {CUR}{tot_bull:>5.2f}   "
      f"{tot_bear-tot_now:>+6.2f}   {tot_bull-tot_now:>+6.2f}")
_fyg = FY_REVENUE_B / REVENUE_BASE_B - 1
print(f"  {FY_E} = {FY_PREV} base ${REVENUE_BASE_B:.3f}B × (1 {'+' if _fyg >= 0 else '−'} {abs(_fyg)*100:.1f}%: {FY_REVENUE_LABEL}); "
      f"split pro rata to {GROUPS_BASIS}")
print(f"  {L['quarter']} ({L['release']}): operating revenue ${L['sales_b']:.3f}B, "
      f"{_now(L['sales_pct'], '%')} YoY, {_now(L['seq_pct'], '%')} QoQ. Diluted shares {_now(L['dilution_pct'], '%')} YoY.")
print(f"  D&A {L['da_pct']:.2f}% of revenue ({_now(L['da_bp'], 'bp')} YoY). "
      f"Interest {L['interest_pct']:.2f}% ({_now(L['interest_bp'], 'bp')} YoY).")
print(f"  Operating margin {L['margin']:.2f}% ({_now(L['margin_bp'], 'bp')} YoY). "
      f"Reported diluted EPS {_usd(L['eps_q'])} vs {_usd(L['eps_q_prior'])}.")
print(f"  {QUARTER_TABLE}")
# [post-scoring display: start] left out of training exports (owner decision 7)
print(f"  Wireless operating context (unscored)  ·  {WIRELESS_READ}")
# [post-scoring display: end]
print(f"  {REVENUE_TEXT}")
print(f"  {GUIDE_TEXT}")
print(f"  {FILING_RISK}")
for theme in PIT_PROFILE["theme_watch"]:
    print(f"  Watch {theme['theme']} — {theme['reason']}")

# Use EPS times diluted shares to capture earnings attributable to Verizon after minority interests.
eps_current = tot_now * CHECK_MARGIN["CUR"] / SHARES_DIL_B
eps_bear = tot_bear * CHECK_MARGIN["BEAR"] / SHARES_HORIZON_B
eps_bull = tot_bull * CHECK_MARGIN["BULL"] / SHARES_HORIZON_B
print(f"\n  Display check: {CHECK_FY} EPS × diluted shares ÷ revenue = {CHECK_MARGIN['CUR']*100:.2f}% net margin (BULL +40 bp).")
print(f"  {FY_E} EPS check:  {CUR}{tot_now:.3f}B × {CHECK_MARGIN['CUR']*100:.2f}% net ÷ {SHARES_DIL_B:.4f}B"
      f"  ≈  {_usd(eps_current)}")
print(f"  {FY_H} BEAR check: {CUR}{tot_bear:.3f}B × {CHECK_MARGIN['BEAR']*100:.2f}% net ÷ {SHARES_HORIZON_B:.4f}B"
      f"  ≈  {_usd(eps_bear)}  (scenario {_usd(SCENARIOS['BEAR'][0])})")
print(f"  {FY_H} BULL check: {CUR}{tot_bull:.3f}B × {CHECK_MARGIN['BULL']*100:.2f}% net ÷ {SHARES_HORIZON_B:.4f}B"
      f"  ≈  {_usd(eps_bull)}  (scenario {_usd(SCENARIOS['BULL'][0])})")
print(f"  Every 1pp of net margin ≈ {CUR}{tot_now*0.01/SHARES_DIL_B:.3f} EPS ≈ {CUR}{tot_now*0.01/SHARES_DIL_B*PE_PCTL['median']:.2f}/share at the median P/E")
if abs(eps_current / EPP_TODAY_EPS - 1) > 0.15:      # say where a large gap to the anchor comes from
    print(f"  The check is {(eps_current / EPP_TODAY_EPS - 1) * 100:+.0f}% from the {_usd(EPP_TODAY_EPS)} anchor: "
          f"{CHECK_FY} EPS {_usd(CHECK_EPS)} is {(CHECK_EPS / EPP_TODAY_EPS - 1) * 100:+.0f}% from it, {FY_E} revenue "
          f"{(tot_now / CHECK_REVENUE_B - 1) * 100:+.1f}% on {CHECK_FY} and {L['quarter']} diluted shares "
          f"{(SHARES_DIL_B / CHECK_SHARES_B - 1) * 100:+.1f}% on {CHECK_FY}.")

print(f"\n  ① SIGNAL DASHBOARD")
print(f"  {'Signal':<34}  {'BEAR':>8}  {'BASE':>8}  {'BULL':>8}  {'XBULL':>8}  {'NOW':>8}  Score")
print("  " + "─" * (W-2))
for name_, unit, bv, bf, blf, xf, cv, hib, narr, s, w in scored:
    u = unit.split()[0] if unit else ""
    op = "≥" if hib else "≤"
    bv_s  = f"{bv:+.1f}{u}"
    bar   = "█" * s + "░" * (4 - s)
    print(f"  {name_:<34}  {bv_s:>8}  {f'{op}{bf:.1f}{u}':>8}  {f'{op}{blf:.1f}{u}':>8}  {f'{op}{xf:.1f}{u}':>8}  {_now(cv, u):>8}  {ICONS[s]}  {bar}")

print(f"\n  Proxy composite:    {proxy_composite:.2f} / 4.00")
print(f"  Market composite:   {mkt_composite:.2f} / 4.00  (closest grid fit to the {REQUIRED_RETURN*100:.0f}% hurdle)")
print(f"  SCA adjustment:    {sca:+.2f}  ·  EPP-distance adj {epp_adj:+.2f}  →  Adj composite {adj_composite:.2f}  →  Gap {adj_gap:+.2f}  [{_verdict}]")

print(f"\n  Structural factors:")
for desc, score, wt in STRUCTURAL_FACTORS:
    arrow = "  +" if score > 0 else "  -" if score < 0 else "  ·"
    print(f"  {arrow}  {desc}  ({score:+.2f} × {wt*100:.0f}%  =  {score*wt:+.3f})")

print(f"\n  ② BEAR CASE ANATOMY  (what variables need to do for BEAR to materialise)")
print("  " + "─" * (W-2))
print(f"  {'Signal':<34}  {'Current':>8}  {'Bear val':>8}  Move    Trigger")
for name_, unit, bv, bf, blf, xf, cv, hib, narr, s, w in scored:
    u = unit.split()[0] if unit else ""
    trigger = narr[:40] if len(narr) <= 40 else narr[:37] + "…"
    print(f"  {name_:<34}  {_now(cv, u):>8}  {f'{bv:+.1f}{u}':>8}  {_now(bv - cv if cv is not None else None, u):>6}  {trigger}")

print(f"\n  Bear composite:  {bear_composite:.2f}  →  Bear scenario price: ~{CUR}{expected_price(bear_probs, SCENARIOS):,.2f}  (model)  /  {CUR}{SCENARIOS['BEAR'][2]:,.2f} (defined)")
print(f"  Bear probability (proxy model):  {proxy_probs['BEAR']*100:.1f}%")
_steps = [(EPS_NORM[y] / EPS_NORM[y - 1] - 1, y) for y in _FY[1:] if y - 1 in EPS_NORM]
_worst = min(_steps) if _steps else None
if _worst and _worst[0] < 0:
    _y = _worst[1]
    _bear_from = (f"BEAR's {SCENARIO_CAGR['BEAR']*100:+.1f}%/yr repeats the FY{_y - 1}-FY{_y} EPS step "
                  f"({_usd(EPS_NORM[_y - 1])} to {_usd(EPS_NORM[_y])})"
                  + (f", {EPS_STEP_NOTES[_y]}" if _y in EPS_STEP_NOTES else "") + ".")
else:
    _bear_from = f"BEAR is flat: no annual EPS decline in {_SPAN}."
print(f"""
  KEY TRIGGER: {_rev_move};
  operating margin {L['margin']:.2f}% ({_now(L['margin_bp'], 'bp')} YoY, {MARGIN_BASIS}).
  {_bear_from}""")

print(f"\n  ③ UPDATED EPP  (floor anchored on TODAY's fundamentals × trough multiple)")
print("  " + "─" * (W-2))
print(f"  Today's normalized EPS:          {CUR}{EPP_TODAY_EPS:.2f}  ({EPS_LABEL})")
print(f"  Min viable P/E at panic:          {EPP_MIN_PE:.0f}x  [median of calendar-year P/E lows: " +
      ", ".join(f"{y} {pe:.1f}x" for y, pe, _ in YEARLY_MIN_PE) + "]")
print(f"  {'─'*60}")
print(f"  UPDATED EPP:                     {CUR}{epp_updated:,.2f}/share")
print(f"  Current {CUR}{CURRENT_PRICE:,.2f} vs Updated EPP {CUR}{epp_updated:,.2f}:  {epp_gap_pct:+.0f}%  {epp_label}")
print(f"  Bear {CUR}{SCENARIOS['BEAR'][2]:,.2f} vs Updated EPP {CUR}{epp_updated:,.2f}:  {bear_vs_epp_pct:+.0f}%  "
      f"{'← bear sits below the floor' if bear_vs_epp_pct < 0 else '✓ bear stays above the floor'}")
print(f"  EPP-distance adjustment (v2):    {epp_adj:+.2f} on the composite")

print(f"\n  ④ CONSERVATIVE GROWTH  (2-yr, signals at BASE lower bound — no tailwinds)")
print("  " + "─" * (W-2))
print(f"  {'Signal':<34}  {'Conservative':>14}  vs Current  Rationale")
for idx, sval, srat in CONS_SIGNALS:
    sig = SIGNALS[idx]
    move = sval - sig[6] if sig[6] is not None else None
    print(f"  {sig[0]:<34}  {sval:>14.1f}  {_now(move, ''):>9}   {srat[:34]}")

print(f"\n  Conservative 2yr EPS:   {CUR}{EPP_TODAY_EPS:.2f} × (1+{CONS_EPS_CAGR*100:.1f}%)² = {CUR}{cons_eps_2yr:.2f}")
print(f"  At {CONS_EXIT_PE:.0f}x P/E (conservative):  {CUR}{cons_price_2yr:,.2f}/share")
print(f"  + Cumul. dividends (2yr):  +{CUR}{cons_div_2yr:.2f}/share")
print(f"  {'─'*60}")
print(f"  Conservative 2yr price:     {CUR}{cons_price_2yr:,.2f}  ({'▲' if cons_price_2yr > CURRENT_PRICE else '▼'}{abs(cons_price_2yr - CURRENT_PRICE):,.2f} from {CUR}{CURRENT_PRICE:,.2f})")
print(f"  Conservative total return:  {cons_total_ret:+.1f}% over 2yr  = {cons_annual_ret:+.1f}%/yr CAGR")
_be_eps = (CURRENT_PRICE - cons_div_2yr) / CONS_EXIT_PE
_be_g   = ((_be_eps / EPP_TODAY_EPS) ** 0.5 - 1) * 100
if PE_NOW > CONS_EXIT_PE * 1.10:
    print(f"""
  {CONS_EPS_CAGR*100:.1f}% EPS growth is what is left once the premium multiple ({PE_NOW:.1f}x)
  mean-reverts to {CONS_EXIT_PE:.0f}x. Breakeven at {CONS_EXIT_PE:.0f}x needs {FY_H} EPS of {CUR}{_be_eps:.2f},
  i.e. {_be_g:.1f}%/yr — a lower exit multiple raises the earnings needed to break even.""")
else:
    print(f"""
  At {PE_NOW:.1f}x today, the conservative case assumes an exit at {CONS_EXIT_PE:.0f}x.
  Breakeven at that multiple needs {FY_H} EPS of {CUR}{_be_eps:.2f},
  or {_be_g:.1f}%/yr from the normalized EPS base.""")

print(f"\n  ⑤ VOLATILITY CONTEXT  (1-yr)")
print("  " + "─" * (W-2))
print(f"  52-week range:        {CUR}{VOL_52W_LOW:,.2f}  –  {CUR}{VOL_52W_HIGH:,.2f}  (at {(CURRENT_PRICE-VOL_52W_LOW)/(VOL_52W_HIGH-VOL_52W_LOW)*100 if VOL_52W_HIGH > VOL_52W_LOW else 100:.0f}% of range)")
print(f"  Annual dividend:      {CUR}{VOL_DIVIDEND:.2f}/share  (yield {VOL_DIVIDEND/CURRENT_PRICE*100:.1f}%)")
print(f"  Realized vol:         {VOL_ANNUAL_PCT*100:.0f}% annualized (1-yr daily log returns)")
print(f"  Beta vs broad market: {VOL_BETA:.2f}")
print(f"  1-sigma range (1yr):  {CUR}{CURRENT_PRICE - sigma_1yr:,.2f}  –  {CUR}{CURRENT_PRICE + sigma_1yr:,.2f}  ({CUR}{CURRENT_PRICE:,.2f} ± {VOL_ANNUAL_PCT*100:.0f}%)")
print(f"  2-sigma range (1yr):  {CUR}{CURRENT_PRICE - 2*sigma_1yr:,.2f}  –  {CUR}{CURRENT_PRICE + 2*sigma_1yr:,.2f}")
print(f"  {'─'*60}")
print(f"  Bear {CUR}{SCENARIOS['BEAR'][2]:,.2f} is {-sigma_needed_bear:+.1f}σ from the current price (1-yr volatility scale)")
print(f"""  The stock is {(CURRENT_PRICE/REF_LOW-1)*100:+.0f}% above its 52-week low in {REF_LOW_LABEL}.
  Latest print: {_rev_move}.
  The current multiple is {PE_NOW:.1f}x against a {WINDOW_LABEL} median of {PE_PCTL['median']:.1f}x.""")

print(f"\n  ⑥ SCENARIO PROBABILITIES  (proxy model vs market-implied)")
print("  " + "─" * (W-2))
print(f"  {'Scenario':<8}  {'EPS':>6}  {'P/E':>6}  {'Price':>8}  {'Proxy%':>7}  {'Market%':>8}  {'Gap':>7}  Description")
for k in ["BEAR", "BASE", "BULL", "XBULL"]:
    sc = SCENARIOS[k]
    pp, mp = proxy_probs[k], mkt_probs[k]
    print(f"  {k:<8}  {sc[0]:>6.2f}  {sc[1]:>5.1f}x  {CUR}{sc[2]:>7,.2f}  {pp*100:>6.1f}%  {mp*100:>7.1f}%  {(pp-mp)*100:>+6.1f}pp  {sc[3]}")

_band = ("above the BULL case" if market_target_ev > SCENARIOS["BULL"][2] else
         "between the BASE and BULL cases" if market_target_ev > SCENARIOS["BASE"][2] else "at or below the BASE case")
_read = ("the price asks for more than the numbers support" if adj_gap < -0.20 else
         "price and numbers roughly agree" if adj_gap <= 0.20 else "the numbers support more than the price asks")
print(f"\n  Proxy EV (2yr): {CUR}{proxy_ev:,.2f}  /  Market EV: {CUR}{mkt_ev:,.2f}  /  Current: {CUR}{CURRENT_PRICE:,.2f}")
print(f"  Conservative EV (2yr, ④): {CUR}{cons_price_2yr:,.2f} + {CUR}{cons_div_2yr:.2f} divs = {CUR}{cons_price_2yr + cons_div_2yr:,.2f} total value")
print(f"  Return to Bear {CUR}{SCENARIOS['BEAR'][2]:.2f} is {-ev['down']*100:+.1f}%. "
      f"Return to Bull {CUR}{SCENARIOS['BULL'][2]:.2f} is {ev['up']*100:+.1f}%. "
      f"Ratio B {ratio_b:.2f}x  →  {signal_full}")
if math.isinf(ratio_b):
    print("  Ratio B is infinite because the Bull price offers no upside.")
print(f"  The {REQUIRED_RETURN*100:.0f}%/yr hurdle requires {CUR}{market_target_ev:,.2f} in two years, {_band}.")
print(f"  The closest market composite is {mkt_composite:.2f} against a model reading of {adj_composite:.2f}.")
_warnings = []
if abs(mkt_ev - market_target_ev) > 0.01 * market_target_ev:
    _warnings.append(f"Closest grid EV {CUR}{mkt_ev:,.2f} misses the hurdle target by "
                     f"{CUR}{abs(mkt_ev - market_target_ev):,.2f}. Interpret the composite gap with caution.")
else:
    print(f"  At that level, {_read}.")
for lower, higher in (("BEAR", "BASE"), ("BASE", "BULL"), ("BULL", "XBULL")):
    if SCENARIOS[higher][2] < SCENARIOS[lower][2]:
        _warnings.append(f"Scenario prices are inverted. {higher} at {CUR}{SCENARIOS[higher][2]:,.2f} "
                         f"is below {lower} at {CUR}{SCENARIOS[lower][2]:,.2f}.")
for message in _warnings:
    print(f"  Warning — {message}")

# ── ⑦ ROBUSTNESS (retrospective-only: is the verdict an artefact of one input?) ──
P = PE_PCTL
VARIANTS = [
    ("Main case",                                  dict()),
    ("Multiples one band richer (p25/p75/p90/max)", dict(scenarios=build_scenarios(pe={"BEAR": P["p25"], "BASE": P["p75"], "BULL": P["p90"], "XBULL": P["max"]}))),
    ("Multiples one band cheaper (p5/p25/med/p75)", dict(scenarios=build_scenarios(pe={"BEAR": P["p5"], "BASE": P["p25"], "BULL": P["median"], "XBULL": P["p75"]}))),
    ("Scenario EPS × 1.015²",                      dict(scenarios=build_scenarios(eps_mult=1.015 ** 2))),
    ("Scenario EPS × 0.985²",                      dict(scenarios=build_scenarios(eps_mult=0.985 ** 2))),
    ("Structural read +0.30 (bullish SCA)",        dict(sca_shift=0.30)),
    ("EPP P/E +3 turns (softer floor)",            dict(epp_pe=EPP_MIN_PE + 3)),
    ("Hurdle 10%/yr instead of 15%",               dict(hurdle=0.10)),
]
print(f"\n  ⑦ ROBUSTNESS  (each line changes one input; classification uses the same rules)")
print("  " + "─" * (W-2))
print(f"  {'Variant':<44}  {'Ratio B':>7}  {'EPP gap':>7}  {'Adj gap':>7}  Verdict")
robustness = []
for name_, kw in VARIANTS:
    sc = kw.pop("scenarios", SCENARIOS)
    r = evaluate(sc, **kw)
    tier = legacy_tier(r["rb"])[0]
    robustness.append({"variant": name_, "ratio_b": r["rb"], "epp_gap_pct": round(r["epp_gap_pct"], 1),
                       "adj_gap": r["gap"], "verdict": r["verdict"], "legacy_tier": tier,
                       "cons_return_2yr": round(cons_total_ret, 1)})
    print(f"  {name_:<44}  {r['rb']:>6.2f}x  {r['epp_gap_pct']:>+6.0f}%  {r['gap']:>+7.2f}  {r['verdict']} / {tier}")

# [post-scoring display: start] left out of training exports (owner decision 7)
if BASIS_CHECK:
    print()
    print("  Additional sensitivity (the first line of prices uses the original assumptions)")
    for comparison in BASIS_CHECK:
        print(f"  {comparison}")
# [post-scoring display: end]

print()
print("═" * W)
print("  Key catalysts to watch (from the as-of date):")
print(f"  (1) {NEXT_PRINT} — revenue against the {FWD_GUIDE_LABEL}: {_pct_range(*FWD_GUIDE)} YoY{NEXT_PRINT_EPS}")
print(f"  (2) Operating margin {L['margin']:.1f}% in {L['quarter']} "
      f"({_now(L['margin_bp'], 'bp')} YoY, {MARGIN_BASIS})")
print(f"  {CATALYST_3}")
print(f"  {CATALYST_4}")
print(f"  (5) Capital return at {PE_NOW:.0f}x — {CAPITAL_RETURN}")
print(f"  {signal_full}  |  EPP floor {CUR}{epp_updated:,.2f}  |  ADD below ~{CUR}{SCENARIOS['BASE'][2]*0.85:,.2f}  |  TRIM above {CUR}{SCENARIOS['BULL'][2]:,.2f}")
print("═" * W)
print()

# ── EXPORT ────────────────────────────────────────────────────────────────────
summary = (
    f"{TICKER} (retrospective, {AS_OF}) {signal_full} — Ratio B {ratio_b:.2f}x ({ev['down']*100:.1f}% downside to Bear "
    f"${SCENARIOS['BEAR'][2]:.2f} / {ev['up']*100:+.1f}% upside to Bull ${SCENARIOS['BULL'][2]:.2f}) | "
    f"Adj composite {adj_composite:.2f} vs market {mkt_composite:.2f}: gap {adj_gap:+.2f} [{_verdict}] | "
    f"{epp_gap_pct:+.0f}% vs the EPP floor ${epp_updated:,.2f} ({EPP_MIN_PE:.0f}x {MULTIPLE_BASIS} ${EPP_TODAY_EPS:.2f}) | "
    f"Conservative 2-yr case: {cons_total_ret:+.1f}% total ({cons_annual_ret:+.1f}%/yr CAGR) | "
    f"At {PE_NOW:.1f}x on {MULTIPLE_BASIS}, the 15% hurdle price ${market_target_ev:,.2f} sits {_band}; "
    f"revenue {_now(L['sales_pct'], '%')} YoY in {L['quarter']}, forward revenues {_pct_range(*FWD_GUIDE)} ({FWD_GUIDE_LABEL}); {THEME_SUMMARY}."
    + "".join(f" {message}" for message in _warnings)
)
RESULT = {
    "ticker":           TICKER,
    "company":          COMPANY,
    "date":             AS_OF,
    "price":            CURRENT_PRICE,
    "signal":           signal_full,
    "signal_short":     signal_short,
    "epp":              round(epp_updated, 2),
    "epp_gap_pct":      round(epp_gap_pct, 1),
    "epp_adj":          epp_adj,
    "ratio_b":          ratio_b,
    "ratio_b_fmt":      f"{ratio_b:.2f}x",
    "proxy_composite":  round(proxy_composite, 3),
    "sca":              round(sca, 3),
    "adj_composite":    round(adj_composite, 3),
    "market_composite": mkt_composite,
    "adj_gap":          adj_gap,
    "valuation":        _verdict,
    "cons_return_2yr":  round(cons_total_ret, 1),
    "scenarios":        {k: {"eps": v[0], "pe": v[1], "price": v[2], "desc": v[3]} for k, v in SCENARIOS.items()},
    "rules":            {"scenario_cagr": {k: round(v, 4) for k, v in SCENARIO_CAGR.items()},
                         "epp_pe": EPP_MIN_PE, "valuation_score": VALUATION_SCORE, "growth_score": GROWTH_SCORE,
                         "cons_eps_cagr": round(CONS_EPS_CAGR, 4), "cons_exit_pe": CONS_EXIT_PE},
    "robustness":       robustness,
    "summary":          summary,
}
