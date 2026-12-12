"""The ticket and the result triage must produce, as defined in docs/spec.md."""

from typing import Literal, get_args

from pydantic import BaseModel, ConfigDict, Field

Category = Literal["billing", "bug", "account_access", "feature_request", "how_to"]
Priority = Literal["low", "medium", "high", "urgent"]

CATEGORIES: tuple[Category, ...] = get_args(Category)
PRIORITIES: tuple[Priority, ...] = get_args(Priority)


class Ticket(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str = Field(min_length=1)
    subject: str
    body: str


class TriageResult(BaseModel):
    """What a triage must produce. Adapters validate model output against this at the seam."""

    model_config = ConfigDict(frozen=True)

    category: Category
    priority: Priority
    draft_reply: str = Field(min_length=1)
