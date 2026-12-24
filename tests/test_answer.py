"""The first screen's question and answer (src/carddash/answer.py): the arithmetic, the words, and that README.md says
what the published data says."""

from __future__ import annotations

import datetime as dt
import itertools
import re

import pandas as pd
import pytest

from carddash.answer import (
    BEFORE, END, MEASURES, NO_ANSWER, QUESTION, SHARE, SHORT, START, _lead, answer, readme_block, write_readme,
)
from carddash.loader import read_facts, write_facts
from carddash.notices import NOTICES
from carddash.paths import Paths
from carddash.render import BENCHMARK_WINDOW, PANELS, render
from carddash.schema import coerce_facts
from conftest import REPO

TODAY = dt.date(2026, 12, 23)


def _facts(readings) -> pd.DataFrame:
    """One (average in 2015-2019, a year ago, now) per measure, newest quarter 2026 Q3."""
    rows = []
    for ((metric, entity, source), *_), (before, year_ago, now) in zip(MEASURES, readings):
        for day, value in (("2014-12-31", 99.0), ("2015-03-31", before - 1), ("2019-12-31", before + 1),
                           ("2025-09-30", year_ago), ("2026-06-30", 50.0), ("2026-09-30", now)):
            rows.append((metric, entity, "aggregate", "all", day, "Q", value, source, "2026-12-02T17:23:33Z"))
    return coerce_facts(pd.DataFrame(rows, columns=["metric", "entity", "entity_type", "tier", "period_end",
                                                    "period_type", "value", "source", "pulled_at"]))


def test_the_answer_uses_the_newest_quarter_the_year_before_and_the_2015_2019_mean():
    a = answer(_facts([(2.39, 2.98, 2.83), (4.36, 7.05, 6.87), (7.82, 12.41, 12.90)]), TODAY)
    assert a["question"] == QUESTION and a["loaded"] == "2026-12-02"
    assert a["lead"] == ("Less than they were a year ago on two of three measures, but more than before the pandemic on all "
                         "three.")
    assert a["lines"][0]["text"] == ("2.83% in 2026 Q3, down from 2.98% a year earlier; 2.39% on average in 2015-2019 "
                                     "(Federal Reserve)")
    assert "12.90% in 2026 Q3, up from 12.41%" in a["lines"][2]["text"]  # the one that disagrees is always shown
    assert BEFORE == BENCHMARK_WINDOW


@pytest.mark.parametrize(("readings", "lead"), [
    ([(2, 3, 4)] * 3, "More than they were a year ago on all three measures, and more than before the pandemic on all three."),
    ([(5, 3, 4)] * 3, "More than they were a year ago on all three measures, but less than before the pandemic on all three."),
    ([(5, 4, 4.001)] * 3, "About as much as they were a year ago on all three measures, and less than before the pandemic on all three."),
    ([(2, 3, 4), (4, 4, 4), (9, 5, 4)],
     "The three measures disagree on the past year, and they disagree on how that compares with before the pandemic."),
])
def test_the_words_follow_the_figures(readings, lead):
    assert answer(_facts(readings), TODAY)["lead"] == lead


@pytest.mark.parametrize(("befores", "lead"), [
    ((2, 2, 2), "all three are more than before the pandemic."),
    ((9, 9, 9), "all three are less than before the pandemic."),
    ((4, 4, 4), "all three are about as much as before the pandemic."),
    ((2, 2, 9), "two of three are more than before the pandemic."),
])
def test_a_three_way_split_on_the_past_year_reads_as_a_sentence(befores, lead):
    readings = [(b, year_ago, 4) for b, year_ago in zip(befores, (3, 4, 5))]
    assert answer(_facts(readings), TODAY)["lead"] == "The three measures disagree on the past year; " + lead


@pytest.mark.parametrize(("year_ago", "first"), [(5, "Less than"), (4, "About as much as"), (3, "More than")])
def test_a_split_on_the_pandemic_names_the_measures_not_they(year_ago, first):
    """After "Less than they were", a second "they" would be the Americans."""
    lead = answer(_facts([(b, year_ago, 4) for b in (2, 4, 9)]), TODAY)["lead"]
    assert lead == (f"{first} they were a year ago on all three measures, and the three disagree on how that compares "
                    "with before the pandemic.")


