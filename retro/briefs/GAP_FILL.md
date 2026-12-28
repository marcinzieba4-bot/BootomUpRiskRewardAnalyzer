# Gap fill to 2026-12-24, fourth batch: rules for the eight sessions (fifteen stocks)

Temporary file of the coordinating session session_01XUZFMitLofngy6MUPwgfKz (branch claude/happy-goldberg-j602np); it leaves the repository
at the end. Your first message names your tickers and your branch (`claude/gap4-<...>`). Treat each ticker on its own, one after the other: nothing
from one enters another. T below is the ticker you are working on.

**The task.** T's weekly retrospective stops at 2026-11-27, 2026-12-04 or 2026-12-11. Extend it, unbroken, to 2026-12-24, the last trading day of the
last complete week, with the frozen rules exactly as they stand. This is a gap fill, not a new analysis: no rule, threshold, window, EPS basis or engine
changes. Thirty-five stocks were done the same way (all to 2026-12-24); use them as worked examples, for the method and the write-up only:
- no new fact: README parts "SPGI 2026 (gap fill)" (line 24207), "LYB" (32105), "NEE" (30570);
- a new print: "CRM 2026 (gap fill)" (28654, retro/generators/crm/gen_crm_fy27q3.py), "NKE" (3750);
- a dividend or a guide in an 8-K: "LLY" (26353), "UNH" (27566), "LMT" (19368: a dividend an earlier build had missed).

| Session | T | EDGAR CIK | Last built | First Monday to build | Dates expected | Filings the index shows since then (check them yourself) |
|---|---|---|---|---|---|---|
| 1 | ADBE | 796343 | 2026-11-27 | 2026-11-30 | 4 | 8-K 12-09 16:05 ET (2.02, Q4 FY26); 8-K/A 12-01 (5.02) |
| 2 | AMD | 2488 | 2026-11-27 | 2026-11-30 | 4 | 8-K 12-08 (5.02) |
| 2 | INTC | 50863 | 2026-11-27 | 2026-11-30 | 4 | none of 8-K, 10-Q, 10-K |
| 3 | META | 1326801 | 2026-11-27 | 2026-11-30 | 4 | 8-K 12-08 (5.02) |
| 3 | NFLX | 1065280 | 2026-11-27 | 2026-11-30 | 4 | none of 8-K, 10-Q, 10-K |
| 4 | PM | 1413329 | 2026-11-27 | 2026-11-30 | 4 | 8-Ks 12-07 (1.01, 2.03), 12-10 11:38 ET (7.01), 12-14 (5.02) |
| 4 | TMO | 97745 | 2026-11-27 | 2026-11-30 | 4 | none of 8-K, 10-Q, 10-K |
| 5 | GS | 886982 | 2026-12-04 | 2026-12-07 | 3 | none of 8-K, 10-Q, 10-K (many 424B2) |
| 5 | C | 831001 | 2026-12-11 | 2026-12-14 | 2 | none of 8-K, 10-Q, 10-K |
| 6 | SRE | 1032208 | 2026-12-11 | 2026-12-14 | 2 | 8-K 12-15 (5.02) |
| 6 | CEG | 1868275 | 2026-12-11 | 2026-12-14 | 2 | 8-K 12-22 (8.01); 8-K/A 12-11 09:33 ET (5.02) |
| 7 | VZ | 732712 | 2026-12-11 | 2026-12-14 | 2 | none of 8-K, 10-Q, 10-K |
| 7 | TMUS | 1283699 | 2026-12-11 | 2026-12-14 | 2 | none of 8-K, 10-Q, 10-K |
| 8 | KKR | 1404912 | 2026-12-11 | 2026-12-14 | 2 | S-3ASR 12-18 16:16 ET |
| 8 | MA | 1141391 | 2026-12-11 | 2026-12-14 | 2 | none of 8-K, 10-Q, 10-K |

