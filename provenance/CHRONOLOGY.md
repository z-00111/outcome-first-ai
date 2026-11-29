# Chronology of the 2026-11-29 Outcome-First AI work

All times are UTC and come from platform event timestamps or Git commit dates. `LOG.md` uses a
different, narrative clock (07:50 → 10:05) that does **not** match wall-clock; see `ERRATA.md`
E-002. The real v2.0 session lasted about 49 minutes.

## v1.0 — Assignment v1.0, cycle 1 (separate programme)

| Time | Event |
|---|---|
| 06:28:36 | Conversation `db0b06c7…` starts. Assignment v1.0 ("Independent Research and Experimental Assignment"). |
| 06:29–07:08 | Literature verification (Crossref/OpenAlex), metric analysis (M1), Experiment A (6,300 runs), A-2, A-3, H, H-2, G-LLM pilot. |
| 07:08:18 | Commit `0876b03` — "Outcome-First AI: cycle 1 research programme". |
| 07:08:49 | Commit `9ec3bd2` — correct two numerical/claim precision issues. |
| 07:16:06 | Commit `855400f` — review handover package (MASTER_REPORT, FILE_MANIFEST, README). |
| 07:16:44–07:17:05 | Commits `59a800f`, `70c47f8`, `ef214ad` — packaging/count fixes. |
| 07:17:29 | Commit `5ec2eb3` — self-verifying AUROC audit recipe. |
| 07:17:55 | Commit `bd73710` — final handover commit (head of v1.0). |
| 07:38–07:39 | Handover ZIP served locally; session ends 07:39:03. |

v1.0 produced a 371,387-byte handover ZIP (SHA-256 `21583361…a9af136`) and an 8-commit history.
It is preserved under `archive/v1.0-independent-research/`.

## v2.0 — Assignment v2.0, canonical repository

| Time | Event |
|---|---|
| 07:50:31 | Conversation `98b170c5…` starts. Assignment v2.0 ("Open Autonomy and Continuous Experimental Validation"). Repository is empty (0 commits, no remote). |
| 07:52:59 | First substrate self-test (`python -m spike.tasks`). |
| 07:53–07:57 | Substrate design iterations; smoke tests. |
| 07:55–08:17 | Neural probes: `diag`, `diag2`, `diag3`, `diag_format`; Qwen 0.5B and a 1.5B bf16 probe (inconclusive). |
| 08:17:53 | EXP-2 first run (n=80, seed 7) → `exp2.json` at 08:17:54. |
| 08:18:47 | EXP-3 first run (5 seeds × 40) → `exp3.json`. |
| 08:19:21 | EXP-4 first run → `exp4.json` at 08:19:22. |
| 08:19:43 | EXP-5 first run (n=70) → `exp5.json` at 08:19:45. |
| 08:19:58–08:20:12 | EXP-5 rewritten to add a non-tautological cross-tabulation; re-run → `exp5.json` at 08:20:02. |
| 08:20:30 | EXP-1 (Qwen2.5-0.5B) launched in background. |
| 08:20:41 | EXP-6 → `exp6.json` at 08:20:41. |
| 08:20:52 | EXP-7 → `exp7.json` at 08:20:56. |
| **08:21:09** | **INC-003 fix:** `Method.fresh()` added to `spike/methods.py` (stateful-object bug). |
| 08:21:12 | EXP-4 re-run after fix → `exp4.json` (with paired 900-item test). |
| 08:21:42 | EXP-2 re-run after fix → `exp2.json`. |
| 08:23:28 | `REPORT.md` first written. |
| 08:23:46 | `LOG.md` first written. |
| 08:23:52 | **Commit `b326a73`** — initial research spike (43 files, 3,731 insertions). |
| 08:24:03–08:24:08 | EXP-8 written and run (negative control) → `exp8.json` at 08:24:08. |
| 08:24:44 | EXP-1 stalled under CPU contention; the stalled process is killed (only that process). |
| 08:33–08:38 | EXP-1 re-run alone; completes → `exp1_qwen05b.json` at 08:38:00. |
| 08:38:25 | `REPORT.md` reconciled: summary table, §3, §9, reproduce section, resource record. |
| 08:39:10 | **Commit `4a77df0`** — "Add EXP-8, full neural-subject results, and closure record". |
| 08:39:21 | Last event of the v2.0 session. |

