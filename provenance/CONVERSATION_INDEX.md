# Conversation index — where the work actually lives

The OpenHands UI showed **116 conversation boxes** ("different boxes on the left side") for this
account on 2026-11-29. They are not all research. This file records what each is, so a later
researcher can tell evidence from background noise.

Machine-readable list: [`conversation_index.csv`](conversation_index.csv) (116 rows).

## Summary

| Category | Count | Role |
|---|---|---|
| `research-v1.0` | 1 | Assignment v1.0, cycle-1 programme; archived under `archive/v1.0-independent-research/` |
| `research-v2.0` | 1 | Assignment v2.0; produced the canonical repository at the root of this repo |
| `final-preservation` | 1 | This pass: preservation, reconciliation, publication package |
| `unrelated-benchmark` | 113 | Short paired trivia prompts; **not** part of the research |

## The three research boxes

| Field | v1.0 | v2.0 (canonical) | Final preservation |
|---|---|---|---|
| Conversation ID | `db0b06c71d7e4e7dba3597007b4e9dbd` | `98b170c57ff24de3abd1c7e55ffe91f8` | `49bdc60e0cd24109a094d97f997559e2` |
| Title | `# OUTCOME-FIRST AI ## Independent Research and ...` | `# OUTCOME-FIRST AI — OPEN AUTONOMY AND CONTINUO...` | `# OUTCOME-FIRST AI — FINAL PRESERVATION, PUBLIC...` |
| Assignment | v1.0 — Independent Research | v2.0 — Open Autonomy and Continuous Validation | Final preservation |
| Window (UTC) | 06:28:36 → 07:39:03 | 07:50:31 → 08:39:52 | 08:51:57 → (this session) |
| Events (API count) | 677 | 495 | — |
| Sandbox | `265KCqgLWhWSkMEKuuWgda` | `7ADfMG19gCjlqhoEhDjFbO` | current sandbox |
| Sandbox state at review | `PAUSED` (resumed briefly, then paused) | `RUNNING` / finished | `RUNNING` |
| Git head | `bd73710` (8 commits) | `4a77df0` (2 commits) | — |
| Result | `outcome-first-ai-handover.zip` (371,387 B) | `REPORT.md` + `spike/` + `spike/runs/` | this repo |

## The 113 unrelated boxes

These were created in bursts at 06:35 and 07:02–07:05. They are short, paired prompts with a
minimal and a verbose variant, for example:

- 32 × "Name the capital of Australia. One word."
- 10 × "Invent a short name for a robot. Just the name."
- 10 × "Give me one word: a colour."
- ~30 pairs of other trivia (genetics, graph edges, free fall, means, areas, Python builtins,
  linear sales series), each asked in a terse and an elaborated form.

They contain no Outcome-First material and were excluded from the research archive. They are
listed in the CSV with category `unrelated-benchmark` so the exclusion is auditable rather than
assumed.

## Why raw transcripts are not committed

The session event streams contain live credential material (a bearer-style token and references
to `GITHUB_TOKEN` / `OPENHANDS_API_KEY`). They must not be published. The conversation IDs above
are the canonical pointers; the OpenHands conversation store retains the full history. A redacted
extract of the *decision-relevant* events is summarised in
[`CHRONOLOGY.md`](CHRONOLOGY.md).

## Cross-session relationship

v2.0 began from an **empty repository** and its report says no prior material was available or
used. v1.0 is therefore an independent earlier attempt, not a predecessor whose results feed
v2.0. The two use different substrates and reach different conclusions. Do not merge their
claims. The archive README records v1.0's provenance and hashes.
