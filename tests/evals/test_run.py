from ticket_triage.domain.ticket import Ticket, TriageResult
from ticket_triage.domain.triage import InvalidAnswer, TriageOutcome, ValidAnswer
from ticket_triage.evals.dataset import EvalCase
from ticket_triage.evals.run import run_evals
from ticket_triage.evals.scorers import Expected


class AlwaysBilling:
    id = "always-billing@test"

    def triage(self, ticket: Ticket) -> TriageOutcome:
        if ticket.id == "broken":
            return InvalidAnswer(error="not JSON")
        return ValidAnswer(TriageResult(category="billing", priority="low", draft_reply="Hi"))


def case(id: str, split: str, category: str) -> EvalCase:
    return EvalCase.model_validate(
        {
            "id": id,
            "subject": "s",
            "body": "b",
            "split": split,
            "expected": {"category": category, "priority": "low"},
        }
    )


def test_reports_each_split_and_lists_the_failures() -> None:
    cases = [
        case("a", "tune", "billing"),
        case("b", "tune", "bug"),
        case("broken", "holdout", "billing"),
    ]
    run = run_evals(AlwaysBilling(), cases)

    assert run.adapter == "always-billing@test"
    assert (run.overall.cases, run.tune.cases, run.holdout.cases) == (3, 2, 1)
    assert run.tune.category_accuracy == 0.5
    assert run.holdout.schema_validity == 0
    assert [f.id for f in run.failures] == ["b", "broken"]
    assert run.failures[0].expected == Expected(category="bug", priority="low")
    assert run.failures[1].got == {"error": "not JSON"}
