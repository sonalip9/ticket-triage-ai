import pytest

from ticket_triage.adapters.keyword_triage import KeywordTriage
from ticket_triage.domain.ticket import Category, Ticket, TriageResult
from ticket_triage.domain.triage import ValidAnswer


def triage(subject: str, body: str = "") -> TriageResult:
    outcome = KeywordTriage().triage(Ticket(id="x", subject=subject, body=body))
    assert isinstance(outcome, ValidAnswer)
    return outcome.result


def test_always_returns_a_valid_answer() -> None:
    assert triage("anything at all").draft_reply


@pytest.mark.parametrize(
    ("subject", "category"),
    [
        ("Refund please", "billing"),
        ("Forgot my password", "account_access"),
        ("The page shows an error", "bug"),
        ("Could you add a calendar?", "feature_request"),
        ("Where do I find reports?", "how_to"),
    ],
)
def test_puts_each_ticket_in_its_category(subject: str, category: Category) -> None:
    assert triage(subject).category == category


def test_marks_an_outage_for_everyone_as_urgent() -> None:
    assert triage("Nobody can load the app", "The whole team gets errors").priority == "urgent"


def test_gives_questions_and_requests_a_low_priority() -> None:
    assert triage("Could you add dark mode?").priority == "low"
