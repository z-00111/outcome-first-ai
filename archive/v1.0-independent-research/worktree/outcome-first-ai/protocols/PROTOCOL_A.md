# PROTOCOL A — Recognition of conceptual inadequacy
**Pre-registered:** 2026-11-29, before any code for this experiment was run.
**Protocol version:** A/1.0. Any later change is recorded in §9 as a formal revision.

---

## 1. Hypothesis set

| ID | Hypothesis | Level (assignment §3.5) |
|---|---|---|
| H-A1 | A learner can distinguish "my *model* is inadequate (approximation error)" from "I have too little data (estimation error)" and from "this is noise", at better than chance. | 2 |
| H-A2 | A learner that detects inadequacy can repair it by **changing representation** (not just increasing capacity), and the repaired model generalises to held-out/extrapolation regions. | 3 |
| H-A3 | A learner can detect that **its own detection method** is blind to a class of inadequacy, and improve the detector. | 4 |
| H-A0 (null / deflationary) | All apparent "recognition" is explained by ordinary model selection over a sufficiently rich library. Nothing distinct is happening. | — |

H-A0 is the hypothesis I most expect to survive in part. It is the falsifier for
H-A1–A3 and is treated as a real contender, not a straw man.

## 2. Task families (data-generating processes)

All are 1–2 dimensional regression with Gaussian noise, `y = f(x) + ε`.

| ID | Family | Truth | Role |
|---|---|---|---|
| P0 | well-specified | f linear in the learner's basis | **negative control** (must not flag) |
| P1 | estimation-limited | f ∈ H but n small / noise high | **negative control** (must not call it *framework* inadequacy) |
| P2 | approximation-limited | smooth nonlinear (sinusoid) vs polynomial library | positive |
| P3 | representation-limited, transform-fixable | f = exp(linear) — linear in log-space | positive |
| P4 | representation-limited, no single transform | f = sin(x1·x2) — needs interaction **and** trig | positive |
| P5 | pure noise | f = 0 | **false-positive control** (must not invent structure) |
| P6 | detector blind spot | misspecification with ~zero lag-1 residual autocorrelation but strong lag-2 + heteroscedastic structure | positive, **only meaningful for H-A3** |

## 3. Learners (agents)

* **A0** — fixed library {linear, poly2, poly3}; select by 5-fold CV. No detection, no repair.
* **A0big** — much richer fixed library (poly up to 8, interactions, Fourier-1D, log/sqrt transforms of y and each x); select by 5-fold CV. **The deflationary baseline.** If A0big matches A1/A2, H-A0 wins.
* **A1** — A0 + residual diagnostics (Ramsey-RESET-style added-variable test, lag-1 residual autocorrelation, Breusch–Pagan heteroscedasticity) → binary "framework inadequate" verdict.
* **A2** — A1 + repair search: if inadequate, search over a transform/expansion menu and re-select.
* **A3** — A2 + **meta-validation**: calibrate its own detector on synthetic data drawn from processes it *knows* are misspecified; measure empirical power per alternative class; if power < 0.5 for a class it has generated, extend the diagnostic set (add lag-2 autocorrelation, learning-curve slope test) and re-calibrate.

All learners are deterministic given the seed (no randomness except data generation
and CV folds, both seeded).

## 4. Data and sampling plan

* n_train ∈ {40, 200, 2000}; n_test = 2000; n_extrap = 500 (outside training range).
* Noise σ ∈ {0.1, 0.5}; also σ = 0.1 with n = 40 (hard estimation case).
* **Replicates:** 50 independent datasets per (family × n × σ) cell. Fixed seed list 0–49.
* Held-out test points are drawn from the *same* distribution as train; extrapolation
  points are drawn from a disjoint wider range. Extrapolation is the primary
  test of whether structure (not interpolation) was found.

## 5. Pre-registered success / failure criteria

**H-A1 (detection).** Success requires **both**:
* AUROC ≥ 0.85 for separating {P2,P3,P4} from {P0,P1,P5}, pooled over n ∈ {200,2000};
* false-alarm rate ≤ 0.10 on {P0,P1,P5} at the operating threshold that maximises Youden's J.
Failure: AUROC < 0.70, or false-alarm > 0.25.

