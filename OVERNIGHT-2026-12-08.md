# Overnight run, 2026-12-08

Branch `claude/overnight-2026-12-08`, cut from `main` at `d441dfb` (the scheduled refresh of 2026-12-08 07:35 UTC).
Three code commits, each with tests, each after a full suite run. Nothing was merged, no PR was opened, and no
workflow, schedule, secret or setting was touched. `data/` and `docs/` are unchanged on the branch.

Proof levels used below: **seen live** (read from the publisher or the live site tonight), **seen on the data**
(computed from `data/` in a commit), **fixture-proven** (a test in the suite), **unverified**.

## The brief did not match the repository

The brief said `REVIEW.md` lists thirteen deferred findings. That is the stale local copy. On GitHub `main`,
`REVIEW.md` (status of 2026-11-23) marks every finding fixed except the three about the dated thesis notes
(credit-B-5, B-6, B-7) and the rejected credit-A-1. So the third task became: read the claimed fixes against the
published page, and fix what was left open. Two of the claimed fixes were half done (credit-A-6, credit-A-10), and
the audit of the G.19 landing found one published sentence that is false and is not in `REVIEW.md` at all.

## Findings, ranked by how wrong the published thing is

1. **"No new periods in this run" was published on a run that loaded a headline reading.** Fixed in `62bfb8e`.
   The "What changed" block took the newest period of a whole source as its frontier. `fred` is forty series on
   different calendars, so a release that lands after a later-dated one was never listed.
   - 2026-12-05 (`8a0f557`): the page said "No new periods in this run". That run loaded November's unemployment
     rate and a week of bank card loans.
   - 2026-12-02 (`965896b`): the page listed only "Nov 2026 (monthly)". The Fed's 2026 Q3 charge-off and
     delinquency rates, twelve series, arrived in that run.
   - 2026-12-08 (`d441dfb`): the October G.19, seven series, is not listed. Live now.
   - Proof: the three old sentences are **seen on the data** (`docs/index.html` in each commit) and the last one
     **seen live**. The fix is **fixture-proven** (two tests built from those runs' `facts.csv` diffs) and **seen
     on the data**: replayed over the six runs from 12-02 to 12-08, the new entries add up to the "N new row(s)"
     in each run's `health.json` (13, 3, 0, 2, 0, 7 and 36).
2. **The method section says five charts mix seasonally adjusted and unadjusted series. Seven do.** Fixed in
   `b1e4382` (credit-A-6, residual). Two more charts were labelled on 2026-11-22 and the sentence was not moved.
   The list is now computed from the `sa` flag in `crosswalks/series.csv` and links each chart.
   Proof: the count of seven is **seen on the data** (chart specs against `series.csv`); the old sentence is
   **seen live**; the fix is **fixture-proven**.
3. **Two readings carry a precision their samples do not have, and two sample sizes on the page are off.** Fixed
   in `0dd1cc5` (credit-A-10, the half left open).
   - "Banks tightening card standards, net (SLOOS, about 50 banks): 4.00% ... -0.20 pp on the year". One bank is
     two points. Now "4.0% ... -0.2 pp".
   - "Card applications refused ... (about 270 applicants): 14.81% ... -6.40 pp". 270 was the June wave; the
     October wave on the page has about 250 (944 respondents, 26.4% applied). Now computed, one decimal.
   - The note under both SLOOS charts said "about 45 domestic banks each quarter". The Fed's October 2026 table 1,
     question 18, has 50 banks answering and 11 that do not issue cards (**seen live**, one request).
   - Proof: old text **seen live**; new text **fixture-proven** and **seen on the data** (the branch rendered
     from `data/` at `d441dfb` differs from the live page in these lines and the two above, and in nothing else).
4. **Not fixed, a judgement on a hand-written sentence:** the charge-off and unemployment note says "Of six
   charge-off peaks since 1985 ... the 2020 unemployment spike had no charge-off peak after it at all". After the
   Fed's revision loaded on 2026-12-02, 2020 Q2 (3.84) is a local maximum by 0.07 over 2019 Q4, in the same
   quarter as the spike. The sentence still reads as true ("after"), but the count of six rests on a peak rule the
   note does not state. **Seen on the data.** Left for the owner.

Everything else that `REVIEW.md` marks fixed and that I checked reads as fixed on the live page: the BEA chart
title and note (credit-B-1), the charged-off caveat on the state and loan-type charts (credit-B-2), "in dollars"
on both record flags (credit-B-3), the six-peaks note (credit-A-4), the two Fed forms (credit-A-5), the top-25
offered APR with respondent counts (credit-A-2), and the R2-3 and R2-5 greps. The numbers typed into the state,
Amex, per-account and thesis notes were recomputed from `data/facts.csv` and match (**seen on the data**):
1.56 and 2.3 points, ranges 6.0, 6.9 and 8.3, 0.34 points, 1.1 / 3.5 / 4.2 / 5.4 percent, 13 percent, 7.18%.

## Receipts for the scheduled jobs

All **seen on the data** (`gh run list`, and `data/health.json` and the diff of each bot commit).

**Nightly refresh, last ten scheduled runs (cron 22:00 UTC).** Ten of ten succeeded and each made its own commit,
with that run's id in `health.json`. Every run fetched all 14 sources. Nine recorded 14 `ok`; the run of
2026-11-29 recorded 13 (`bea` `golden_mismatch`, cleared by the push runs later that day). None was missed.
**All ten were late, by 4.9 to 23.4 hours:**

| Slot (22:00 UTC) | Started (UTC) | Late | What the commit changed |
| --- | --- | --- | --- |
| 11-28 | 11-29 02:56 | 4.9 h | health only (bea amber) |
| 11-29 | 11-30 03:17 | 5.3 h | health only |
| 11-30 | 12-01 10:37 | 12.6 h | health only |
| 12-01 | 12-02 17:20 | 19.3 h | 13 new rows, 252 revisions (Fed charge-off and delinquency rates, Q3) |
| 12-02 | 12-03 21:26 | 23.4 h | 3 new rows (weekly claims, Bankrate), one 8-K index entry |
| 12-03 | 12-04 10:58 | 13.0 h | health only |
| 12-04 | 12-05 03:30 | 5.5 h | 2 new rows (November unemployment, weekly bank card loans) |
| 12-05 | 12-06 03:07 | 5.1 h | health only |
| 12-06 | 12-07 03:14 | 5.2 h | health only |
| 12-07 | 12-08 07:31 | 9.5 h | 7 new G.19 rows, 36 SCE rows, 45 revisions |

Five commits changed nothing but `health.json`. In each of those every source was fetched in that run and
reported no new or revised row; that the publishers really had nothing new on those nights is **unverified**.

**`watch.yml` (cron 12:41 UTC daily).** Twelve runs since 11-25, all "success", most 8 to 15 hours late and one
22.6 hours. Thirteen slots fell in that span, so **one slot (12-02 or 12-03) never ran.** The newest run's log does compare something: "OK:
scheduled run 47741057938 created 2026-12-07 03:14 UTC, 23.3 hours ago: success". Its limit is 30 hours, and the
longest gap between refresh runs in this span was 28.1 hours (12-02 17:20 to 12-03 21:26), so it came within two
hours of opening an issue for lateness alone. Only the newest log was read; the other eleven are **unverified**
beyond their exit status.

**`provenance.yml` (cron Mondays 12:17 UTC).** Three runs (11-23, 12-01, 12-08 UTC), one per Monday slot, each
about 12 to 14 hours late, all "success". The newest log shows real work: "71 checked against 23 documents: 71
PASS, 0 FAIL" and "13 checked (13 PASS, 0 FAIL)" for the G.19 entries against their dated pages. The two earlier
logs were not read.

No open issue in the repository; the only issue ever opened is the closed failure issue of 2026-11-09.

## The December G.19

- **Scheduled date:** 2026-12-07. **Seen live** twice: the Fed's `releaseDates.json` for the G.19 lists
  `20261207` for December, and the current release page carries "Release Date: December 7, 2026". The file lists
  no 2027 date yet, so the January date is **unverified** (the page's own estimate is around 2027-01-07).
- **It landed correctly.** The refresh of 2026-12-08 07:31 UTC loaded it (the 12-07 slot, 9.5 hours late; the G.19
  normally comes out at 3 p.m. Eastern, which would make that 11.5 hours after release, but the hour was not checked).
  - `checks/verify_g19.py` against the current page: 12 checked, 12 PASS, 1 aged off the page, exit 0
    (**seen live**).
  - Every period the current page prints for the six mapped rows, 22 values (revolving credit SA for August to
    October, both card APRs for 2025 Q3 to 2026 Q3, and the three holders for August to October), equals
    `data/facts.csv` to the page's rounding (**seen live** against **seen on the data**). October revolving
    credit: page 1,361.3, facts 1,361.29966.
  - The live site's `index.html`, `latest.txt` and `data/facts.csv` are byte-identical to `docs/` in `d441dfb`
    (**seen live**). The first reading says "$1,361bn in Oct 2026, +3.4% on the year".
  - The revisions that came with it are logged: 45 values, August and September revolving credit down 0.2 to
    0.3 percent, credit unions down up to 1.7 percent.
  - `verify_g19.py --provenance` was not re-run: the weekly Actions run did it about 7.5 hours earlier, 13 of 13 PASS,
    and dated release pages do not change.
- **What the page did not say:** that October had landed (finding 1).
- **No golden covers anything newer than June 2026 / 2026 Q2.** The September, October, November and December
  releases added nothing to `checks/golden.yaml`. Candidates read on the current page tonight: card APR 2026 Q3,
  21.19 (all accounts) and 22.36 (assessed interest). Adding a golden means a person reading the number on the
  dated page, so none was added.

Requests made to federalreserve.gov tonight: five, all with the pipeline's own User-Agent, all HTTP 200.

## Skipped, and why

- **credit-B-5, B-6, B-7:** the thesis notes are dated analysis edited by hand. Owner's decision whether to write
  a superseding note.
- **credit-A-1:** a history rewrite, already rejected by the owner on 2026-11-22.
- **The lateness of every scheduled job:** the fix is a different trigger for the workflows, which is a change to
  how they are scheduled. Not touched.
- **New G.19 goldens:** needs a person to read the page (above).

## What waits on the owner

1. Merge or drop this branch. The three commits are independent and can be taken one at a time.
2. Decide whether the nightly refresh should be started by something other than GitHub's cron: it was 5 to 23
   hours late on every one of the last ten nights, and the watch nearly fired on lateness alone.
3. Add 2026 Q3 goldens for the two card APRs from a dated G.19 page.
4. Decide whether the six-peaks sentence needs its peak rule stated (finding 4).
5. The thesis-note findings (credit-B-5, B-6, B-7), unchanged.

## How each commit was checked

| Commit | Finding | Focused tests | Full suite |
| --- | --- | --- | --- |
| `b1e4382` | credit-A-6 residual | `test_method_lists_every_chart_that_mixes_sa_and_nsa_from_the_crosswalk` | 502 passed |
| `62bfb8e` | new: "New periods" block | `test_a_release_that_lands_after_a_later_dated_one_is_still_a_new_period`, `test_a_revised_value_is_not_a_new_period_even_when_it_is_the_series_newest` | 504 passed |
| `0dd1cc5` | credit-A-10 residual | `test_small_sample_headlines_print_one_decimal_and_count_their_applicants` | 505 passed |

Baseline on `main` at `d441dfb` before any change: 501 passed, 0 failed. The suite took 3 to 5 minutes tonight.
`carddash scan-secrets data docs checks/restatement_ack.yaml` with the contact loaded: 0 findings. Only the
contact was loaded for that scan, not the FRED key, which this session never read.
