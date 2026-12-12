from collections import Counter
from pathlib import Path

import pytest

from ticket_triage.evals.dataset import load_eval_set

DATASET = Path(__file__).parents[2] / "evals" / "dataset" / "tickets.jsonl"


def test_loads_the_checked_in_eval_set() -> None:
    cases = load_eval_set(DATASET)
    assert len(cases) == 50
    assert len({c.id for c in cases}) == 50
    assert Counter(c.split for c in cases) == {"tune": 40, "holdout": 10}


def test_holds_out_every_fifth_ticket() -> None:
    cases = load_eval_set(DATASET)
    assert [c.split == "holdout" for c in cases] == [(i + 1) % 5 == 0 for i in range(50)]


def test_names_the_line_of_a_bad_case(tmp_path: Path) -> None:
    bad = tmp_path / "bad.jsonl"
    bad.write_text(
        '{"id":"a","subject":"s","body":"b","split":"tune",'
        '"expected":{"category":"billing","priority":"low"}}\n'
        '{"id":"b","subject":"s","body":"b","split":"tune",'
        '"expected":{"category":"sales","priority":"low"}}\n'
    )
    with pytest.raises(ValueError, match="line 2"):
        load_eval_set(bad)
