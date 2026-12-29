# Gap fill to 2026-12-24, sixth batch: rules for the ten sessions (twenty stocks)

Temporary file of the coordinating session session_01XUZFMjhsne7ihW4tpbyNUJ (branch claude/ecstatic-cannon-sy7lze); it leaves the repository
at the end. Your first message names your tickers and your branch (`claude/gap6-<...>`). Treat each ticker on its own, one after the other: nothing
from one enters another. T below is the ticker you are working on (AT&T, whose symbol is T, is written "AT&T (T)").

**The task.** T's weekly retrospective stops at the "Last built" date in the table. Extend it, unbroken, to 2026-12-24, the last trading day of the last
complete week, with the frozen rules exactly as they stand. This is a gap fill, not a new analysis: no rule, threshold, window, EPS basis or engine
changes. Seventy-five stocks were done the same way (all to 2026-12-24); use them as worked examples, for the method and the write-up only:
- no new fact: README parts "TMO 2026 (gap fill)" (line 44352), "KKR" (60453), "VZ" (133643), "TMUS" (133589), "GS" (58910: a bank with its own builder);
- a new print: "ADBE 2026 (gap fill)" (50784, retro/generators/adbe/gen_adbe_fy26q4.py);
- a dividend or a guide in an 8-K: "LLY" (26353), "UNH" (27566), "PFE" (12624), "LMT" (19368: a dividend an earlier build had missed).

Dates expected, unless T's own earnings-week rule moves one: from 2026-11-27, four (2026-12-04, 12-11, 12-18, 12-24; first Monday 2026-11-30); from
2026-12-04, three (12-11, 12-18, 12-24; first Monday 2026-12-07); from 2026-12-11, two (12-18, 12-24; first Monday 2026-12-14). Times below are ET.

