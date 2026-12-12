"""Run the eval set through one adapter."""

from pydantic import BaseModel

from ticket_triage.domain.ticket import Ticket
from ticket_triage.domain.triage import Triage, ValidAnswer
from ticket_triage.evals.dataset import EvalCase, Split
from ticket_triage.evals.scorers import CaseScore, Expected, Summary, score_case, summarise


class Failure(BaseModel):
    id: str
    expected: Expected
    got: dict[str, str]


class EvalRun(BaseModel):
    adapter: str
    overall: Summary
    tune: Summary
    holdout: Summary
    failures: list[Failure]


def run_evals(triage: Triage, cases: list[EvalCase]) -> EvalRun:
    """Run every case through the adapter one at a time, so rate-limited models are not flooded."""
    scored: list[tuple[EvalCase, CaseScore, dict[str, str]]] = []
    for case in cases:
        outcome = triage.triage(Ticket(id=case.id, subject=case.subject, body=case.body))
        got: dict[str, str] = (
            {"category": outcome.result.category, "priority": outcome.result.priority}
            if isinstance(outcome, ValidAnswer)
            else {"error": outcome.error}
        )
        scored.append((case, score_case(case.expected, outcome), got))

    def of(split: Split | None = None) -> Summary:
        return summarise([s for c, s, _ in scored if split is None or c.split == split])

    return EvalRun(
        adapter=triage.id,
        overall=of(),
        tune=of("tune"),
        holdout=of("holdout"),
        failures=[
            Failure(id=c.id, expected=c.expected, got=got)
            for c, s, got in scored
            if not (s.category_correct and s.priority_correct)
        ],
    )