## Final preservation pass (this session)

| Time | Event |
|---|---|
| 08:51:57 | Conversation `49bdc60e…` starts (final preservation assignment). |
| 08:52–08:56 | Empty workspace verified; research located in the two earlier boxes via the Cloud API. |
| 08:54–08:55 | v2.0 repository archived (`tar` + `git bundle`) and restored here with both commits. |
| 08:56–08:58 | v1.0 sandbox resumed, archived (worktree + 8-commit bundle + ZIP), then paused. |
| 08:58–09:00 | Full event histories retrieved; 116 boxes classified (3 research, 113 unrelated). |
| 09:00–09:02 | EXP-2 … EXP-8 re-executed in a fresh container; all seven JSON files byte-identical. |
| 09:02–09:05 | Corrections written (`ERRATA.md`), evidence taxonomy (`EVIDENCE_LEVELS.md`), provenance and publication package added. |
| 09:05 | New commits added on top of `b326a73` and `4a77df0`. |

## Key methodological decisions (condensed)

1. **Controllable subject over self-description.** A procedural substrate with an explicitly
   defined default method, exact on DEV and categorically wrong on SHIFT, makes "inadequacy" an
   objective property of the item (`LOG.md` 08:00).
2. **Label-free adequacy via leave-out backtesting**, replacing an in-sample residual that did
   not separate DEV from SHIFT.
3. **Per-instance validation, not a bigger space.** EXP-4 is the mechanistic core: 0.16 (global
   choice) vs 0.74 (per-instance) over the same library.
4. **Report the losing half.** EXP-7's evaluator wins on SHIFT and loses 50 points on DEV; both
   are reported.
5. **Keep failed and invalidated results.** INC-003 reversed a conclusion; INC-004 exposed a
   tautological test; both remain in the record.
6. **Stop on discriminating power, not on a milestone** (`REPORT.md` §9).
7. **Correct in public, do not rewrite history.** The final pass corrected two claims and one
   metadata error in new commits, leaving the originals in Git and quoting them in `ERRATA.md`.

## Continuation session — handover audit and EVAL-1

| Time (approx.) | Event |
|---|---|
| 08:51 | Full handover mandate received. Preservation pass ends; research resumes. |
| 08:52–09:05 | Nine handover gaps resolved from event logs and raw JSON (`HANDOVER_AUDIT.md`). |
| 09:05 | Scientific assessment: strongest prior result is per-instance selection; biggest gap is evaluator repair. EVAL-1 chosen. |
| 09:05–09:12 | EVAL-1 pre-registered (`experiments/eval1/PREREGISTRATION.md`), before any code. |
| 09:12–09:25 | `scm.py`, `inference.py`, `run.py`, `test_contract.py` implemented. Contract tests pass after flooring sparse CPTs (INC-009). |
| 09:25–09:30 | Smoke and 10-item determinism checks: byte-identical JSON. |
| 09:30–09:34 | First full 600-item run. Discarded: `random_eval` was implemented as a random DAG (INC-007). |
| 09:34–09:38 | Control fixed; `random_structure` added as exploratory control; corrected full run (8 conditions, 228 s). |
| 09:38–09:45 | Analysis: H1/H4/H5/H6 supported; H2 missed threshold; H3 fragile. Report written. |
| 09:45–09:50 | Governance updates (LOG, INCIDENTS, EVIDENCE_LEVELS, ledger, README, REPORT §11) and commit. |

**Key decision.** EVAL-1 asks whether the system can evaluate its evaluator, because that is the
difference between optimising inside a supplied frame and developing its own capacity to develop.
It is deliberately in a new domain (discrete causal SCMs) to avoid reusing SEQ/RULE primitives.

**Key negative/nuanced finding.** The system switches away from the defective evaluator in 97.5 %
of items and recovers 81 % of the oracle gap, but its confidence signal is only moderately
calibrated (AUC 0.70–0.77) and 36 % of items are exact ties. The claim is therefore "detect and
switch reliably", not "perfect meta-evaluation".

