"""The eval gate: run the eval set and fail when a score drops below evals/thresholds.json.

RECORD_RUN=1 uv run pytest evals -s also writes a run record that a post can link to.
"""

import json
import os
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from ticket_triage.adapters.keyword_triage import KeywordTriage
from ticket_triage.evals.dataset import load_eval_set
from ticket_triage.evals.run import EvalRun, run_evals
from ticket_triage.evals.scorers import Thresholds, gate

EVALS = Path(__file__).parent
DATASET = EVALS / "dataset" / "tickets.jsonl"


def print_table(run: EvalRun) -> None:
    print(f"\n{'split':<8} {'cases':>5} {'schema':>7} {'category':>9} {'priority':>9}")
    for name in ("overall", "tune", "holdout"):
        s = getattr(run, name)
        print(
            f"{name:<8} {s.cases:>5} {s.schema_validity:>7.3f} "
            f"{s.category_accuracy:>9.3f} {s.priority_accuracy:>9.3f}"
        )


def record(run: EvalRun, cases: int) -> None:
    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    date = datetime.now(UTC).date().isoformat()
    body = {
        "date": date,
        "commit": commit,
        "dataset": DATASET.relative_to(EVALS.parent).as_posix(),
        "cases": cases,
        **run.model_dump(),
    }
    name = re.sub(r"[^\w.-]", "_", run.adapter)
    path = EVALS / "runs" / f"{date}-{name}.json"
    path.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")


def test_keyword_triage_meets_the_thresholds() -> None:
    cases = load_eval_set(DATASET)
    thresholds = Thresholds.model_validate_json((EVALS / "thresholds.json").read_text())
    run = run_evals(KeywordTriage(), cases)

    print_table(run)
    if os.environ.get("RECORD_RUN") == "1":
        record(run, len(cases))

    assert gate(run.overall, thresholds) == []
