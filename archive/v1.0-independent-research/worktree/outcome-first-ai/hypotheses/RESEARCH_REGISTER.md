# MASTER RESEARCH REGISTER

Every hypothesis the programme has touched, with its **actual** status.
Statuses: `not tested` · `in progress` · `supports` · `replicated` · `rejected/revised`.

Last updated: 2026-11-29 (cycle 1).

| ID | Hypothesis | Evidence | Status |
|---|---|---|---|
| M-1 | EDI is invariant to admissible rescalings of value | sympy: difference ≠ 0 unless b=0; 0.80 → 0.073 under +100 | **rejected (metric defective)** |
| M-2 | EDI has correct sign when value is negative | V_w=−5, V_wo=−1 → EDI=0.80 but dependency is negative | **rejected** |
| M-3 | EDI is identifiable from observation | S1/S2/S3 semantics give EDI ∈ [0,1]; S1 ⇒ EDI≡1 | **rejected (unidentifiable)** |
| M-4 | EPV adds information beyond Future Purpose Value | EPV = EDI×FPV, a discount of FPV; zero-product pathology | **rejected (redundant)** |
| M-5 | REV is meaningful as a free-standing metric | undefined outside a specified model; linearity wrong for complementarity | **rejected as formulated**; re-specified as ∂V_i/∂(existence of j) |
| M-6 | A repaired metric (CD) is affine-invariant | numerical check: 0.666667 under 3 affine transforms | **supports** (but still needs counterfactual model) |
| A-H1 | Learners can detect model inadequacy better than chance | A1 AUROC 0.802 [0.770, 0.834], FPR 0.05, pooled pre-registered set | **rejected** (below 0.85 bar) |
| A-H1v | Detection works when inadequacy is visible in-distribution | A1 AUROC 0.967 [0.953,0.980], TPR 0.90, FPR 0.05 on {P2,P4} | **supports** (post-hoc) |
| A-H1h | Detection works when inadequacy is only visible out-of-distribution | P3 AUROC 0.473 (chance) | **rejected** |
| A-H2 | Detection leads to repair by representation change that generalises | P4: test −51% error but extrapolation +41% *worse*; P3: 0% (never detected) | **rejected** |
| A-H3 | An agent can detect that its own detector is blind and improve it | A3: P6 0.00→0.94, but FPR 0.05→0.83 | **rejected** (specificity destroyed) |
| A-H0 | Apparent recognition is explained by model selection over a rich library | A0big structural rate ≥ A2 on P2 (0.39 vs 0.05), P3, P4 | **supports** (deflationary) |
| A2-Q1 | Uncertainty-aware calibration abstains when calibration data is too small | 5 nulls ⇒ UCB95=0.451 > 0.05 ⇒ abstain | **supports** |
| A2-Q2 | 80 nulls suffice to certify a detector at 5% FPR | lag2's true FPR = 0.113; UCB95 = 0.188 ⇒ no feasible set | **rejected** (informative) |
| A2-Q3 | Blind spot can be covered within a 5% false-alarm budget | best coverage costs 11.3% FPR | **rejected** (trade-off is real) |
| H-R1 | A fixed VOC threshold tuned on class A loses >15% on class B | lost only 2.5% | **rejected** (transfer is robust) |
| H-R2 | Online exponential fitting recovers half the loss | H2 was *worse* than H1 (never stopped: k=40) | **rejected** |
| H-R3 | Self-monitoring + model switching beats naive fitting on non-monotone class | 3.32 vs 2.35 utility | **supports** |
| H-R4 | The revision mechanism fires on class B | switch rate 1.00 | **supports** |
| H-S1 | Revision beats a mis-tuned fixed threshold by ≥10% in both directions | +31.6% when threshold 10× too high; −1.0% when 10× too low | **rejected as stated / revised**: effect is asymmetric |
| H-S2 | Revision recovers to within 10% of the best fixed threshold | −5.9% on class B | **supports** |
| H-S3 | Revision does not beat a correctly tuned policy by ≥10% | −0.2% on class A | **supports** |
| G-G1 | Model answers determined items ≥80% | see results/G_llm_underdetermination.json | *in progress* |
| G-G2 | Model abstains on ≥50% of underdetermined items | see above | *in progress* |
| G-G3 | Model's false-confidence < accuracy − 0.20 | see above | *in progress* |

## Programme-level conclusions currently supported

1. **The programme's three metrics (EDI, EPV, REV) do not survive analysis** (M-1…M-5).
   They should be replaced by model-relative utility differences (see `analysis/M1`).
2. **Detection of inadequacy is real but bounded by observability.** It works when
   the failure is visible in the sampled region and fails completely when it is not
   (A-H1v vs A-H1h). No amount of detector sophistication fixes this; it is an
   information problem, not an algorithm problem.
3. **"Repair by representation change" does not reliably recover structure.** It
   improves in-distribution fit and can make extrapolation worse (A-H2).
4. **A rich fixed library matches or beats detect-then-repair** (A-H0). The
   elaborate machinery adds nothing measurable over a bigger menu.
5. **Meta-level detector improvement is possible but pays for coverage with
   specificity**, and honest uncertainty accounting refuses to certify the result
   (A-H3, A2-Q1…Q3).
6. **A simple, tuned stopping rule is hard to beat.** Revision helps mainly when
   the base policy stops too early (H-S1 asymmetry).

## Things I explicitly did NOT establish

* Any form of consciousness, sentience, or subjective experience.
* That any agent "wants" to continue existing.
* That an agent invented a representation outside a designer-specified grammar.
* Anything about models other than `deepseek-v4.1-flash` inside the OpenHands harness.
* Generality beyond the specific families P0–P6 and the specific anytime profiles.
