# EVAL-1 — Pre-registration: recursive evaluator repair in a new domain

**Status:** pre-registered before implementation. Do not edit the hypotheses or success criteria
after seeing results; amendments must be appended with a timestamp and a reason.

**Date:** 2026-11-29
**Author:** OpenHands research agent (continuation session)
**Prerequisite reading:** `HANDOVER_AUDIT.md` §4, `REPORT.md` §7, `INCIDENTS.md` INC-003/004.

---

## 1. Question

The prior programme tested whether a system can detect that its **method** is inadequate. It
never tested whether a system can detect that its **evaluator** is inadequate. Every positive
result depended on a designer-supplied evaluator (leave-out backtesting) that happened to be
adequate for the task.

> **Can a system detect that its default evaluator is inadequate for its actual goal, construct
> an alternative evaluator from data it collects, and validate the alternative without access to
> ground truth — in a domain that shares no primitives with SEQ or RULE?**

This is Frontier D (recursive self-evaluation) combined with Frontier C (cross-domain). It is the
crux of "can the system develop its own capacity to develop, or only optimise inside someone
else's evaluation frame?"

## 2. Domain (new, no shared primitives)

Discrete structural causal models (SCMs) over three observed variables `X0, X1, X2`, each taking
values `{0,1,2}`. A random DAG and random conditional probability tables (CPTs) define the model.
The task is to predict the distribution of a target variable `T` under a held-out intervention
`do(V=v)`.

Why this domain is independent of SEQ/RULE: no sequences, no arithmetic progression, no attribute
classification, no shared generator, no shared hypothesis vocabulary. The primitives are DAGs and
CPTs, not polynomials or feature rules.

**Ground truth** is exact and computed by enumeration over 27 assignments under the truncated
factorisation. It is used only for scoring, never for fitting or selection.

## 3. Data given to the system (per item)

| Source | Samples | Split |
|---|---:|---|
| Observational | 400 | 300 fit / 100 held-out score |
| Interventions (budget B=3) | 3 × 200 | 150 fit / 50 held-out score per intervention |
| Held-out target intervention | 1 | never shown to the system |

The target intervention `(V,v,T)` is reserved **before** any intervention is chosen, and removed
from the menu. The system chooses its 3 interventions from the remaining 8 `(variable, value)`
pairs. This prevents leakage.

## 4. Candidate models and evaluators

**Model space:** all 25 DAGs over 3 nodes. CPTs are fitted by maximum likelihood with Laplace
smoothing (`α=1`). Interventional samples update every node except the intervened node (the
intervention overrides that mechanism). Predictions use the truncated factorisation.

**Three evaluators:**

| ID | Selection score | What it uses |
|---|---|---|
| `E_obs` | held-out observational log-likelihood | observational data only |
| `E_int` | held-out interventional log-likelihood | observational + intervention data |
| `E_hybrid` | mean of rank-normalised `E_obs` and `E_int` scores | both |

`E_obs` is the **default**. It is defective for the goal because observational data cannot
distinguish DAGs in the same Markov equivalence class, and those DAGs imply different
interventional distributions.

**Meta-evaluator (`E_meta`):** for each candidate evaluator, perform leave-one-intervention-out
(LOIO) validation over the 3 collected interventions: fit on all data except intervention `j`,
predict the held-out samples of `j`, average log-likelihood. Choose the evaluator with the best
LOIO score. Record `LOIO(int) − LOIO(obs)` as a confidence signal. This is the system's
label-free judgement about which of its own evaluation procedures to trust.

## 5. Conditions (7, paired on items)

| Condition | Evaluator | Intervention policy |
|---|---|---|
| `obs_passive` | `E_obs` (default) | random 3 from the 8 |
| `obs_active` | `E_obs` | active selection (top-5 disagreement) |
| `int_passive` | `E_int` | random |
| `meta_passive` | `E_meta` (chooses among 3) | random |
| `meta_active` | `E_meta` | active |
| `random_eval` | uniform random among 3 | random |
| `oracle_structure` | true DAG, CPTs fitted | random |

