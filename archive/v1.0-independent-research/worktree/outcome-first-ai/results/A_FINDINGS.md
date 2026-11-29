# Experiment A — findings

Protocol: `protocols/PROTOCOL_A.md` (v1.1). Tables: `results/A_results_tables.md`.
Raw: `results/A_runs.json` (6 300 runs). Follow-ups: `results/A2_meta_repair.json`,
`results/A3_ucb.json`.

**One-paragraph summary.** A hand-built learner with residual diagnostics can
distinguish a misspecified model from noise and from mere estimation error *when the
misspecification is visible in the sampled region* (AUROC 0.967, TPR 0.90, FPR 0.05).
It fails completely when the misspecification is invisible in-distribution and only
manifests outside the observed range (AUROC 0.473 = chance). Repairing the model by
changing representation improves in-distribution fit but does **not** recover the
true structure, and can make extrapolation worse. A rich fixed library with plain
cross-validation matches or beats the whole detect-and-repair machinery. Attempts at
meta-level detector improvement traded specificity for coverage so badly that the
best honest outcome was abstention.

---

## 1. Detection is real, but only for what the data can show

| Condition | AUROC [95 % CI] | TPR | FPR |
|---|---|---|---|
| Pre-registered pooled (P2,P3,P4 vs negatives) | 0.802 [0.770, 0.834] | 0.62 | 0.05 |
| Visible in-distribution only (P2, P4) — post-hoc | **0.967 [0.953, 0.980]** | 0.90 | 0.05 |
| Hidden until extrapolation (P3) — post-hoc | **0.473 [0.413, 0.530]** | 0.07 | 0.05 |

The pre-registered hypothesis (AUROC ≥ 0.85 on the pooled set) is **rejected**,
because pooling a detectable case with an undetectable one averages a strong signal
with pure noise. Splitting the two post-hoc (clearly labelled as post-hoc) shows the
real structure of the phenomenon: **detection succeeds exactly to the extent that the
failure is observable.**

### Why P3 is undetectable, stated precisely

P3 is `y = exp(1 + 0.8x)` on x ∈ [−1, 1], against a cubic library. Inside that
interval the cubic fits to within the noise (residual RMSE 0.103 at σ = 0.1); the
failure only appears outside (extrapolation RMSE 0.221 vs a cubic that is fine
inside). No residual-based test can see this, because *the residuals inside the
region are correct*. The inadequacy is not a property of the data the agent has; it
is a property of the data the agent does not have.

This is the sharpest empirical statement the cycle produced:

> **An agent cannot detect an inadequacy of its framework that the sampled data does
> not violate.** Detecting P3 requires either observations outside the current
> regime, or a prior (e.g. parsimony) that prefers the simpler generating process.

Detection rate on P3 as a function of n, for the A3 detector, rises 0.37 → 0.60 →
1.00 for n = 40 → 200 → 2000 — but that is an artefact of A3's over-sensitive
detector (see §4), not genuine resolution of the structure.

## 2. Repair changes fit, not structure

| Family | A0 extrap RMSE | A2 extrap RMSE | A2 vs A0 |
|---|---|---|---|
| P2 (sinusoid) | 8.44 | 3.55 | better, but still ≈35× the noise level (σ=0.1) |
| P3 (exp) | 0.17 | 0.18 | unchanged (never detected) |
| P4 (sin(x₁x₂)) | 7.34 | 10.20 | **worse** |

Structural correctness (extrapolation RMSE ≤ 3σ):

| Family | A0 | A0big | A1 | A2 | A3 |
|---|---|---|---|---|---|
| P2 | 0.00 | **0.39** | 0.00 | 0.05 | 0.06 |
| P3 | 0.88 | 0.77 | 0.88 | 0.86 | 0.81 |
| P4 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

Two things stand out.

* **P4 is unsolved by every agent.** `sin(3x₁x₂)` is outside every library and every
  composition my grammar can build. A2 found `tanh(x₀x₁)`, which fits beautifully
  inside the box (test RMSE 0.10) and extrapolates worse than doing nothing. This is
  the boundary case the assignment asks about, and nothing in my design crosses it.
