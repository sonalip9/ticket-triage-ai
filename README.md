# ticket-triage-ai

Support-ticket triage behind a port, measured with evals. A ticket goes in; a category, a priority and a draft reply come out.

This is the code for the blog series **Shipping LLM Features Like Software**. Each post has a tag (`post-01`, `post-02`, ...) that shows the code as that post describes it. `docs/plan.md` says what each post adds and why.

## Layout

- `docs/plan.md`: the build plan, written before the code and updated by each post.
- `docs/spec.md`: what triage must do, and the rules the eval set is labelled against.
- `src/ticket_triage/domain/`: the ticket and result models (pydantic) and the `Triage` port.
- `src/ticket_triage/adapters/`: implementations of the port. `KeywordTriage` is a fake with hand-written rules and no model.
- `src/ticket_triage/evals/`: the eval set loader, the scorers and the eval runner.
- `tests/`: unit tests, mirroring `src/`.
- `evals/dataset/tickets.jsonl`: 50 synthetic, hand-labelled tickets (40 `tune`, 10 `holdout`).
- `evals/thresholds.json`: the scores CI must meet.
- `evals/runs/`: one JSON record per reported run.
- `AGENTS.md`: rules for coding agents working in this repo.

## Commands

You need [uv](https://docs.astral.sh/uv/getting-started/installation/).

```sh
uv sync                                  # Python 3.13, dependencies and dev tools
uv run pre-commit install                # lint and commit-message hooks
uv run ruff check . && uv run mypy       # lint and types
uv run pytest                            # unit tests
uv run pytest evals -s                   # the eval gate
RECORD_RUN=1 uv run pytest evals -s      # also writes a run record to evals/runs/
```
