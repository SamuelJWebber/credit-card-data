# Are Americans falling behind on their credit cards?

<!-- answer:start - written by `carddash refresh` and `carddash answer`, do not edit by hand -->
**Less than they were a year ago on two of three measures, but more than before the pandemic on all three.**

- Card balances 30 or more days late at US banks: 2.83% in 2026 Q3, down from 2.98% a year earlier; 2.39% on average in 2015-2019 (Federal Reserve).
- Card balances that became 90 or more days late over the past year: 6.87% in 2026 Q3, down from 7.05% a year earlier; 4.36% on average in 2015-2019 (New York Fed, credit reports).
- All card balances 90 or more days late, including old written-off debt still on credit reports: 12.90% in 2026 Q3, up from 12.41% a year earlier; 7.82% on average in 2015-2019 (New York Fed, credit reports).

Each figure is a share of the dollars owed on cards, not of cardholders.

Newest of these readings loaded 2026-12-02.
<!-- answer:end -->

**[Open the live page](https://samueljwebber.github.io/credit-card-data/)**: US credit card data from fourteen public
sources, rebuilt every night. The answer above is rewritten by the same job.

![Share of card balances 30 or more days late at US banks, last five years, with the 2015-2019 average dashed](docs/img/card_dq.png)

- **What the page shows:** 78 charts of how much is owed on cards, what borrowers are charged, who gets approved, who
  falls behind and what banks lose, plus every series as one [CSV file](docs/data/facts.csv).
- **Where the numbers come from:** the Federal Reserve Board and the New York, Philadelphia and St. Louis Feds, CFPB,
  FDIC, NCUA, BEA, Census, and four card issuers' SEC filings. [Each source and its terms](#sources-and-terms).
- **How sure:** the answer is *seen on the data*: computed from the publishers' own files saved here, by code with
  tests. [What it does not show](#what-the-answer-does-not-show).
- **Reproduce the answer:** `python -m uv run carddash answer` (needs only [uv](https://docs.astral.sh/uv/); downloads no data).

[![Nightly refresh](https://github.com/SamuelJWebber/credit-card-data/actions/workflows/refresh.yml/badge.svg?event=schedule)](https://github.com/SamuelJWebber/credit-card-data/actions/workflows/refresh.yml?query=event%3Aschedule)

## What the answer does not show

- It counts dollars, not people: a few large late balances weigh as much as many small ones.
- The three measures are not independent, and two come from the same credit reports. The count of measures is a
  summary, not a statistical test. All three are always listed, whichever way they point.
- The three measures were chosen on 2026-12-23, with their values already known, not fixed in advance. The page also
  has the flow into 30+ days late, lateness at the largest banks and by age, and what banks write off.
- "Before the pandemic" is the average of the 20 quarters from 2015 to 2019, the same benchmark the page's charts use.
  Card lateness was already rising in those years, so the end of 2019 was above that average.
- The Federal Reserve figure covers commercial banks and is adjusted for the season; the two New York Fed measures are not. It is mostly the largest banks:
  the chart shows that banks outside the top 100 have a much higher rate.
- The third measure keeps balances that lenders have already written off, because they stay on credit reports for years.
- Only the second measure has been checked by hand against the publisher's release (2025 Q2 and 2026 Q2, in
  `checks/golden.yaml`). The other two are read straight from the publishers' files.
- Code: `src/carddash/answer.py`. Data: `data/facts.csv`, from `data/raw/fred/latest/DRCCLACBS.json` and
  `data/raw/nyfed_hhdc/latest/HHD_C_Report.xlsx` (sheets "Page 14 Data" and "Page 12 Data").

## How it works

    fetchers/*.py -> validate -> replace-by-source into data/facts.csv -> sql/views.sql -> render -> docs/index.html

- One fetcher per source, each producing rows in one long `facts` table (metric x entity x tier x period).
- Series metadata (unit, cadence, scope note, sanity ranges) is hand-maintained in `crosswalks/series.csv`.
- The loader validates, logs revisions to `data/revisions.csv`, and refuses wholesale restatements until acknowledged.
- `checks/golden.yaml` holds 71 numbers copied by hand from the publishers' release pages. The 45 not expected to be
  revised are checked on every run; the rest are checked against saved files in the tests. Not every series has one.
- GitHub Actions runs the refresh daily and commits `data/`, `docs/` and the answer in this README. GitHub Pages serves `docs/`.

## Run it locally

    python -m uv sync
    copy .env.example .env          # then fill in CARDDASH_CONTACT (required for the SEC) and, optionally, FRED_API_KEY
    python -m uv run pytest
    python -m uv run carddash refresh
    start docs/index.html           # Windows; `copy` and `start` are `cp` and `open` on a Mac

`CARDDASH_CONTACT` is a contact email: every request names the pipeline as `carddash/<version> <contact>`, the form
the SEC asks for, and without it the `issuer_8k` source fails. `FRED_API_KEY` is optional; without it the `fred`
source uses FRED's keyless CSV endpoint. Other commands: `carddash check` (the live golden checks; `--all` lists the
fixture-only ones too), `carddash health`, `carddash attention` (sources amber for a week), `carddash issuers`.

Design and rationale: `PLAN.md`, `design/PLAN-review.md`. Task board: `TASKS.md`. Working agreement: `CLAUDE.md`.
Current state: `HANDOFF.md`.

## What the page shows

Latest readings computed from the data (no model), a dated thesis with the tests that would prove it wrong, then 78
charts in eight panels: Growth (how much card credit is outstanding and who holds it), Pricing (what borrowers are
charged and what issuers advertise), Access (who applies, who is approved, who is shut out), Performance (charge-offs
and delinquency, by bank and by issuer, and bank lending standards), Borrowers (how households use and service card
credit), Distribution (the Fed's household balance sheet by wealth, income and age), Spend (what the cards buy) and
Context (the cost of household debt, the buffer behind it, sentiment). Then a tile map of card distress by state, a
browser for every series loaded, what changed in the last run, and the health of each source. Every chart opens on
the last five years with the full history one click away, shades NBER recessions, names the publisher of each series
and its cadence, shows when its data was loaded, and lists the release numbers it was checked against.

## Sources and terms

Terms as read on 2026-11-10; `src/carddash/notices.py` records the wording relied on for each.

| Source | What it carries here | Terms |
|---|---|---|
| FRED, St. Louis Fed | Federal Reserve Board series (consumer credit, bank credit, charge-offs and delinquency, loan officer survey, debt service) and a few from BLS, BEA, the Labor Department, the University of Michigan and Bankrate, each credited to its publisher | [FRED API Terms of Use](https://fred.stlouisfed.org/docs/api/terms_of_use.html); Michigan and Bankrate keep their copyright (Notices, below) |
| New York Fed: Household Debt and Credit; State Level Household Debt Statistics | Balances and lateness on credit reports | [New York Fed Terms of Use](https://www.newyorkfed.org/privacy/termsofuse) |
| New York Fed: Survey of Consumer Expectations (credit access, and monthly) | Applications, refusals, expected missed payments | [Survey licence](https://www.newyorkfed.org/microeconomics/sce) |
| Philadelphia Fed: Large Bank Credit Card Data (FR Y-14M) | Large banks' accounts, payments, new cards | [Suggested citation, no licence stated](https://www.philadelphiafed.org/surveys-and-data/large-bank-credit-card-and-mortgage-data) |
| Federal Reserve Board: Distributional Financial Accounts | Household debt by wealth, income and age | [Public domain, cite the Board](https://www.federalreserve.gov/disclaimer.htm) |
| CFPB: Terms of Credit Card Plans; Consumer Credit Trends | Advertised rates; new cards and applications | US government work ([CFPB](https://www.consumerfinance.gov/)) |
| FDIC: call reports | Card loans and losses by bank | US government work ([FDIC](https://www.fdic.gov/)) |
| NCUA: call reports | Credit union cards | US government work ([NCUA](https://www.ncua.gov/)) |
| BEA: spending and income | What households buy and earn | US government work ([BEA](https://www.bea.gov/)) |
| Census: monthly retail trade | Retail and online sales | US government work ([Census](https://www.census.gov/)) |
| SEC filings by Capital One, Synchrony, Bread Financial and American Express | Each issuer's monthly losses and lateness | Public filings ([SEC EDGAR access rules](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)) |

## Notices

This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis.
([FRED® API Terms of Use](https://fred.stlouisfed.org/docs/api/terms_of_use.html))

Source: Survey of Consumer Expectations, © 2013-2026 Federal Reserve Bank of New York (FRBNY). The SCE data are
available without charge at http://www.newyorkfed.org/microeconomics/sce and may be used subject to license terms
posted there. FRBNY disclaims any responsibility or legal liability for this analysis and interpretation of Survey of
Consumer Expectations data.

Source: New York Fed Consumer Credit Panel/Equifax. © 2026 Federal Reserve Bank of New York. Content from the New
York Fed subject to the Terms of Use at newyorkfed.org.

University of Michigan series: Copyright, 2016, Surveys of Consumers, University of Michigan. Reprinted with
permission. Bankrate series: Copyright Bankrate, LLC.

The page prints the same notices (its Notices section) and each PNG carries the ones its own sources require.
`src/carddash/notices.py` records why the other sources need no notice.

## License

Code: MIT. Data: as published by the respective agencies and subject to their terms (the notices above); see the
notes under each chart.
