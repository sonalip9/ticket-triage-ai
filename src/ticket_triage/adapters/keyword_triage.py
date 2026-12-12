"""A fake adapter: hand-written keyword rules, no model.

It lets the port, the eval set and the CI gate be built and tested before any model is called,
and its score is the floor a model has to beat.
"""

import re

from ticket_triage.domain.ticket import Category, Priority, Ticket, TriageResult
from ticket_triage.domain.triage import TriageOutcome, ValidAnswer

_CATEGORY_RULES: list[tuple[Category, re.Pattern[str]]] = [
    (
        "account_access",
        re.compile(
            r"password|log ?in|sign(ed)? ?(in|out)|locked|2fa|two-factor|sso|authenticator"
            r"|access denied|owner",
            re.IGNORECASE,
        ),
    ),
    (
        "billing",
        re.compile(
            r"invoice|charge|refund|billing|payment|card|receipt|plan|price|tax|seat|discount"
            r"|renewal",
            re.IGNORECASE,
        ),
    ),
    (
        "feature_request",
        re.compile(
            r"would (love|be great|help)|could you add|please add|any chance|support .+\?"
            r"|would you consider|it would save",
            re.IGNORECASE,
        ),
    ),
    (
        "bug",
        re.compile(
            r"error|crash|broken|bug|\b5\d\d\b|fails?|not working|stopped working|missing"
            r"|disappeared|don't match|late|wrong",
            re.IGNORECASE,
        ),
    ),
]

_URGENT = re.compile(
    r"nobody|whole team|everyone|all users|hundreds|data leak|another company|can't see it",
    re.IGNORECASE,
)
_HIGH = re.compile(
    r"locked|can't (get|finish|sign)|charged twice|refund|suspended|lose|never arrives|loop",
    re.IGNORECASE,
)

_DRAFT_REPLY = "Thanks for writing in. We've logged this and will get back to you shortly."


def _categorise(text: str) -> Category:
    return next((category for category, rule in _CATEGORY_RULES if rule.search(text)), "how_to")


def _prioritise(text: str, category: Category) -> Priority:
    if _URGENT.search(text):
        return "urgent"
    if _HIGH.search(text):
        return "high"
    if category in ("feature_request", "how_to"):
        return "low"
    return "medium"


class KeywordTriage:
    id = "keyword-rules@1"

    def triage(self, ticket: Ticket) -> TriageOutcome:
        text = f"{ticket.subject}\n{ticket.body}"
        category = _categorise(text)
        return ValidAnswer(
            TriageResult(
                category=category,
                priority=_prioritise(text, category),
                draft_reply=_DRAFT_REPLY,
            )
        )
