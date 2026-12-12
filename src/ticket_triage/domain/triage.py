"""The Triage port. Every model, and the fake, sits behind it."""

from dataclasses import dataclass
from typing import Protocol

from ticket_triage.domain.ticket import Ticket, TriageResult


@dataclass(frozen=True)
class ValidAnswer:
    result: TriageResult


@dataclass(frozen=True)
class InvalidAnswer:
    """A model answered with something that is not a valid TriageResult.

    Adapters return this instead of raising, so the evals can count it.
    """

    error: str
    raw: object = None


TriageOutcome = ValidAnswer | InvalidAnswer


class Triage(Protocol):
    @property
    def id(self) -> str:
        """Names the adapter and its pinned model, for run records."""
        ...

    def triage(self, ticket: Ticket) -> TriageOutcome: ...
