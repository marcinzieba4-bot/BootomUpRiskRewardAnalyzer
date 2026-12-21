# Marsh & McLennan Companies, Inc. (MRSH)

The series follows CIK 62709, including its years trading as MMC. Each report shows its contemporary NYSE ticker. The first MRSH observation is January 16, 2026. The January 14 Form 8-K cover was eligible on January 15 after acceptance at 16:04 Eastern. MRSH serves as the index key and Yahoo history key throughout.

## Reproduce the facts

Run from the repository root with a working MRSH price cache or Yahoo access. Set `DIR` to a scratch directory outside the repository. The following commands use the SEC submissions index and download the earnings releases, annual filings, prior-year revisions, dividend filing, ticker change and issuer dividend history. The non-earnings 8-Ks were reviewed separately for numeric guidance.

```bash
python3 retro/tools/edgar.py index 62709 "$DIR"
python3 retro/tools/edgar.py fetch 62709 "$DIR" --from 2002-01-01 --to 2026-12-11 --forms 10-K
python3 retro/tools/edgar.py fetch 62709 "$DIR" --from 2007-01-01 --to 2026-12-11 --forms 8-K
python3 retro/tools/edgar.py fetch 62709 "$DIR" --acc 0001193125-11-212186
python3 retro/generators/mrsh/dividends.py "$DIR"
python3 retro/generators/mrsh/prestart.py "$DIR"
python3 retro/generators/mrsh/recasts.py "$DIR"
python3 retro/generators/mrsh/gen_mrsh.py "$DIR"
for checklist in prestart_verbatim recasts_verbatim checklist
do
    python3 -I retro/tools/verbatim.py "$DIR/$checklist.json"
done
```

The 130 source records cover 111 SEC documents and 19 issuer dividend changes. Each identifies the original document, the financial fields or risk discussion it supports, and the first eligible date. The three checklists verify 1,372 quotations in their own documents, including the dividend table and four dated announcements. Repeating the generator with these inputs gives byte-identical facts.

The ledger preserves original earnings releases, later revisions and 46 vintages of annual history. The annual records identify the original sources of financial figures, adjusted EPS and carried segment totals separately. SEC documents accepted from 16:00 Eastern enter at the next trading session. Eligibility for dividends is described below.

## Accounting and signal choices

- **History.** The June 2007 Putnam recast reports $618 million of regulatory and other settlements against $175 million of continuing income in FY2004, and $317 million of restructuring costs against $201 million of continuing income in FY2005. Older adjustments include Putnam. The distortion rule starts the valuation history and P/E window in FY2006. The opening vintage has just one year. The short-history bounds in r2 apply.
- **Annual EPS.** Use diluted continuing EPS, with the issuer's reconciliation of exceptional items when on the same basis. FY2007 starts at $0.99. The FY2008 release reports adjusted continuing EPS of $1.45 and $1.18 for FY2007. The two-class method and discontinued operations take FY2008 to $1.42 and then $1.40 in the next two releases. The FY2009 release supplies adjusted EPS of $1.58. Its 10-K adds $25 million to the settlement accrual, taking GAAP operating income from $534 million to $509 million. The adjusted figure excludes settlement costs.
- **Scope changes.** The September 2010 Kroll recast replaces FY2008 and FY2009 with $0.70 and $0.96 from continuing operations. The next annual release supplies FY2009 at $1.56 and FY2010 at $1.61 before adding back Kroll. Use issuer-adjusted EPS through FY2017. From FY2018 the reconciliation strips out investment mark-to-market changes, and later also acquired intangible amortization. Retain GAAP, including the acquisition, pension and tax effects. Keep reported quarterly margins and revenue, including the 2018 change in revenue recognition. Supplemental pro formas for the accounting transition and the JLT transaction do not replace GAAP.
- **Growth.** No usable numeric consolidated revenue, EPS or margin guide was identified in the filing set. Use the latest reported revenue change, historical net buybacks and a zero guided margin step. Carry the last annual EPS. This can project an acquisition-driven quarter or a currency swing into a full year.
- **Durability.** Recurring placements and fee-based advisory work support DURABLE, risk 2. `profiles.py` anchors each interpretation to excerpts from its own 10-K, FY2006 through FY2025. The latest annual assessment remains in effect until the next eligible 10-K. The report pairs it with the latest quarter's segment revenues. Compensation rules, clients retaining risk, direct placement, project cyclicality and acquisition integration can each erode earnings. The FY2017 discussion of insurance technology and artificial intelligence predates the specific generative AI warning in the FY2023 10-K. That warning enters on 2024-02-13, with offsetting productivity and competition factors. Evidence of a company-specific market discount would be needed to change the business category.
- **Limitations.** Annual adjustments, recurring expenses, segment comparability, signal choice and durability require judgment. The FY2008 tax rate exceeds 100%, so 52 reports omit the illustrative after-tax operating EPS calculation. The other 937 reports show the same tax factor on the current, BEAR and BULL checks. These calculations are separate from EPS scenarios.

## Quarterly revisions

