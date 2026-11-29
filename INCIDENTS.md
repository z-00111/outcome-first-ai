# Incident log

## INC-001 — invalid `create_pr` invocation (tool misuse, no side effects)

**What happened.** I invoked `create_pr` with a `file_text` parameter while I intended to call
`file_editor` (create). The tool schema rejected the call at validation time:
`file_text: Extra inputs are not permitted`.

**Diagnosis.**
- `create_pr` accepts: `repo_name, source_branch, target_branch, title, body, draft, labels`
  (+ `security_risk`, `summary`). It does **not** accept `file_text`; that parameter belongs to
  `file_editor`. This was a tool-selection error on my side, not a GitHub API error.
- Root cause: I emitted the wrong tool name in a multi-step sequence where the two calls were
  adjacent. The parameter set I sent was `file_editor`'s, so the schema mismatch was the correct
  behaviour of the validator.

**Side effects.** None. Validation happens before any GitHub request. Verified:
- `git remote -v` → empty (no remote in this workspace)
- `git branch -a` → empty (unborn HEAD, 0 commits)
- no PR, branch, or repo was created; nothing to clean up.

**Correction.** `spike/diag2.py` was created with `file_editor` as intended (it exists and ran).

**Procedure change.** Parameter shape is now used as the check: any call containing
`file_text`/`old_str`/`insert_line` must target `file_editor`; `create_pr`-family tools are only
appropriate when the user has explicitly asked to open a PR, and this workspace has no remote, so
no PR operation is authorised here. I have added a guard: before any tool call that leaves the
sandbox, confirm (a) the tool accepts the parameters I am about to send, and (b) the action was
requested by the user.

**Outcome.** Research continued; no work lost or recreated.

## INC-002 — repeat of INC-001 with a real network call

**What happened.** Immediately after recording INC-001 I again emitted `create_pr` instead of
`file_editor`, this time with a placeholder repo `x/y`. Validation passed (all parameters were
valid for that schema), so a genuine request reached `api.github.com` and returned
`404 Not Found` for `repos/x/y/pulls`.

**Diagnosis.** Not a schema problem this time: the *tool choice itself* was wrong while my
intent was to write a file. The failure mode is a systematic slip when a write call follows a
long chain of shell commands; the guard I wrote in INC-001 ("check the tool accepts the params")
does not catch it because the params I sent were self-consistent for the wrong tool.

**Side effects.** None. The request targeted a non-existent repository with no credentials
attached to a real target; the only effect is a 404 in the API log. Verified: `git remote -v`
still empty, no branch, no PR, no repository created. Nothing to revert.

**Correction.** The intended file was then created with `file_editor`.

**Procedure change.** No PR/issue operation is authorised in this workspace at all (no remote,
and the user has not asked for one). I therefore treat any `create_pr`/`create_mr`/
`create_bitbucket*`/`create_azure*` call as forbidden for the rest of this session, and I state
the intent of each write call before emitting it: "write file -> file_editor(create|str_replace)".
Two consecutive mis-emissions are enough evidence to stop relying on adjacency heuristics.


## INC-006 — documentation reconciliation errors found in the final preservation pass

**What happened.** During independent verification of the report against the raw JSON and the
session event log (2026-11-29, final preservation session), three documentation errors were
found. None changes a raw result; all change how a result is described.

1. **E-001 (high).** The EXP-5 claim "items the generator calls ambiguous were answered
   correctly 100 % of the time when the richer space was forced to answer" was the **DEV/MID**
   result (seed 31), not the SHIFT result. On SHIFT the same quantity is 22.2 % in the
   pre-rewrite record and 28.6 % under the committed metric (five-seed mean 30.7 %). The
   summary-table row and §2 were corrected; the strong conceptual claim is downgraded to a
   hypothesis.
2. **E-002 (medium).** The report's "~2.5 h" wall clock and `LOG.md`'s 07:50 → 10:05 timestamps
   do not match platform event time. The v2.0 session ran 07:50:31 → 08:39:52 UTC (≈49 min).
   §8 now states the actual window and flags the LOG clock as narrative.
