# BMW 2008-2009: stopped before any fact was transcribed

Session of 2026-12-03, on the code of claude/admiring-rubin-al3jjp at 92ee54f4. No fact sheet, generator,
builder, engine, firewall entry or model was written. Nothing was inferred from any later document.

## What the batch needs and could not reach

The 2008-2009 dates need BMW Group's own dated publications from early 2007 to the end of 2009: the
Annual Reports 2006, 2007 and 2008 (published March 2007, 2008 and 2009), the quarterly reports to
31 March, 30 June and 30 September of 2008 and 2009, and the dated results and ad hoc releases of the
period.

- **www.bmwgroup.com** (reached with a headless browser on 2026-12-03; curl gets empty replies): the
  Company Reports page (`/en/investor-relations/company-reports.html`, and the German page) lists reports
  from 2015 on only. Its site search returned nothing for the 2008 report. One unlisted older file was found
  to exist (the Annual Report 2014 under `ir/downloads/en/2015/`), so older files may still be on the host
  under names that are not listed; guessing file names was refused by this session's permission system as
  enumeration, and was not pursued.
- **press.bmwgroup.com** (BMW Group PressClub, where the dated releases and the annual reports were attached,
  e.g. article T0011782EN "BMW Group Annual Report 2008" of 2009-03-18, T0078538EN of 2010-03-17, T0011918EN
  of 2008-03-18): every old article now redirects to the newsroom.bmwgroup.com home page; the article's
  newsroom address returns 404, and the newsroom answers a headless browser with 403. Getting past that
  block was not attempted.
- **bmw-grouparchiv.de** (the BMW Group Archive the reports page links to): fails TLS verification through
  this environment's proxy.
- **web.archive.org**: the connection is reset through the proxy.
- Secondary copies exist (ddd.uab.cat, annualreports.com) but carry no dated provenance of their own, so by
  the coordinator's instruction they were not substituted.

The price series is reachable: Yahoo's chart API answered for BMW.DE.

## What would unblock it

Any one of: the owner supplies the 2006-2008 annual reports and the 2008-2009 quarterly reports and results
releases (with their publication dates), or allows this environment to reach the PressClub attachments or the
BMW Group Archive, or allows probing bmwgroup.com for the unlisted older report files.