| Session | T | EDGAR CIK | Last built | README section | Newest part from | Filings the index shows since then (check them yourself) |
|---|---|---|---|---|---|---|
| 1 | MNST | 865752 | 2026-11-27 | 52990-53771 | 53622 | 8-K 12-01 16:40 (7.01) |
| 1 | PG | 80424 | 2026-11-27 | 52127-52989 | 52831 | two 11-Ks 12-04 |
| 2 | SYK | 310764 | 2026-11-27 | 45302-46184 | 46019 | none of 8-K, 10-Q, 10-K |
| 2 | UPS | 1090727 | 2026-11-27 | 35161-35917 | 35731 | none at all |
| 3 | BAC | 70858 | 2026-12-04 | 58951-58973 | 58951 | none of 8-K, 10-Q, 10-K (many 424B2 and FWP) |
| 3 | BLK | 2012383 (1364742 before October 2024) | 2026-12-04 | 58974-59018 | 58974 | none of 8-K, 10-Q, 10-K |
| 4 | AEP | 4904 | 2026-12-11 | 64166-65118 | 64927 | 424B3 12-21 15:37 |
| 4 | D | 715957 | 2026-12-11 | 65119-66030 | 65858 | two 425s 12-17 17:27 and 17:29 |
| 5 | DTE | 936340 | 2026-12-11 | 67875-68739 | 68567 | 8-K 12-11 16:16 (5.02), after the last model's close |
| 5 | DUK | 1326160 | 2026-12-11 | 68740-69649 | 69464 | 424B3 12-14 12:46 |
| 6 | EXC | 1109357 | 2026-12-11 | 71597-72494 | 72350 | none at all |
| 6 | VST | 1692819 | 2026-12-11 | 63701-64165 | 64018 | 8-K 12-21 06:01 (7.01); 8-K 12-22 17:16 (8.01) |
| 7 | FISV | 798354 | 2026-12-11 | 62527-63335 | 63150 | none at all |
| 7 | ISRG | 1035267 | 2026-12-11 | 72653-73545 | 73363 | none of 8-K, 10-Q, 10-K |
| 8 | PGR | 80661 | 2026-12-11 | 59019-59762 | 59607 | 8-K 12-16 08:45 (7.01: check whether it is the monthly release, and what T's own rule does with a month); 8-K 12-18 10:12 (7.01) |
| 8 | WEC | 783325 | 2026-12-11 | 66930-67874 | 67672 | none at all |
| 9 | MS | 895421 | 2026-12-11 | 72495-72567 | 72527 | none of 8-K, 10-Q, 10-K (many 424B2 and FWP) |
| 9 | BRK.B | 1067983 | 2026-12-11 | 72495-72526, 72568-72632 | 72568 | 13D/A 12-21 |
| 9 | MRSH | 62709 | 2026-12-11 | 72495-72526, 72633-72652 | 72633 | none of 8-K, 10-Q, 10-K |
| 10 | AT&T (T) | 732717 | 2026-12-11 | 133550-133566, 133688-133697 | 133688 | none of 8-K, 10-Q, 10-K |

**Tickers with their own procedure.** BAC, BLK, MS, BRK.B, MRSH and AT&T (T) were built with other tools than the rest: their builders, evidence ledgers under
retro/generators/<t>/, retro/financial_checks.md (MS, BRK.B, MRSH) and retro/extended_checks.md (AT&T) say how. Follow that procedure, not the generic one
below, wherever they differ, and use its own checks (check_financial_vintages.py, replay_staged.py and so on). If their builder refuses the new dates or
needs provisional flags, extend only its date limit and the carried-forward evidence it asks for, and say exactly what you changed.

The table points to filings to check; it is never a source. List every filing from the last built date (those accepted after its close) to
today, on every CIK T uses, and read each one except Forms 3, 4, 5, 144, 13F/G and structured-note supplements (424B2, FWP). If something in the
table is wrong, follow the README rule and say so. A filing that states no fact the model takes is recorded as "adds nothing", with the reason.
Also check that the last print in force was entered completely, its declared dividend included (LMT's was missed once).
**A merger, an acquisition, a spin-off or a large sale of shares** (AEP, D, DUK and VST may each have one in the gap): apply only what T's own section and method
r2 already say about deals, pro forma figures and guides. Pro forma statements are never a history. If the frozen rules say nothing for the case, keep the
reported figures, disclose it, and tell the coordinator; refuse the dates only where the rules require it.

**Read first**, by line range, never a whole file: CLAUDE.md; in retro/README.md "The one rule" (24-60), "Retro method r2" (61-303), "Adding
dates" (from 134174), one or two of the gap-fill parts named above, and T's own section with its newest part in full; T's lines in
retro/TICKERS.md (`grep -n "\bT\b"`, cut to a readable width: some lines are very long).

**Build.** New facts enter only through a generator in retro/generators/<t>/ that reads each figure from its own row, asserts every quotation and
writes the verbatim checklist (no generator is needed if no filing adds a fact). Then `build_<t>.py --weekly <first Monday> 2026-12-27`.
Every earlier model must rebuild byte for byte; a change limited to a source description is allowed when a new vintage needs it (the AAPL case): say how
many files and why. If a `--weekly` range over the whole history gives other dates than the archive, rebuild from the folder dates instead. A new fact counts from
its acceptance time by the existing rules. If a frozen rule cannot carry a new filing, refuse the dates, record why and tell the coordinator. Never invent a rule.
Read one new model.py and report.txt per ticker from top to bottom: a fixed sentence in the builder can contradict a new quotation or the new prices.
Correct such words through a field on the new fact, so no other date changes; if the contradiction is in earlier models too, leave it and tell the
coordinator. A quotation must be a whole clause. Company events that change no reported figure or guided number (an executive's exit, a control
weakness, a lawsuit) are not inputs: record them under "adds nothing" and name the serious ones in the hand-over.
If T has a GATE.md that lists its dates or names its last one, extend it with the builder's own `--gate-md`.

**The one rule.** Nothing dated after an as-of date reaches that date's model. News you know from anywhere else than a fact's own dated filing is not
an input: not a web page, not the 2026 live models (`*_signal_model.py`), not data/business_profiles.json, not reports/. Do not open T's outcome.json,
SERIES.md or FINDINGS.md, or any other ticker's, before your models are built, checked and committed.

**Checks, all of them, none skipped:** verbatim.py; regression rebuild of every earlier date; `retro_tool.py run` on every new date (`--no-index`);
controls (alter one value of each new print, guide or vintage: exactly the dates from its release on change); firewall.py at the first day of the gap, at the day of
every new source and at 2026-12-28; leak_scan.py, forward_refs.py and selftext.py; a grep of earlier dates for the new figures. Read every hit.
If the gap has no new fact, there is nothing to control or verify word for word: say that instead of reporting a pass. If a tool does not support T's
builder, use the check its own section names and say so.
**Speed.** Cache T's symbol, ^GSPC and SPY with one single build first (parallel first downloads corrupt the cache), then split the regression rebuild and the
runs into 3-4 parallel parts, and run the scans beside them. Firewall cutoffs: one at a time per checkout, or in parallel in separate copies (a copy needs retro/, data/, scripts/ and T's folder).
Wait for running work in the foreground, a few minutes at a time; do not end your turn while something runs.

**Then, and only then, hindsight:** `retro_tool.py outcome` on the new dates, and on the former last date if it has no outcome.json, with completed closes to
2026-12-24 only (drop any later or unfinished bar from the cache first; a date with no later close gets no file), and `retro_tool.py series T`.
Leave FINDINGS.md and all other earlier outcomes as they are.

**Files you may change:** T's facts, generator, builder (only where the new fact needs a field), models, GATE.md and SERIES.md; retro/README.md, one part
"### T 2026 (gap fill): ..." at the end of T's own section, with the section's status line, coverage table or last date if it names one; retro/taxonomy_eras.json only
if a new product or company name first appears (insert it beside T's existing entries, not at the end of the list). Not retro/TICKERS.md (put a note of
at most four lines per ticker in the body of that ticker's last commit under "TICKERS note:" and the coordinator enters it), not CLAUDE.md, retro/briefs/, index.json, shared
tools or another ticker's files. Before each commit and each firewall run:
`git checkout -- staging/retrospective/index.json`. If shared code or an earlier fact seems wrong, message the coordinator before touching it.
Do not touch the scheduled tasks, the live site, S3, or any branch but your own; claude/friendly-gauss-6izrjj is used by a daily job. No pull request, no merge.

**Requests to outside services:** the tools' default client name, never the owner's name or email. SEC: `edgar.py --sleep 1` (ten sessions run at once); on
HTTP 403 or 429 pause and retry. Filings stay in your scratchpad, never in the repository.

**The checkout is sparse** (retro/, data/, scripts/, your tickers' folders). Read anything else with `git show HEAD:<path>`.

**Finish.** Commit and push after each ticker. No one is watching live: make judgement calls by the frozen rules and disclose them. Each ticker's last commit has the
subject "T gap fill DONE: ..." with the ticker in place of T (DONE in capitals, only there; "DONE (stopped)" with the reason if you must stop). When all your tickers are done,
send one message with send_message to session_01XUZFMjhsne7ihW4tpbyNUJ: last commit; then per ticker: dates built and refused; what each new filing added; price, class, tier and
Ratio B on each new date, and the EPP floor on 2026-12-24; what changed in the class or tier over the gap and why; the next dated event that will move the inputs; every
check with its result as printed; judgement calls that could carry hindsight. If a check failed or was not run, say so first.
