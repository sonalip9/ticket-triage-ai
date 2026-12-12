# Triage spec

A support ticket (subject and body) goes in. Out comes a category, a priority and a short draft reply. This file is the contract the eval set is labelled against: when a label is in doubt, this file decides, and a change here means relabelling.

## Categories

| Category | Use it when the ticket is mainly about |
| --- | --- |
| `billing` | Charges, refunds, invoices, receipts, plans, plan limits and payments, including a payment page that fails. |
| `bug` | Something in the product behaving wrongly: errors, crashes, missing data, wrong numbers, slow or missing notifications. |
| `account_access` | Signing in, passwords, two-factor codes, SSO, sessions, roles and who can get into the workspace. |
| `feature_request` | Something the product does not do yet and the customer would like it to. |
| `how_to` | How to use something the product already does, including settings the customer can't find. |

A ticket that asks "how do I" about access or billing settings is `how_to` when the setting exists and the customer only needs to find it, and `account_access` or `billing` when something is wrong with their own account.

## Priorities

| Priority | Use it when |
| --- | --- |
| `urgent` | Many users or the whole customer are affected and the product is unusable for them, or data is lost or exposed. |
| `high` | One person or one role is blocked from core work with no workaround, or the customer was charged wrongly or risks suspension. |
| `medium` | Something is broken or wrong but there is a workaround, or a billing or access task has a near deadline. |
| `low` | Questions, feature requests and cosmetic issues. |

## Draft reply

One to four sentences, in plain words, that acknowledge the problem and say the next step. It never promises a refund, a date or a fix. The eval set does not score the draft reply yet: post 4 adds that.

## The eval set

`evals/dataset/tickets.jsonl` holds 50 synthetic tickets, written for this repo with no real customer data. Each line has the ticket, the expected category and priority, and a split: 40 `tune` tickets and 10 `holdout` tickets (every fifth ticket). Prompts and rules may be tuned against `tune` only; `holdout` is reported separately and never used while tuning.