The generator checks both Q4 columns in each 10-K's Selected Quarterly Financial Data from FY2007 through FY2020. It compares revenue, operating income and diluted EPS with the release. The quarterly table disappears from FY2021, so only the full-year figures can be reconciled in those annual filings. Both checks stop on an unreviewed difference.

| First eligible filing | Change from the earnings release | Weekly observations using the revision as the latest quarter |
|---|---|---|
| [FY2009 10-K, p. 99](https://www.sec.gov/Archives/edgar/data/62709/000119312510042765/d10k.htm), 2010-02-26 | The additional $25 million settlement accrual changes Q4 operating income from $15 million to a $10 million loss on revenue of $2,732 million. Margin becomes −0.37% and diluted continuing EPS falls from $0.03 to $0.01. | 10 from 2010-02-26 to 2010-04-30 |
| [FY2010 10-K, p. 96](https://www.sec.gov/Archives/edgar/data/62709/000119312511047795/d10k.htm), accepted 2011-02-25 after the close and eligible 2011-02-28 | The prior-year Q4 revenue comparison is $2,563 million versus $2,564 million in the 8-K. Using both columns from the later table changes growth on $2,785 million to 8.7% from 8.6%. | 9 from 2011-03-04 to 2011-04-29 |

Both corrections live in `prints[].restated` with their own publication dates. The earnings date and the available segment breakdown and share counts stay with the release. Q4 FY2009 pretax income and income tax reflect the respective full-year differences because the additional accrual belongs to Q4. The adjusted annual EPS of $1.58 excludes settlement charges. The next quarter also uses the corrected comparison when describing the previous quarter.

## Dividend evidence

`dividends.py` reads the [issuer's investor-relations table](https://www.marsh.com/en/corp/investors/stocks-dividend-information.html) through its public widget. It saves the source page, the raw table and the four available 2023–26 increase announcements under `$DIR/issuer`. The table gives a declaration date and a common placeholder time. To avoid assuming a pre-close announcement, each new quarterly rate applies on the first trading day strictly after declaration. This can miss one trading day if an increase was announced early. The earliest records rely on the issuer's historical table, for which the original intraday publication times are unavailable.

For example, the January 17, 2008 increase to $0.20 enters January 18. The [July 8, 2026 declaration](https://www.marsh.com/en/corp/about/news/marsh-increases-quarterly-cash-dividend.html) of $0.99 enters July 9, first appearing in the July 10 snapshot. Four times the declared rate supplies both dividend yield and the conservative case.

All 80 declarations in the 2007–26 window match the amounts on Yahoo cash events after declaration and by the record date. All 19 distinct rates also match later SEC confirmations. The Q2 FY2011 10-Q confirms $0.22 from $0.64 declared less $0.42 paid. These are independent checks. Each confirmation retains its own date and cannot set the model's rate. Using declaration dates changes 119 weekly rates including 39 previously stale on or after an ex-date.

## Rule T

Use the nine annual changes in FY1997–2006. For consolidated measures ending FY2003 through FY2006 use both years from the Putnam recast. The earlier series spans the change in reimbursed expenses, discontinued businesses and regrouping of benefits consulting. The worst margin year includes the settlement expense. The thresholds remain fixed for every range.

| Signal | Weight | BEAR | BASE | BULL | XBULL |
|---|---:|---:|---:|---:|---:|
| Revenue growth (%) | 20% | -21 | -7 | 8 | 27 |
| Risk and Insurance Services growth (%) | 20% | -25 | -10 | 6 | 35 |
| Expense growth less revenue growth (pp, lower is better) | 15% | 45 | 22 | -1 | -9 |
| Consulting growth (%) | 15% | -9 | 1 | 11 | 39 |
| Operating margin change (bp) | 15% | -3320 | -1610 | 100 | 620 |
| Theme score (fixed at 2) | 15% | 1 | 2 | 3 | 4 |

The two expense measures overlap. With revenue growth `g`, prior operating margin `m0` and current margin `m1`, expressed as fractions, expense growth less revenue growth is `(1 + g) × (m0 − m1) / (1 − m0)`. The gap and margin change therefore encode the same cost movement on different scales. They give operating leverage a combined 30% weight. Segment and consolidated revenue growth also overlap. The original weights and thresholds remain fixed.

The two-year conservative return includes unreinvested cash and is annualized as the square root of one plus the total return, minus one. The market composite searches 301 grid points from 1.00 through 4.00 for the expected value closest to the hurdle price. The target can lie outside the attainable range. Reports and summaries flag misses over 1% of the target. Neither disclosure changes the scoring rules.

## Reproduce the weekly models

Use the five exact ranges below. The dates follow the repository's ISO-week schedule, including the first subsequent trading day in an earnings week when available. Run `retro/retro_tool.py` on each model before creating any outcomes. See the repository's retrospective guide for validation, index and series commands.

```bash
python3 retro/build_mrsh.py --weekly 2008-01-01 2009-12-31
python3 retro/build_mrsh.py --weekly 2010-01-04 2013-12-31
python3 retro/build_mrsh.py --weekly 2014-01-06 2017-12-29
python3 retro/build_mrsh.py --weekly 2018-01-01 2021-12-31
python3 retro/build_mrsh.py --weekly 2022-01-03 2026-12-11
```