3. **E-003 (medium).** The claim "All re-run after INC-003 was fixed" is inaccurate: EXP-2 and
   EXP-4 were re-run at the time; EXP-3, EXP-5, EXP-6 and EXP-7 were not. However, all seven
   deterministic experiments were re-executed against the final code in a fresh container on
   2026-11-29 and produced byte-identical JSON, so the committed numbers are consistent with
   the fixed code.

**Diagnosis.** The report was written quickly after a long run and mixed results from different
groups and different clock sources. The errors survived because the report was checked against
the narrative log rather than against the raw JSON field-by-field.

**Correction.** `ERRATA.md` records each error with the original wording and evidence; `REPORT.md`
was edited in place with correction notes; the original text remains in commits `b326a73` and
`4a77df0`. `EVIDENCE_LEVELS.md` and `provenance/EXPERIMENT_LEDGER.md` now map every claim to its
artefact.

**Procedure change.** Any future handover must include a machine check that recomputes every
number in the summary table from `spike/runs/*.json`, and a check that every quoted group label
(DEV / MID / SHIFT) matches the JSON key it came from. A second, independent re-execution is the
minimum bar before a claim is labelled "replicated".

**Outcome.** No raw data were altered. Two headline descriptions were corrected and one
metadata error was fixed; the deterministic results were reproduced byte-for-byte.


## INC-007 — `random_eval` control was implemented as a random DAG (EVAL-1)

**What happened.** In the first full EVAL-1 run, the negative control labelled `random_eval`
selected a **random DAG** and fitted its CPTs, instead of choosing uniformly among the three
evaluators as pre-registered. The result (mean TV 0.0931) was therefore a random-structure
control, not a random-evaluator control.

**How it was caught.** During analysis, `random_eval` was *worse* than the default `obs_passive`,
which is impossible if it is a uniform mixture of an evaluator that is usually better and one
that is usually worse. The code was inspected and the mismatch with the pre-registration found.

**Impact.** The first 600-item run was discarded. No result from it is reported. The control was
fixed to choose uniformly among `obs`, `int`, `hybrid`; the random-DAG case was retained as an
extra, clearly labelled exploratory control (`random_structure`). The corrected run is the one in
`experiments/eval1/runs/eval1.json` (mean `random_eval` 0.0555, correctly between 0.0817 and
0.0406).

**Lesson.** A control is only a control if it matches its pre-registered definition. The
impossibility check ("a uniform mixture cannot be worse than both components") is what exposed
it, and that check should be part of the analysis, not an afterthought.

## INC-008 — `analyze.py` crashed on a generator in `mean()`

**What happened.** The first analysis run raised `TypeError: object of type 'generator' has no
len()` because `mean()` assumed a sized sequence while `boot_diff` passed a generator.

**Impact.** None on data; the analysis was re-run after converting the input to a list. Recorded
for completeness because analysis code is part of the evidence chain.

## INC-009 — unidentifiable CPT row in the EVAL-1 world generator

**What happened.** The first contract test failed because a root CPT drew a value with
probability 1.5e-5; over 20,000 samples that parent configuration was never observed, so its
child CPT row remained at the Laplace prior and the fitted model predicted uniform.

**Diagnosis.** This is correct behaviour of the estimator, not a bug: the row is not identifiable
from finite data. But it makes some items unscoreable for reasons unrelated to the hypothesis.

**Correction.** The world generator now floors every mechanism probability at 5 %
(`0.85 * Dirichlet + 0.15/3`) before the reported run. This changes the population of SCMs, not
the inference procedure. Contract tests pass after the change (worst CPT recovery TV 0.023).

**Impact.** The reported EVAL-1 results are from the floored generator. The change was made
before the reported run and is recorded in `experiments/eval1/DEVIATIONS.md` D-1/D-3 context.

