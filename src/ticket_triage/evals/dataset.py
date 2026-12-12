"""Load the labelled eval set from JSONL."""

from pathlib import Path
from typing import Literal

from pydantic import ValidationError

from ticket_triage.domain.ticket import Ticket
from ticket_triage.evals.scorers import Expected

Split = Literal["tune", "holdout"]


class EvalCase(Ticket):
    split: Split
    expected: Expected


def load_eval_set(path: Path) -> list[EvalCase]:
    cases = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            cases.append(EvalCase.model_validate_json(line))
        except ValidationError as error:
            raise ValueError(f"{path} line {number}: {error}") from error
    return cases