def _behind(readings, quarters: dict[int, int]) -> pd.DataFrame:
    """_facts with measure i's 2015-and-later history moved back `quarters[i]` quarters."""
    facts = _facts(readings)
    for i, n in quarters.items():
        late = (facts["metric"] == MEASURES[i][0][0]) & (facts["period_end"] >= "2025-01-01")
        facts.loc[late, "period_end"] = facts.loc[late, "period_end"] - pd.offsets.QuarterEnd(n)
    return facts


UP, DOWN, SAME = (2, 3, 4), (2, 5, 4), (2, 4, 4)  # all three above their 2015-2019 average
LATE = " There is no 2026 Q3 reading yet for balances 30 or more days late at US banks."


@pytest.mark.parametrize(("others", "lead"), [
    ((UP, UP), "More than they were a year ago on both measures with a 2026 Q3 reading, and more than before the pandemic on all three."),
    ((DOWN, DOWN), "Less than they were a year ago on both measures with a 2026 Q3 reading, but more than before the pandemic on all three."),
    ((SAME, SAME), "About as much as they were a year ago on both measures with a 2026 Q3 reading, and more than before the pandemic on all three."),
    ((UP, DOWN), "The two measures with a 2026 Q3 reading disagree on the past year; all three are more than before the pandemic."),
    ((UP, SAME), "The two measures with a 2026 Q3 reading disagree on the past year; all three are more than before the pandemic."),
])
@pytest.mark.parametrize("lagging", [UP, DOWN, SAME])
def test_a_measure_one_quarter_behind_is_named_and_not_counted_on_the_year(others, lead, lagging):
    a = answer(_behind([lagging, *others], {0: 1}), TODAY)
    assert a["lead"] == lead + LATE  # whichever way the lagging one moved
    assert "% in 2026 Q2, " in a["lines"][0]["text"] and "% in 2026 Q3, " in a["lines"][1]["text"]


def test_two_measures_one_quarter_behind_leave_one_to_count():
    a = answer(_behind([DOWN, UP, UP], {1: 1, 2: 1}), TODAY)
    assert a["lead"] == ("Less than they were a year ago on the one measure with a 2026 Q3 reading, but more than before the "
                         f"pandemic on all three. There is no 2026 Q3 reading yet for {SHORT[1]} or for {SHORT[2]}.")


def test_a_lagging_measure_and_a_split_on_the_pandemic():
    a = answer(_behind([(2, 3, 4), (4, 3, 4), (9, 3, 4)], {0: 1}), TODAY)
    assert a["lead"] == ("More than they were a year ago on both measures with a 2026 Q3 reading, and the three disagree on how "
                         "that compares with before the pandemic." + LATE)


def test_the_lead_is_true_for_every_mix_of_directions_and_lags():
    """Each claim in the lead is read back and checked against the signs it was made from."""
    words = {"less than": -1, "about as much as": 0, "more than": 1}
    for years in itertools.product((-1, 0, 1), repeat=3):
        for lags in ((), (0,), (1,), (2,), (0, 1), (0, 2), (1, 2)):
            for pasts in itertools.product((-1, 0, 1), repeat=3):
                counted = [y for i, y in enumerate(years) if i not in lags]
                lead = _lead(counted, list(pasts), [SHORT[i] for i in lags], "2026 Q3")
                said = re.match(r"(Less than|About as much as|More than) they were a year ago on (all three|two of three|both|the one)", lead)
                if said:
                    n = {"all three": 3, "two of three": 2, "both": 2, "the one": 1}[said[2]]
                    assert counted.count(words[said[1].lower()]) == n, lead
                    assert said[2] != "both" or len(counted) == 2, lead
                else:
                    assert "disagree on the past year" in lead and len(set(counted)) == len(counted) > 1, lead
                past = re.search(r"(less than|about as much as|more than) before the pandemic", lead)
                if past:
                    n = 3 if re.search(r"pandemic on all three\.|; all three are", lead) else 2
                    assert pasts.count(words[past[1]]) == n, lead
                else:
                    assert "disagree on how" in lead and len(set(pasts)) == 3, lead
                named = lead.partition("There is no 2026 Q3 reading yet for ")[2]
                assert [i for i, name in enumerate(SHORT) if name in named] == sorted(lags), lead


