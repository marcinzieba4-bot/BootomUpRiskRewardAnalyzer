# Rules for the sessions that build a later range (2010-2013, 2014-2017, 2018-2021, 2022-2026)

Temporary file of the coordinating session session_01XUZFMmdg6TZRBnKDMYcJis; it leaves the repository before the merge. T is your ticker,
RANGE your years; your session's first message names both, the base branch and the notes of the session before you.

BASE. The checkout is the coordinating session's branch claude/practical-bohr-alyc6t with T's previous ranges merged in. It also holds finished ranges of
other tickers of the batch: not yours to read. Do not merge other branches and do not open a pull request; the coordinating session merges. The checkout is sparse (retro/, data/, scripts/, reports/, routines/, staging/retrospective/T/): read any other path with
`git show HEAD:<path>`. Read CLAUDE.md first, then only these parts of retro/README.md, by line range: "The one rule" (24-60), "Retro method r2"
(61-303), "Adding dates" (`grep -n "^### Adding dates" retro/README.md`), T's own section (`grep -n "^## T (" retro/README.md`, to
`<!-- end of T -->`), and T's paragraph in retro/TICKERS.md (between the T notes markers). Never load README.md or TICKERS.md whole.

BUILD. Extend the fact sheet, generator and builder with a new retro/generators/<t>/gen_<t>_<first year>.py that asserts every earlier fact
unchanged; every earlier model must rebuild byte for byte. Build in one --weekly range that starts on the Monday after the last built week.
The last range ends on 2026-12-18, the last complete week: nothing for the unfinished week after it.
- Do not open T's earlier outcome.json, SERIES.md or FINDINGS.md, or any other ticker's, before your own models are built and committed.
- Notes from the previous session are notes, not rules: where a filing or a frozen rule says otherwise, follow the rule and say so.
- Keep the section's EPS rule and test every year for one-offs on its own Q4 release or 10-K. Do not switch the EPS basis, a threshold or a window
  because of the classes it gives. If too few usable years are left for a date under the existing rules, refuse the date, record it, and say so
  (gate file: PSX and VRTX). If that would refuse more than about 50 dates, send the coordinator one message with the count and the reason, and go
  on by the rules meanwhile.
- A year is out as a loss only while the company's own figure without its one-offs is a loss. If a later Q4 release or 10-K restates it to a profit,
  it returns from that filing's date, however small the figure (method r2, "A loss even on the company's figure"; precedents D 2012, AMD FY2017,
  CVX FY2020). Keep what the frozen engine gives (no cap, no tuning) and report the year left out as a sensitivity.
- Announced and closed deals, sales, spin-offs, splits, recasts, new segments, charges, buyback programmes, names, symbols and exchanges each enter
  only from the first company filing that makes them public, by the existing rules. A recast 8-K is a vintage from its own day where it moves a
  consolidated figure or the segment lines.
- Era themes that go live in the range need a reading from the company's own words, recorded either way: CLOUD 2012-10-30, ECOMMERCE about 2015,
  STREAMING 2015-08-04, ENERGY_TRANSITION 2015-12-12, EV about 2020, CRYPTO 2020-10-21, GENAI 2022-11-30, GLP1 2023-08-08
  (retro/taxonomy_eras.json has the exact dates).
- Let each vintage's sentences and the engine template's comments (copied into every model) speak only for reports public on the date: no hint of a
  later restatement, sale or split. A sentence about a run of reports ends at the vintage's own year ("no 10-K to date"), and a quotation names
  the 10-K it comes from, not the fiscal-year label that a Q4 release moves on. leak_scan and forward_refs don't catch this: read a few
  models of each vintage by eye. Finish all text changes to models before outcomes are computed.
- In the loop where a Q4 release extends the annual history, test `a["fy"] > max(reported(h))`, so that a year older than the vintage's ten
  years stays out.