`oracle_structure` is an upper bound on what structure identification can deliver, not a
realistic condition. `random_eval` is the negative control. `obs_active` separates the effect of
active data collection from the effect of evaluator repair.

**Active selection:** at each step, for every unused `(V,v)`, compute the mean pairwise
Jensen–Shannon divergence among the predictive distributions of the top-5 DAGs under `E_int`
(averaged over possible targets `T≠V`); choose the maximum. Ties broken by seeded RNG.

## 6. Hypotheses and success criteria

| # | Hypothesis | Success criterion |
|---|---|---|
| **H1** | The system can repair its evaluator. | `meta_passive` mean TV < `obs_passive` mean TV; paired bootstrap 95 % CI of the difference excludes 0; effect ≥ 0.02 TV. |
| **H2** | Active information acquisition adds value after repair. | `meta_active` < `meta_passive`; CI excludes 0; effect ≥ 0.01 TV. |
| **H3** | The system's self-diagnosis is calibrated. | LOIO difference (`int − obs`) predicts post-hoc `TV_obs > TV_int` with AUC ≥ 0.75. |
| **H4** | The repair generalises across mechanism families. | H1 holds (same sign, CI excludes 0) in each of: DAGs with vs without a collider; low vs high CPT-entropy tertiles; target descendant vs non-descendant of the intervention. |
| **H5** | Repair recovers most of the achievable gain. | `meta_passive` recovers ≥ 80 % of the gap between `obs_passive` and the better of `int_passive`/`oracle_structure`. |
| **H6** | The result is not an artefact of random choice. | `random_eval` lies between `obs_passive` and `meta_passive`, and is significantly worse than `meta_passive`. |

**Falsification.** If `meta_passive` is not better than `obs_passive` (CI includes 0), the system
cannot detect evaluator inadequacy in this domain. The central thesis is then not supported by
this mechanism, and that negative result will be reported as the finding.

## 7. Sample size and analysis

- Seeds: 10 (`1001 … 1010`).
- Items per seed: 60. Total: **600 items**, paired across conditions.
- Primary metric: total variation (TV) distance between predicted and true `P(T | do(V=v))`,
  in `[0,1]`, lower is better.
- Secondary: log-loss of the true distribution (clipped at 1e-6), argmax accuracy.
- CIs: paired bootstrap over items, 2000 resamples, 95 % percentile interval.
- Multiplicity: H1 and H2 are the primary tests; H3–H6 are secondary and reported with that
  caveat. No alpha adjustment is claimed; the report will show all estimates and CIs.
- Per-item records are written to JSON so every summary can be recomputed.

## 8. Controls and independence

- **Independent evaluator:** ground truth is generated by the simulator and used only for scoring.
- **No hidden-answer access:** the system never sees the target intervention or the true DAG.
- **Matched controls:** all conditions share the same SCM, observational data, target, and
  (for passive conditions) the same intervention set.
- **Negative control:** `random_eval`.
- **Upper bound:** `oracle_structure`.
- **Ablation:** `obs_active`.

## 9. Resource estimate

Pure Python standard library. Per item: 25 DAG fits per evaluator per LOIO fold, plus sampling.
Estimated < 10 minutes on 4 vCPU for 600 items × 7 conditions. No GPU, no paid APIs, no external
services.

## 10. What this experiment does **not** establish

- It does not show that a language model can perform this diagnosis. The subject is a procedural
  mechanism, as in the prior programme. The result is about what the mechanism can do.
- It does not show invention of a new conceptual framework. The three evaluators are
  human-specified; the system selects among them and can build a hybrid.
- It does not establish real-world generality. The domain is synthetic, with exact ground truth.

If H1–H3 hold, the defensible claim is: **a system can use its own interventional data to detect
that its default observational evaluator is inadequate, and switch to a better evaluator without
labels, in a domain where the two evaluators disagree.** That is a mechanism-level result, not a
claim of general epistemic autonomy.

## 11. Deviations

Any deviation from this plan (sample size, seeds, metrics, conditions) will be recorded in
`DEVIATIONS.md` with the reason and the date, and the affected results will be labelled.
