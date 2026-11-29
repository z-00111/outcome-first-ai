# Archive — Outcome-First AI, Assignment v1.0 ("Independent Research")

This directory preserves an **earlier, separate research run** from 2026-11-29. It is kept
because it is part of the day's work, but it is **not** the basis of the v2.0 report in the
repository root. Do not merge its claims with the v2.0 claims; they are different programmes
with different substrates and different conclusions.

## Provenance

| Field | Value |
|---|---|
| OpenHands conversation | `db0b06c71d7e4e7dba3597007b4e9dbd` |
| Conversation title (fallback) | `# OUTCOME-FIRST AI ## Independent Research and ...` |
| Assignment | Outcome-First AI — Independent Research and Experimental Assignment, **Version 1.0** |
| Session window | 2026-11-29 06:28:36 → 07:39:03 UTC |
| Model | `openhands/deepseek-v4.1-flash` |
| Sandbox | `265KCqgLWhWSkMEKuuWgda` (was `PAUSED`; resumed read-only for extraction, then paused again) |
| Events (API count) | 677 (676 retrieved during archival) |
| Git history | 8 commits, head `bd7371030c93665ef675c73749ef495aa6350e9b` |
| Final report | `worktree/outcome-first-ai/MASTER_REPORT.md` (review handover) and `worktree/outcome-first-ai/final-report/CYCLE_1_REPORT.md` (assignment A–J format) |

The original session ended by packaging a handover ZIP and serving it locally. That ZIP is
preserved byte-for-byte at `worktree/outcome-first-ai-handover.zip`.

## Contents

```
README.md                    this file
v1.0-history.bundle          complete Git history (8 commits) as a bundle
worktree/                    full working tree as it stood at 07:17 UTC, minus .git
  outcome-first-ai/          the research package (reports, experiments, raw results, logs)
  outcome-first-ai-handover.zip   original handover ZIP (371,387 bytes)
  .gitignore
  workspace/                 empty nested directories present in the original workspace
                             (no files; Git does not track empty directories, so these
                             appear only in the source tarball, not in a clone)
```

## Integrity

```
a34c3e01d3c68162e06719a4b5c76fcb8551cf48e722f220741dbfdab38654a2  v1.0-history.bundle
2158336148361ee10fd548fcadffb92e231dc4a29387f5282b5eb58c0a9af136  worktree/outcome-first-ai-handover.zip
```

The ZIP hash also matches the value recorded in the original session's own event log, which
independently confirms the archived file is the one that was produced.

## Restoring the Git history

```bash
git clone v1.0-history.bundle v1.0-restored
cd v1.0-restored
git log --oneline        # 8 commits, head bd73710
```

The bundle contains `refs/heads/master` only. No remote was ever configured in that workspace.

## What v1.0 concluded (summary, for orientation only)

v1.0 ran nine executed experiments (E0, E0b, L1/L2, M1, A, A-2, A-3, H, H-2, G-LLM) and
concluded, among other things, that the programme's proposed metrics (EDI/EPV/REV) do not
survive symbolic analysis, that inadequacy detection works when data violate the model but not
otherwise, and that conceptual inadequacy the data do not violate is invisible to the agent
holding the concept. See `worktree/outcome-first-ai/MASTER_REPORT.md` for the full account,
including its own limitations and unrun experiments.

## What v2.0 did with it

Nothing. The v2.0 session (`98b170c5...`) began from an **empty repository** and its report
states: "Prior material: the assigned repository was empty (0 commits, no remote, no research
notes). Nothing from an earlier plan was available or used." The v2.0 work is therefore an
independent second attempt under Assignment v2.0, not a continuation of this archive.

## Note on transcripts

Raw conversation transcripts are **not** included in this repository because they contain live
credential material from the session environment. The conversation ID above is the canonical
pointer; the OpenHands conversation store retains the full event history.
