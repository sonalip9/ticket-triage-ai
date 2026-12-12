"""Score one triage answer, sum a run up, and gate it on thresholds."""

from pydantic import BaseModel, ConfigDict

from ticket_triage.domain.ticket import Category, Priority
from ticket_triage.domain.triage import TriageOutcome, ValidAnswer


class Expected(BaseModel):
    model_config = ConfigDict(frozen=True)

    category: Category
    priority: Priority


class CaseScore(BaseModel):
    model_config = ConfigDict(frozen=True)

    schema_valid: bool
    category_correct: bool
    priority_correct: bool


class Thresholds(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    schema_validity: float
    category_accuracy: float
    priority_accuracy: float


class Summary(Thresholds):
    cases: int


def score_case(expected: Expected, outcome: TriageOutcome) -> CaseScore:
    if not isinstance(outcome, ValidAnswer):
        return CaseScore(schema_valid=False, category_correct=False, priority_correct=False)
    return CaseScore(
        schema_valid=True,
        category_correct=outcome.result.category == expected.category,
        priority_correct=outcome.result.priority == expected.priority,
    )


def _share(flags: list[bool]) -> float:
    return sum(flags) / len(flags) if flags else 0.0


def summarise(scores: list[CaseScore]) -> Summary:
    return Summary(
        cases=len(scores),
        schema_validity=_share([s.schema_valid for s in scores]),
        category_accuracy=_share([s.category_correct for s in scores]),
        priority_accuracy=_share([s.priority_correct for s in scores]),
    )


def gate(summary: Summary, thresholds: Thresholds) -> list[str]:
    """Return one message per metric below its threshold. An empty list means the gate passes."""
    messages = []
    for metric, threshold in thresholds.model_dump().items():
        value = getattr(summary, metric)
        if value < threshold:
            messages.append(f"{metric} {value:.3f} is below {threshold:g}")
    return messages