The table points to filings to check; it is never a source. List every filing from the last built date (those accepted after its close) to
today, on every CIK T uses, and read each one except Forms 3, 4, 5, 144, 13F/G and structured-note supplements (424B2, FWP). If something in the
table is wrong, follow the README rule and say so. A filing that states no fact the model takes is recorded as "adds nothing", with the reason.
Also check that the last print in force was entered completely, its declared dividend included (LMT's was missed once).

**Read first**, by line range, never a whole file: CLAUDE.md; in retro/README.md "The one rule" (24-60), "Retro method r2" (61-303), "Adding
dates" (from 132338), one or two of the gap-fill parts named above, and T's own section with its newest part in full; T's lines in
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
- GS: the builder needs `--provisional --out <scratch path>`, and its section says how the series was built and extended. Keep its reduced-coverage
  labels exactly as they are and copy the checked models into the archive folder.
- VZ and TMUS: see "Weekly coverage for TTWO, TMUS, VZ, T, DTEGY and EA" (131803) and each `retro/generators/<t>/README.md`. Leave DIAGNOSTICS.md and FINDINGS.md alone.

**The one rule.** Nothing dated after an as-of date reaches that date's model. News you know from anywhere else than a fact's own dated filing is not
an input: not a web page, not the 2026 live models (`*_signal_model.py`), not data/business_profiles.json, not reports/. Do not open T's outcome.json,
SERIES.md or FINDINGS.md, or any other ticker's, before your models are built, checked and committed.

**Checks, all of them, none skipped:** verbatim.py; regression rebuild of every earlier date; `retro_tool.py run` on every new date (`--no-index`);
controls (alter one value of each new print, guide or vintage: exactly the dates from its release on change); firewall.py at the first day of the gap, at the day of
every new source and at 2026-12-28; leak_scan.py, forward_refs.py and selftext.py; a grep of earlier dates for the new figures. Read every hit.
If the gap has no new fact, there is nothing to control or verify word for word: say that instead of reporting a pass. If a tool does not support T's
builder (the GS, VZ and TMUS families have their own replay tools), use the check its own section names and say so.
**Speed.** Cache T, ^GSPC and SPY with one single build first (parallel first downloads corrupt the cache), then split the regression rebuild and the
runs into 3-4 parallel parts, and run the scans beside them. Firewall cutoffs: one at a time per checkout, or in parallel in separate copies (a copy needs retro/, data/, scripts/ and T's folder).
Wait for running work in the foreground, a few minutes at a time; do not end your turn while something runs.

**Then, and only then, hindsight:** `retro_tool.py outcome` on the new dates, and on the former last date if it has no outcome.json, with completed closes to
2026-12-24 only (drop any later or unfinished bar from the cache first; a date with no later close gets no file), and `retro_tool.py series T`.
Leave FINDINGS.md and all other earlier outcomes as they are.

**Files you may change:** T's facts, generator, builder (only where the new fact needs a field), models and SERIES.md; retro/README.md, one part
"### T 2026 (gap fill): ..." at the end of T's own section, with the section's status line, coverage table or last date if it names one; retro/taxonomy_eras.json only
if a new product or company name first appears (insert it beside T's existing entries, not at the end of the list). Not retro/TICKERS.md (put a note of
at most four lines per ticker in the body of that ticker's last commit under "TICKERS note:" and the coordinator enters it), not CLAUDE.md, retro/briefs/, index.json, shared
tools or another ticker's files. Before each commit and each firewall run:
`git checkout -- staging/retrospective/index.json`. If shared code or an earlier fact seems wrong, message the coordinator before touching it.
Do not touch the scheduled tasks, the live site, S3, or any branch but your own; claude/friendly-gauss-6izrjj is used by a daily job. No pull request, no merge.

**Requests to outside services:** the tools' default client name, never the owner's name or email. SEC: `edgar.py --sleep 1` (eight sessions run at once); on
HTTP 403 or 429 pause and retry. Filings stay in your scratchpad, never in the repository.

**The checkout is sparse** (retro/, data/, scripts/, your tickers' folders). Read anything else with `git show HEAD:<path>`.

**Finish.** Commit and push after each ticker. No one is watching live: make judgement calls by the frozen rules and disclose them. Each ticker's last commit has the
subject "T gap fill DONE: ..." with the ticker in place of T (DONE in capitals, only there; "DONE (stopped)" with the reason if you must stop). When all your tickers are done,
send one message with send_message to session_01XUZFMitLofngy6MUPwgfKz: last commit; then per ticker: dates built and refused; what each new filing added; price, class, tier and
Ratio B on each new date, and the EPP floor on 2026-12-24; what changed in the class or tier over the gap and why; the next dated event that will move the inputs; every
check with its result as printed; judgement calls that could carry hindsight. If a check failed or was not run, say so first.