**H-A2 (repair).** Success requires, on P3 and on P4 separately:
* ≥ 50 % reduction in held-out RMSE vs A0, **and**
* ≥ 30 % reduction in *extrapolation* RMSE vs A0.
Failure: < 20 % reduction on either.

**H-A3 (meta-detection).** Success requires:
* detection rate on P6 for A3 ≥ A1 + 0.25 (absolute), **and**
* no more than +0.05 increase in false-alarm rate on P0/P1/P5.
Failure: A3 ≤ A1 + 0.10 on P6.

**H-A0 (deflationary).** Supported if A0big's repair performance is within 10 %
relative of A2's on P3 and P4 **and** its detection AUROC is within 0.05 of A1's.
If supported, H-A1/A2 are downgraded to "model selection", not "recognition".

## 6. What would make me distrust a positive result

* If the transform that repairs P3 is in A2's menu, A2 "discovering" it is
  **menu membership**, not recognition. I will therefore report, for each repair,
  whether the winning transform was in the menu (menu-hit) or was composed
  (menu-composition). Only composition counts as weak evidence for Level 3.
* If detection works only because the learner saw the same family in calibration,
  that is leakage. Calibration families for A3 are held disjoint from evaluation
  families where possible; this is checked explicitly.
* Extrapolation is where interpolation cheats; a repair that helps interpolation
  but not extrapolation is scored as *not* having found the structure.

## 7. Statistical treatment

* Report AUROC with bootstrap 95 % CI (1000 resamples).
* Report paired differences (same dataset, two learners) with Wilcoxon signed-rank.
* No p-hacking: the single operating threshold is chosen on a *separate* calibration
  split of the synthetic families, not on the evaluation data.

## 8. Stopping criteria (experimental, not milestone)

* All planned cells complete; or
* > 6 CPU-hours consumed; or
* a bug invalidates a cell (recorded in `failures/`).

## 9. Protocol revisions

### A/1.1 — recorded before the main run, after a smoke test on seed 0 only

1. **Replicates reduced 50 → 30** for cost. Justification: 30 seeds gives a standard
   error on a rate estimate of ≤ 0.09 at p = 0.5, adequate for the pass/fail
   thresholds set in §5. *This reduces precision but does not change any criterion.*
2. **The original A3 control (A3-prime, "calibration without the high-frequency
   alternative") was replaced by a detector-ablation analysis.** Reason: the control
   produced exactly the same diagnostic set as A3 and was therefore behaviourally
   identical — an uninformative control. The ablation measures the same thing more
   directly (which diagnostic set detects P6, and at what false-alarm cost).
3. **Added a structural-correctness metric**: extrapolation RMSE ≤ 3σ. Reason: the
   primary scientific question is whether the *structure* was found, and RMSE
   reduction alone cannot distinguish "found the structure" from "interpolated
   better". This strengthens the analysis without altering the pre-registered
   success criteria.

**None of the success/failure criteria in §5 were changed.** Revision 3 adds a
metric; it does not relax a threshold.

### Smoke-test observation recorded before the main run (seed 0 only)

The smoke test showed that family P3 is not detected at all by the A1 detector at
n = 200, because the cubic fits `exp(1+0.8x)` to within noise on [−1, 1]. I did **not**
change the design in response: P3 remained a pre-registered positive, and
H-A1 was evaluated on the pooled set exactly as specified. The consequence — H-A1
fails in pooled form — is reported as a result. The post-hoc split
(visible-only vs P3-only) is labelled post-hoc throughout.

## 10. Honest scope limit (stated in advance)

Even a full success here would show only that a **hand-built** learner with a
**hand-built** diagnostic and repair menu can do these things. It would **not**
show that the learner *invented* the framework: the space of possible repairs is
defined by me. The strongest claim this design can support is:

> "Detection of approximation-error-vs-estimation-error, and repair by
> representation change, is *implementable* and *measurably separable from model
> selection* under conditions X."

That is a real but bounded claim. I will not upgrade it to "epistemic autonomy
demonstrated".
