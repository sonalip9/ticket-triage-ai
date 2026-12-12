from ticket_triage.domain.ticket import Category, Priority, TriageResult
from ticket_triage.domain.triage import InvalidAnswer, ValidAnswer
from ticket_triage.evals.scorers import (
    CaseScore,
    Expected,
    Summary,
    Thresholds,
    gate,
    score_case,
    summarise,
)

EXPECTED = Expected(category="billing", priority="high")


def answer(category: Category, priority: Priority) -> ValidAnswer:
    return ValidAnswer(TriageResult(category=category, priority=priority, draft_reply="Thanks."))


def score(schema_valid: bool, category_correct: bool, priority_correct: bool) -> CaseScore:
    return CaseScore(
        schema_valid=schema_valid,
        category_correct=category_correct,
        priority_correct=priority_correct,
    )


def test_marks_an_invalid_answer_wrong_on_every_metric() -> None:
    assert score_case(EXPECTED, InvalidAnswer(error="not JSON")) == score(False, False, False)


def test_scores_category_and_priority_separately() -> None:
    assert score_case(EXPECTED, answer("billing", "low")) == score(True, True, False)


def test_turns_case_scores_into_shares() -> None:
    summary = summarise(
        [
            score(True, True, False),
            score(True, False, False),
            score(False, False, False),
            score(True, True, True),
        ]
    )
    assert summary == Summary(
        cases=4, schema_validity=0.75, category_accuracy=0.5, priority_accuracy=0.25
    )


def test_returns_zeros_for_an_empty_run() -> None:
    assert summarise([]).category_accuracy == 0


SUMMARY = Summary(cases=10, schema_validity=1, category_accuracy=0.7, priority_accuracy=0.5)


def test_passes_when_every_metric_meets_its_threshold() -> None:
    thresholds = Thresholds(schema_validity=1, category_accuracy=0.7, priority_accuracy=0.5)
    assert gate(SUMMARY, thresholds) == []


def test_names_each_metric_that_drops_below_its_threshold() -> None:
    thresholds = Thresholds(schema_validity=1, category_accuracy=0.8, priority_accuracy=0.6)
    assert gate(SUMMARY, thresholds) == [
        "category_accuracy 0.700 is below 0.8",
        "priority_accuracy 0.500 is below 0.6",
    ]