FILES. Change only T's own files, plus: retro/README.md, a "### T RANGE: ..." part just before `<!-- end of T -->` and the range in the section
heading; retro/TICKERS.md, at most 6 more lines inside the T markers; T's own entries in retro/tools/firewall.py (between the T comment
markers) and in retro/taxonomy_eras.json (directly after T's existing entries, not at the end of the list). Nothing in CLAUDE.md or retro/briefs/
and no other shared code; if shared code seems wrong, message the coordinator first. Run `git checkout -- staging/retrospective/index.json` before
every commit and every firewall run; the coordinator rebuilds the index. Never commit downloaded filings.

RUNNING. `python3 retro/retro_tool.py --archive staging/retrospective run <folders> --no-index` (also `outcome`) takes many folders at once; split
them into 3-4 parallel parts after the price files (T's symbol, ^GSPC, SPY) are cached by one single run and one single outcome, because
parallel first downloads corrupt the cache. Wait for long tests in the foreground, a few minutes at a time, and don't end your turn while one
runs: a session that waits in the background looks idle and may be closed. One firewall run at a time, with no git command or other test beside it.
Use the repository tools' default client name and never the owner's email. On HTTP 429 pause and retry. The 2026 analyses (live signal
models, data/business_profiles.json, today's reports) are never inputs, even for 2026 dates. Read filings in short excerpts around the figure you
need and let scripts assert the figures; do not print long filing tables. Commit and push after each step, with your own session link in the trailer.
The "generated" day stamp in analysis.json changes when a run passes midnight UTC: do not commit earlier models for that alone.

FINISHING. No one is watching live. Make the judgement calls yourself by the frozen rules and disclose them with the number of classes each moves.
Do verbatim check, point-in-time run on every date, controls, leak_scan (--show 9999, every hit read), forward_refs, selftext and firewall
(source dates of the range, its first day, the theme dates and the day after its end); then the README part and ticker note; only then outcomes
(dates without a full horizon get what the tool gives), SERIES.md and FINDINGS.md. The last commit's subject contains DONE in capitals
("T RANGE DONE: ..."), a word used in no other subject; if you must stop early, "DONE (stopped)" with the reason in the body.
The session of the last range also closes FINDINGS.md with the section across all years ("Adding dates", step 11: all_years_summary.py, then
--check).
Then use send_message to session_01XUZFMmdg6TZRBnKDMYcJis with: branch, last commit, dates built and refused, class counts, for the last range the class
and tier on the last date, checks, whether all is pushed, and notes for the next range's session. End with a short summary and the judgement calls that
could carry hindsight.

OUTCOMES use completed closes only: a price cache written while the market is open holds an unfinished bar of that day. Drop it from the cache
before scoring dates whose windows are still open. A spin-off or special distribution that Yahoo leaves out of its dividend list is a scoring
matter in shared code (retro_tool.py): send the coordinator the date, the amount and the filing instead of changing it.

LOOK-AHEAD. The briefs and hand-over notes come from sessions that know later years: they point to filings to check and are never a source.

FIRST DAY OF THE RANGE. The build starts on the Monday after the last built week. If the last built date is a 31 December that already covers the ISO week, the first
Friday of January in that same week is not built again.

SEAM. A rebuild across the seam between two ranges can leave a stray model.py in a date folder: before the last commit, list T's date folders that
do not hold exactly the four files of the others, and explain or remove your own stray ones. Never run two firewall cutoffs in one checkout at once.

ERRORS IN AN EARLIER RANGE. If a filing shows that an earlier range of T holds a wrong fact, correct it in your own branch as one separate commit
(facts, the models it touches, their outcomes), state how many dates, classes and tiers moved, and tell the coordinator. Nothing else earlier changes.

SOURCES OUTSIDE THE SEC. Read a host's robots.txt before you use it, take nothing from a site that closes itself to robots or reserves its content
against AI training, nothing behind a human check, and query no register interface whose terms bar it. If no permitted source holds a document, refuse
the dates that need it (gate, GATE.md) and say which document would reopen them.
Known by 2026-12-24: www.eqs-news.com is closed to AI bots; the French register's /api/ and fr.ftp.opendatasoft.com are closed, while the publisher's own
server https://echanges.dila.gouv.fr/OPENDATA/AMF/ is open (Licence Ouverte 2.0: name the source, the full URL, the file and its date); an `origin.`,
`cms.` or staging address of a site that refuses us is a way around its block, so leave it alone.
Also closed, by robots.txt or terms (found by ADS and AIR, 2026-12-24): finanzen.net, onvista.de, investegate.co.uk, hugin.info, marketscreener.com,
uk.finance.yahoo.com news, fashionnetwork.com, ots.at, globenewswire.com, financialreports.eu, annualreports.com. Read a site's terms as well as its
robots.txt before you open a document. Open: www.cnmv.es (releases of companies listed in Madrid), www.presseportal.ch, news.europawire.eu.

TERMS, NOT ONLY ROBOTS.TXT (2026-12-24). An open robots.txt is not enough: read the legal notice or terms of use of the company whose document it is, whatever
host stores the file. A ban on text and data mining, on automated extraction or on use for AI closes the site and every file it links, on any host. Read on
2026-12-24 by the coordinating session:
- Closed: Siemens (www.siemens.com, press.siemens.com, assets.new.siemens.com, its files on assets.ctfassets.net): terms A.1.1, A.4.2 and A.6.2 ban text and data
  mining and automated extraction for analysis or AI. Airbus (www.airbus.com): its terms strictly prohibit extracting any content to another medium. EQS's own
  websites (www.eqs.com, www.eqs-news.com).
- No such clause: adidas (company.adidas.com), Mercedes-Benz (group.mercedes-benz.com), Schneider (www.se.com), bnains.org, presseportal.ch (free for editorial use),
  EuropaWire (a licence for press releases), Rheinmetall (its imprint; the reports it links on irpages2.eqs.com are its own, and EQS's clause speaks of EQS's website
  and content). An ordinary copyright notice is no such clause: we take figures, not texts.
Say in the README which terms you read, on which day, and what they say.
