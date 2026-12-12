import pytest
from pydantic import ValidationError

from ticket_triage.domain.ticket import CATEGORIES, PRIORITIES, Ticket, TriageResult


def test_lists_every_category_and_priority_in_the_spec() -> None:
    assert CATEGORIES == ("billing", "bug", "account_access", "feature_request", "how_to")
    assert PRIORITIES == ("low", "medium", "high", "urgent")


def test_accepts_a_valid_result() -> None:
    result = TriageResult(category="billing", priority="high", draft_reply="Thanks, we're on it.")
    assert result.category == "billing"


@pytest.mark.parametrize(
    "fields",
    [
        {"category": "sales", "priority": "high", "draft_reply": "Hi"},
        {"category": "billing", "priority": "critical", "draft_reply": "Hi"},
        {"category": "billing", "priority": "high", "draft_reply": ""},
    ],
)
def test_rejects_a_result_outside_the_spec(fields: dict[str, str]) -> None:
    with pytest.raises(ValidationError):
        TriageResult.model_validate(fields)


def test_rejects_a_ticket_without_an_id() -> None:
    with pytest.raises(ValidationError):
        Ticket(id="", subject="Help", body="")