def test_a_series_that_lags_too_far_or_has_stopped_gives_no_answer():
    assert answer(_behind([UP] * 3, {0: 2}), TODAY)["lead"] == NO_ANSWER  # two quarters behind the others
    facts = _facts([UP] * 3)
    assert answer(facts, dt.date(2027, 6, 30))["lead"] != NO_ANSWER  # nine months after the quarter ended
    assert answer(facts, dt.date(2027, 7, 1))["lead"] == NO_ANSWER
    late = _behind([UP] * 3, {0: 1})  # the nine months run from the oldest of the three
    assert answer(late, dt.date(2027, 3, 31))["lead"] != NO_ANSWER
    assert answer(late, dt.date(2027, 4, 1)) == {"question": QUESTION, "lead": NO_ANSWER, "lines": [], "share": "", "loaded": None}


def test_a_missing_reading_gives_no_answer_rather_than_a_partial_one():
    facts = _facts([(2, 3, 4)] * 3)
    for gone in (facts["metric"] == "card_dq_rate_sa", facts["period_end"] == "2025-09-30"):
        a = answer(facts[~gone], TODAY)
        assert a["lead"] == NO_ANSWER and a["lines"] == []


def test_the_new_york_fed_readings_match_the_checked_in_workbook(hhdc_facts):
    fed = _facts([(2.39, 2.98, 2.83)])
    a = answer(coerce_facts(pd.concat([fed, hhdc_facts], ignore_index=True)), TODAY)
    assert a["lines"][1]["text"].startswith("6.97% in 2026 Q2, up from 6.93% a year earlier")
    assert a["lines"][2]["text"].startswith("12.92% in 2026 Q2")


def test_every_measure_links_to_a_chart_that_draws_it():
    charts = {c["id"]: c for p in PANELS for c in p["charts"]}
    for (metric, entity, source), _, _, chart in MEASURES:
        assert (metric, entity, source) in {(s["metric"], s["entity"], s["source"]) for s in charts[chart]["series"]}


def test_render_puts_the_same_answer_on_the_page_and_in_the_readme_beside_docs(tmp_paths, monkeypatch):
    monkeypatch.setattr("carddash.render.PANELS", [])
    facts = _facts([(2.39, 2.98, 2.83), (4.36, 7.05, 6.87), (7.82, 12.41, 12.90)])
    write_facts(facts, tmp_paths.facts_csv)
    assert tmp_paths.readme != REPO / "README.md"  # a test must never write the repository's own README
    tmp_paths.readme.write_text(f"# before\n\n{START}\nstale\n{END}\n\nafter\n", encoding="utf-8")
    html = render(tmp_paths, today=TODAY).read_text(encoding="utf-8")
    a = answer(facts, TODAY)
    readme = tmp_paths.readme.read_text(encoding="utf-8")
    assert readme == f"# before\n\n{readme_block(a)}\n\nafter\n"
    top = html.split("<header>")[1].split("</section>")[0]
    assert SHARE in top and SHARE in readme
    assert ('#what-the-answer-does-not-show">What this does not show, and how the three were chosen</a>') in top
    assert QUESTION in top and a["lead"] in top and all(x["text"] in top for x in a["lines"])


def test_a_readme_without_the_markers_is_left_alone(tmp_path):
    path = tmp_path / "README.md"
    assert write_readme(path, {}) is False
    path.write_text("nothing here\n", encoding="utf-8")
    assert write_readme(path, {}) is False and path.read_text(encoding="utf-8") == "nothing here\n"


def test_the_readme_says_what_the_published_data_says():
    """Against docs/data/facts.csv, the copy the render that wrote the README published. Not data/facts.csv: a night
    whose render dies commits new data without a new README, and this must not stop the next night from fixing it."""
    published = REPO / "docs" / "data" / "facts.csv"
    readme = Paths.from_root(REPO).readme.read_text(encoding="utf-8")
    want = readme_block(answer(read_facts(published), dt.datetime.now(dt.timezone.utc).date()))
    assert want in readme, "README.md's answer is not what the data says; run: python -m uv run carddash answer"
    assert readme.startswith(f"# {QUESTION}\n")


def test_the_readme_links_the_terms_of_every_source():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    table = re.search(r"## Sources and terms\n(.*?)\n## ", readme, re.S).group(1)
    assert not [s for s, n in NOTICES.items() if n.terms_url not in table]
