"""The question on the first screen of the page and of README.md, and its answer, computed from facts.

No model writes the answer and nobody types it: `answer` counts how many of the three measures below moved which way,
and `write_readme` puts the result between two markers in README.md. render() does both on every refresh, so the two
first screens cannot disagree with the data or with each other.

All three measures are always shown. They can disagree: in 2026 Q3 the share of balances already 90+ days late was
still above its level a year earlier while the other two had fallen. The count in the lead says so.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import pandas as pd

from .schema import shift_period

QUESTION = "Are Americans falling behind on their credit cards?"
BEFORE = (dt.date(2015, 1, 1), dt.date(2019, 12, 31))  # render.BENCHMARK_WINDOW; a test holds the two together
NO_ANSWER = "No answer right now: a reading this needs is missing from the data."

# (metric, entity, source), what it measures, who publishes it, the chart it is drawn on. Every one is a percent, quarterly.
MEASURES = [
    (("card_dq_rate_sa", "COMBANKS_ALL", "fred"),
     "Card balances 30 or more days late at US banks", "Federal Reserve", "card_dq"),
    (("hhdc_card_transition_dq90", "CCP_ALL", "nyfed_hhdc"),
     "Card balances that became 90 or more days late over the past year", "New York Fed, credit reports",
     "dq_flow_by_loan_type"),
    (("hhdc_card_dq90_rate_balances", "CCP_ALL", "nyfed_hhdc"),
     "All card balances 90 or more days late, including old written-off debt still on credit reports",
     "New York Fed, credit reports", "dq_by_loan_type"),
]

START = "<!-- answer:start - written by `carddash refresh` and `carddash answer`, do not edit by hand -->"
END = "<!-- answer:end -->"


def _sign(a: float, b: float) -> int:
    """Compared as printed, to two decimals, so the words never contradict the figures beside them."""
    a, b = round(a, 2), round(b, 2)
    return (a > b) - (a < b)


def _vote(signs: list[int], words: dict[int, str], split: str) -> tuple[int | None, str]:
    """The direction most measures moved in, and how many did."""
    top = max(set(signs), key=signs.count)
    n = signs.count(top)
    if n == 1:
        return None, split
    return top, f"{words[top]} on {'all three' if n == 3 else 'two of three'}"


def answer(facts: pd.DataFrame, today: dt.date) -> dict:
    """{'question', 'lead', 'lines': [{'label', 'text', 'chart'}], 'loaded'}; no lines when a reading is missing."""
    lines, on_year, on_before, loaded = [], [], [], []
    for (metric, entity, source), label, publisher, chart in MEASURES:
        s = facts[(facts["metric"] == metric) & (facts["entity"] == entity) & (facts["source"] == source)
                  & (facts["tier"] == "all") & (facts["period_type"] == "Q")
                  & (facts["period_end"].dt.date <= today)].sort_values("period_end")
        values = dict(zip(s["period_end"].dt.date, s["value"].astype(float)))
        newest = max(values, default=None)
        year_ago = values.get(shift_period(newest, "Q", -4)) if newest else None
        before = [v for d, v in values.items() if BEFORE[0] <= d <= BEFORE[1]]
        if year_ago is None or not before:
            return {"question": QUESTION, "lead": NO_ANSWER, "lines": [], "loaded": None}
        now, mean = values[newest], sum(before) / len(before)
        on_year.append(_sign(now, year_ago))
        on_before.append(_sign(now, mean))
        moved = {-1: "down from", 0: "the same as the", 1: "up from"}[on_year[-1]]
        lines.append({"label": label, "chart": chart,
                      "text": f"{now:.2f}% in {newest.year} Q{newest.month // 3}, {moved} {year_ago:.2f}% a year "
                              f"earlier; {mean:.2f}% on average in {BEFORE[0].year}-{BEFORE[1].year} ({publisher})"})
        loaded.append(str(s["pulled_at"].iloc[-1])[:10])
    y, on_the_year = _vote(on_year, {-1: "Less than a year ago", 0: "About as much as a year ago", 1: "More than a year ago"},
                           "The three measures disagree on the past year")
    b, on_the_past = _vote(on_before, {-1: "less than before the pandemic", 0: "about as much as before the pandemic",
                                       1: "more than before the pandemic"},
                           "they disagree on how that compares with before the pandemic")
    joint = ", but " if y and b and y != b else ", and "
    return {"question": QUESTION, "lead": f"{on_the_year}{' measures' if y is not None else ''}{joint}{on_the_past}.", "lines": lines, "loaded": max(loaded)}


def readme_block(a: dict) -> str:
    """What stands between the markers in README.md. No clock in it: it changes only when the data does."""
    out = [START, f"**{a['lead']}**", ""]
    out += [f"- {x['label']}: {x['text']}." for x in a["lines"]]
    if a["lines"]:
        out += ["", f"Newest of these readings loaded {a['loaded']}."]
    return "\n".join(out + [END])


def write_readme(path: Path, a: dict) -> bool:
    """Replace the block in the README at `path`. False when there is no such file or no markers in it: the nightly
    must not fail over a README, and tests/test_answer.py is what notices."""
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    start, end = text.find(START), text.find(END)
    if start < 0 or end < start:
        return False
    path.write_text(text[:start] + readme_block(a) + text[end + len(END):], encoding="utf-8", newline="\n")
    return True