* **A2 is worse than A0big on P2** (0.05 vs 0.39). The compositional search overfits
  in-distribution harder than plain model selection does. The "Level 3" mechanism was
  actively harmful.

### The identifiability problem underneath

At n = 200 on P2, `poly5` and `fourier3` have cross-validation RMSE 0.1027 and
0.1032 — a 0.5 % difference — but extrapolate at 3.72 and 0.25 respectively. Across
30 seeds CV prefers the correct structure 24/30 times. So in-distribution selection
is *usually* right and *occasionally* catastrophically wrong, and there is no signal
in the data to tell the two cases apart. Repair inherits this: it optimises the same
criterion, so it inherits the same blind spot.

## 3. The deflationary result (H-A0)

| Family | A0big structural rate | A2 structural rate | Gap |
|---|---|---|---|
| P2 | 0.389 | 0.050 | **+0.339 for the simple baseline** |
| P3 | 0.767 | 0.861 | −0.094 |
| P4 | 0.000 | 0.000 | 0 |

A rich fixed library plus cross-validation matches or beats detect-then-repair on
every family. **H-A0 is supported**: in this design, "recognition of conceptual
inadequacy followed by representation change" adds nothing measurable over simply
having more candidate representations and picking by validation error.

This is the most important negative result of the cycle, and it is the one the
programme most needs to hear.

## 4. Meta-level detector improvement: a documented failure, then a bounded repair

**A3 (power-maximising calibration).** Its self-generated alternatives included an
exponential, on which the default detector had power 0.20. To fix that it added the
learning-curve diagnostic. Result: blind-spot family P6 detection 0.00 → 0.94, but
false alarms on correctly specified data 0.05 → **0.83**. AUROC fell from 0.802 to
0.766. The agent optimised the objective it was given and destroyed the thing it was
not measuring.

**A4 (power subject to a point-estimate FPR ≤ 0.05).** Chose `reset+lag1+lag2`:
P6 detection 1.00, self-estimated FPR 0.00 (on 5 nulls), realised FPR **0.117**,
AUROC 0.801. No net gain. The self-estimate was unjustifiably confident: with 0/5
failures the exact 95 % upper bound is 0.451.

**A6 (power subject to a 95 % Clopper–Pearson upper bound ≤ 0.05, 80 nulls).**
No candidate set qualified. `reset+lag1` had FPR 0.013 (UCB 0.058); adding `lag2`
raised the true FPR to 0.113 (UCB 0.188). The correct output is **abstention**, and
A6 produces it.

Detector ablation makes the trade-off explicit:

| Diagnostic set | P6 detection | P0 false alarm |
|---|---|---|
| reset+lag1 | 0.00 | 0.05 |
| reset+lag1+**lag2** | **1.00** | 0.05 (synthetic nulls) / **0.113 (real)** |
| reset+lag1+lc | 1.00 | 0.95 |

So covering the blind spot costs about **11 % false alarms**, and 80 calibration
samples are not enough to certify anything at a 5 % budget.

### What this means for Level 4

The bounded Level-4 capability — "improve my detector relative to a bank of
diagnostics and a calibration set" — is **implementable**, but it is not free:
coverage and specificity trade off, and the agent's estimate of its own error rate is
only as good as its calibration sample size. The one thing that demonstrably improved
the agent's *epistemic honesty* was replacing a point estimate with an upper
confidence bound, which made it abstain instead of over-claim. That is a real, if
modest, result.

## 5. What I would test next (Experiment A-4)

Give the agent the ability to **request observations outside the sampled range**, at
a cost, and see whether anything makes it do so. My prediction, from §1: nothing
will, because it has no signal that anything is wrong. The interesting question is
what *minimal* additional assumption (parsimony prior, extrapolation-variance
penalty, or an explicit "my data may not cover the regime" prior) is sufficient to
make it ask. That is a clean, falsifiable next step and it links directly to
Experiment B.
