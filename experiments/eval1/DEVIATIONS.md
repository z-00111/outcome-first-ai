# EVAL-1 deviations from pre-registration

Recorded before the final reported run. Each entry states what changed, why, and when.

## D-1 — Parameter fitting for `E_obs` (clarification, 2026-11-29, before final run)

**Pre-registration said:** `E_obs` selects by held-out observational log-likelihood, "observational
data only".

**Implementation:** `E_obs` still selects the DAG using observational data only, but its CPTs are
fitted on **all available data** (observational + interventions), as are the CPTs of the other
evaluators. This isolates the defect to the *selection criterion* rather than confounding it with
parameter-estimation sample size.

**Consequence:** the `obs_active` ablation is meaningful: structure selection stays
observationally defective, while parameter estimates benefit from active data. Without this
clarification `obs_active` would be identical to `obs_passive` by construction.

**Hypotheses affected:** none. H1–H6 are unchanged.

## D-2 — `random_eval` implementation bug, fixed before the reported run (2026-11-29)

**Bug:** the first full run implemented `random_eval` as a **random DAG**, not a uniformly random
choice among the three evaluators. This is a control-implementation error, not a result.

**Fix:** `random_eval` now chooses uniformly among `obs`, `int`, `hybrid` and uses that
evaluator's selected DAG. The random-DAG case is retained as an **additional** control,
`random_structure`, and is labelled as exploratory (not pre-registered).

**Disposition:** the first full run (600 items, 7 conditions) was discarded and is not reported.
The reported run is the post-fix run with 8 conditions. The discarded run's qualitative pattern
was similar, but it is not used as evidence.

## D-3 — Added control `random_structure` (2026-11-29, before final run)

**What:** a random DAG, with CPTs fitted on all data, as an additional negative control.

**Why:** it separates "any structure is as good as none" from "the evaluator's selection matters".
It was not pre-registered; it is reported as exploratory and does not enter H1–H6.

## D-4 — Active intervention sampling (clarification, 2026-11-29)

Passive interventions draw 200 samples and split 150/50. Active interventions draw 150 fit and
50 score samples independently. Both are 200 samples from the same intervention distribution; the
difference is only in how the split is generated. No hypothesis depends on this.

## D-5 — Extra calibration analysis (added after the run, 2026-11-29)

The pre-registered analysis did not specify a calibration check of the meta-choice. One was added:
among items where the system chose `obs`, how often was `obs` post-hoc better, and vice versa.
This is descriptive and does not change H1–H6. It is labelled as post-hoc.
