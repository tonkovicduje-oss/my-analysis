# Limitation of the instruction/plan snapshots

The two files

- `evidence/instructions_before_workflow.md`
- `evidence/plan_before_workflow.md`

are genuine byte-identical copies of `AGENTS.md` and `plan.md`, but their
filenames are misleading about **when** they were made.

## Confirmed timeline

| Event | Time (local, 2026-12-02) |
|---|---|
| Supervised workflow steps 1–4 ran | 20:06–20:16 |
| `plan.md` last modified | 20:35:50 |
| `Copy-Item` issued for the two snapshots | 20:44:10 |
| Snapshot files created | 20:44:37 |

## Consequence

The snapshots were created **after** the supervised workflow, and `plan.md` was
last modified after the workflow as well. They therefore are **not** pre-workflow
snapshots and must not be cited as evidence of the instructions or plan as they
stood before the workflow began. They record the files as they stood at
20:44:37 only.

The files are preserved unchanged. Their hashes still match the current
`AGENTS.md` and `plan.md`:

| Source | Snapshot | SHA-256 |
|---|---|---|
| `AGENTS.md` | `evidence/instructions_before_workflow.md` | `3BA82B00DD6E79367A84C7D9BA272E705099BD4E96C9CA571DBA922FCF48D847` |
| `plan.md` | `evidence/plan_before_workflow.md` | `ADC43EEF61B1DD80216A7AD7E498DFA893024777E25AC93A190449C73F5453A3` |

This limitation is also recorded in `prompts/session_log.md` and
`evidence/concern11/investigation.md`.
