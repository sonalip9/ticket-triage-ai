# Build plan

This repo is the reference code for the blog series **Shipping LLM Features Like Software**. This plan is written before any code. Each post's pull request starts by updating it, so a reader can see what was decided and why before seeing the diff.

## Goal

Support-ticket triage that a team could ship: a ticket goes in, a category, a priority and a draft reply come out, and every claim about quality comes from an eval run that is checked in.

## Decisions

| Decision | Choice | Why |
| --- | --- | --- |
| Language | Python 3.13 | One stack for every post: the evals, the Dash dashboard in post 3, RAG in post 4 and the MCP server in post 5. Most LLM eval and RAG examples that readers will find are in Python. |
| Packages | uv, with `uv.lock` checked in | One tool for the Python version, the virtual env and the lock file. |
| Lint and format | ruff | One fast tool for both. |
| Types | mypy in strict mode, with the pydantic plugin | Catches wrong shapes before a test runs. |
| Tests | pytest | Unit tests in `tests/`, which mirrors `src/`. The eval suite lives in `evals/` and runs as its own pytest run. |
| Schemas | pydantic v2 | Model output is validated at the adapter boundary, and a failed validation is counted as a result, not raised. |
| Architecture | Port and adapters | `Triage` is a port the app owns. Every model, and a no-model fake, sits behind it, so vendor SDKs never reach the domain. |
| Commits | Conventional Commits, checked by a pre-commit hook | Small commits, one concern each. PR titles follow the same format. |
| Secrets | None in the repo | The repo is public. Keys come from the environment in post 2 onwards, `.env` is ignored, and a pre-commit hook blocks private keys. |
| CI cost | Zero | CI runs the fake adapter, or recorded model responses from post 2 onwards, so it never calls a paid model and never hits a rate limit. |

## Layout

```text
docs/plan.md          this file
docs/spec.md          what triage must do; the eval set is labelled against it
src/ticket_triage/
  domain/             Ticket, TriageResult and the Triage port
  adapters/           implementations of the port
  evals/              dataset loader, scorers, runner
tests/                unit tests, mirroring src/
evals/
  dataset/            the labelled tickets (JSONL)
  thresholds.json     the scores CI must meet
  runs/               one JSON record per reported run
  test_triage_eval.py the eval gate
AGENTS.md             rules for coding agents (CLAUDE.md points here)
```

## Post 1: evals before features

In scope:

1. Write `docs/spec.md`: categories, priorities, the draft reply, and the eval set's rules.
2. Domain models and the `Triage` port, tests first.
3. Scorers for schema validity, category accuracy and priority accuracy, plus a gate that names each metric below its threshold, tests first.
4. `KeywordTriage`, a fake with hand-written rules and no model. Its score is the floor any model has to beat.
5. 50 synthetic, hand-labelled tickets: 40 `tune` and 10 `holdout` (every fifth ticket).
6. The eval runner and the gate, with run records written to `evals/runs/`.
7. CI: ruff, mypy, unit tests and the eval gate on every pull request.

Out of scope until a later post: any model call (post 2), cost and latency tracking (post 3), scoring the draft reply (post 4), and the MCP server (post 5).

Done when CI passes, a run record exists for the commit the post cites, and a deliberate regression in the rules makes the gate fail.

## Later posts

| Post | Adds | Plan change |
| --- | --- | --- |
| 2. Same port, different models | Adapters for free-tier models, recorded responses for CI | Pin model IDs in run records. |
| 3. Observability on a budget | Traces, cost and latency per run, a Dash dashboard | Dash app in the same uv project. |
| 4. Drafting replies with RAG | Retrieval over help articles, a draft-reply scorer | New eval metric and threshold. |
| 5. An MCP server for triage | The port exposed as an MCP tool with the official Python SDK | A second entry point; the domain stays as it is. |

## Open decisions

- **Label check:** Sonali reviews the 50 labels in `evals/dataset/tickets.jsonl` before post 1 is merged.
- **License:** not chosen yet, so there is no LICENSE file.
- **Tags:** `post-01` to `post-05` are created by Sonali after each merge.
