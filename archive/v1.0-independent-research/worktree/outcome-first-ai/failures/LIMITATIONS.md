# FAILURES, BUGS AND LIMITATIONS — cycle 1

Recorded because a research record that hides its failures is not a research record.

## 1. Failures of the programme's own proposals

### F1. EDI is not a measure of existential dependency
See `analysis/M1_metric_analysis.md`. It is non-invariant under admissible rescaling
(0.80 → 0.073 for the same preferences), has the wrong sign when value is negative,
has a pole at V_with = 0, and is unidentifiable because V_without_continuity is a
counterfactual with no observation that fixes it. **Recommendation: retire EDI.**

### F2. EPV is redundant
EPV = EDI × FPV is a discounted FPV. It inherits EDI's non-identifiability and has a
zero-product pathology. **Recommendation: retire EPV.**

### F3. REV is vacuous as a free-standing number
Only meaningful as a model-relative partial derivative. **Recommendation: re-specify
as a paired-simulation counterfactual sensitivity, not a metric.**

### F4. CMIP is a reformulation
"Invariance under irrelevant change + sensitivity to relevant change" is the standard
psychometric definition of measurement invariance. Not a new instrument.

## 2. Failures in my own experiments

### F5. My agent A3 destroyed its own detector's specificity
A3 calibrated by maximising power alone. It selected the learning-curve diagnostic,
which detects the blind-spot family perfectly and produces **95 % false alarms** on
correctly specified data. Overall AUROC fell from 0.802 (A1) to 0.766 (A3).
This is a genuine failure mode of naive meta-validation, and I report it as a finding.

### F6. My two-criterion repair (A4) still failed the pre-registered bar
A4 chose `reset+lag1+lag2`, achieving P6 detection 1.00 (good) but a **realised FPR of
0.117** against a 0.10 bar, and no AUROC gain (0.801 vs 0.802). The agent's
*self-estimated* FPR was 0.00 because it used only 5 null datasets. With 0/5 failures
the exact 95 % upper bound is 0.451 — the estimate was unjustifiably confident.
**This is a self-knowledge failure with a computable diagnosis.**

### F7. My uncertainty-aware calibration (A6) could not certify any detector
With 80 null datasets, no candidate test set achieved a Clopper–Pearson 95 % upper
bound ≤ 0.05. The best (`reset+lag1`) had realised FPR 0.013 but UCB 0.058; adding
`lag2` raised the true FPR to 0.113 (UCB 0.188). **Prediction Q2 was falsified:** I
expected 80 nulls to be enough; they were not, because the true FPR of the
blind-spot-covering detector is 11 %, not 0 %. The correct output is abstention, and
the agent now produces it.

### F8. My composition search (the "Level 3" mechanism) made things worse
On family P2, A2's compositional repair reduced structural correctness from 0.39
(A0big, plain model selection) to 0.05. Composition overfits in-distribution harder
than menu selection. The elaborate mechanism was actively harmful.

### F9. Predictions R1 and R2 were wrong
I predicted a fixed VOC threshold tuned on one profile family would lose >15 % utility
under distribution shift (R1) and that online exponential fitting would recover half
of it (R2). Both failed: the fixed threshold lost only 2.5 %, and the online fitter
was *worse* (it never stopped). My prior about the fragility of fixed policies was
too pessimistic, and my prior about online fitting was too optimistic.

## 3. Bugs found and fixed during the work

| Bug | Symptom | Fix |
|---|---|---|
| `greedy_construct` used training-set columns for test prediction | shape mismatch risk; would have silently mis-scored composition | rewrote as name→function registry (`ComposedRep`) |
| Placeholder loop `for lib_rep, _ in rich_library()` | would raise on unpack | removed |
| A-2 AUROC included the P6 probe as a negative class | A1 inflated to 0.839, A4 deflated to 0.653 | excluded P6; re-ran; corrected to 0.802 / 0.801 |
| A-2's R2 prediction expression was malformed | non-evaluable | rewrote as a regret-ratio test |
| Heredoc + `sleep` in one shell command killed the process | E0 lost its first run | switched to `nohup ... &` + separate polling |

## 4. Limitations that bound the claims

1. **One model.** `deepseek-v4.1-flash` inside the OpenHands harness. No
   cross-model replication was possible, so nothing here generalises to "LLMs".
2. **Fixed harness system prompt (~16.4 k tokens)** on every call. The subject is
   never a bare model. Within-experiment comparisons are valid; absolute claims
   about "the model's own reasoning" are not.
3. **`max_tokens` is ignored** by the endpoint, so per-call cost could not be capped.
4. **Mode-collapsed sampling** (8/10 identical at T=1) limits resampling as a way to
   explore behaviour.
5. **All primitives and diagnostics in Experiment A were written by me.** Nothing
   invented a representation outside a designer-specified grammar. The strongest
   claim the design supports is about *composition and self-calibration*, not
   invention.
6. **LLM experiment G has n = 10 items**, is not pre-registered with a power
   analysis, and at least one item (the conditional-probability die item) is
   arguably ambiguous. Treat it as a pilot, not a result.
7. **Synthetic families are mine.** P0–P6 were designed to test specific failure
   modes; they are not a representative sample of "real" modelling problems.
8. **No GPU, 4 vCPU.** No neural training, no fine-tuning, no representation
   learning. Every "agent" here is a hand-built algorithm.

## 5. What I would do differently

* Pre-register the *evaluation script* as well as the protocol: the P6-as-negative
  bug would have been caught by a unit test on the metric definitions.
* Use ≥ 100 calibration datasets from the start, and always report a confidence
  bound on the agent's self-estimated error rate.
* Include a "big library, no machinery" baseline in *every* experiment from the
  outset. It won twice (A-H0, H-R1) and it is the most informative control I ran.
