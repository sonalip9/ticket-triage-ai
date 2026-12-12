# Agent guide

Rules for any coding agent (Claude Code, Codex, Cursor and others) working in this repo. Read `docs/plan.md` first: it says what the current post adds and what is out of scope.

## Commands

```sh
uv sync                                  # install, including dev tools
uv run pre-commit install                # once per clone: lint and commit-message hooks
uv run ruff check . && uv run ruff format --check .
uv run mypy
uv run pytest                            # unit tests (tests/)
uv run pytest evals -s                   # the eval gate
RECORD_RUN=1 uv run pytest evals -s      # also writes a run record to evals/runs/
```

Run all of them before you say a change is done.

## How to work here

- **Plan first.** A change that adds a feature or a post starts by updating `docs/plan.md` in the same pull request.
- **Tests first** on domain and eval logic: write the failing test, then the code.
- **Ports and adapters.** `src/ticket_triage/domain/` imports nothing from `adapters/` or any vendor SDK. Every model goes behind the `Triage` port in its own adapter.
- **Validate at the seam.** An adapter turns model output into a `TriageResult` with pydantic. An answer that fails validation comes back as `InvalidAnswer`, never as an exception.
- **Small, conventional commits.** One concern per commit, in the Conventional Commits format (`feat(evals): ...`). The commit-msg hook checks it. PR titles use the same format.
- **Pull requests only.** Never push to `main`.
- **No refactors beyond the task** without asking.

## Evals

- `docs/spec.md` decides every label. If a label looks wrong, fix the spec or the label in one commit, and say so in the PR.
- Tune prompts and rules against the `tune` split only. Never look at `holdout` failures while tuning.
- Every number in a post comes from a file in `evals/runs/`, with its date, commit and pinned model ID.
- Never lower a threshold in `evals/thresholds.json` to make CI pass.
- CI must never call a paid model. Use the fake adapter or recorded responses.

## Secrets

This repo is public. Never commit keys, tokens or `.env` files, and never print a secret in a command or its output. API keys come from environment variables, and `.env.example` lists their names with no values.
