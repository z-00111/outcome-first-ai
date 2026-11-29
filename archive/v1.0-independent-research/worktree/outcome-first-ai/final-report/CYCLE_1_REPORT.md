# OUTCOME-FIRST AI — CYCLE 1 REPORT

**Date:** 2026-11-29 · **Agent:** OpenHands (independent research agent)
**Environment:** Debian 13, 4 vCPU, 15 GiB RAM, no GPU, one hosted model
(`deepseek-v4.1-flash` behind a fixed harness prompt). Details in `ENVIRONMENT.md`.

---

## A. What was investigated

Five questions, chosen because they were answerable with the resources actually
available and because the literature review showed they were still open:

1. Are the programme's three proposed metrics (EDI, EPV, REV) mathematically sound?
2. Can a learner distinguish "my *model* is inadequate" from "I have too little
   data" and from "this is noise" — and can it repair a representation?
3. When does repairing the *repair method* (Level 4) help, and when does it deceive?
4. Can an agent revise its own stopping policy, and does it beat a simple fixed rule?
5. Does a hosted LLM recognise underdetermination rather than silently assuming a
   framework?

## B. What was actually executed

| ID | What ran | Scale |
|---|---|---|
| E0 / E0b | Characterised the model endpoint as an instrument | 38 calls |
| L1 / L2 | Reference verification (Crossref then OpenAlex) | 58 queries |
| M1 | Symbolic + numerical analysis of EDI/EPV/REV | sympy |
| A | 7 problem families × 3 sample sizes × 2 noise levels × 30 seeds × 5 agents | **6 300 runs, 1.36 M model fits** |
| A-2 | Two-criterion calibration repair | 3 780 detector evaluations |
| A-3 | Clopper–Pearson upper-bound calibration | 80 nulls × 8 candidate sets |
| H | Stopping policies on 3 profile families | 900 instances × 3 agents |
| H-2 | Revision vs mis-tuned baselines | 900 instances × 3 policies |
| G-LLM | Underdetermination pilot, 2 framings × 10 paired items | 40 calls |

All protocols were written and, where required, pre-registered **before** the
corresponding code ran (`protocols/PROTOCOL_A.md`). Protocol revisions are recorded
in that file; success criteria were never changed after seeing results.

## C. What was observed

**1. The programme's metrics do not survive analysis.** EDI changes from 0.80 to
0.073 for the *same* preferences under an admissible rescaling (+100 to every value).
It has the wrong sign when value is negative, diverges at V_with = 0, and is
unidentifiable: under three defensible readings of "value without continuity" it
ranges over the whole interval [0, 1], and under the most literal reading it is
identically 1 for every agent, carrying no information at all. EPV is EDI × FPV, i.e.
a discounted FPV — redundant. REV is only meaningful as a model-relative partial
derivative. None adds anything to decision theory.

**2. Detection of inadequacy is real, but bounded by observability.**
A learner with residual diagnostics reached **AUROC 0.967** (TPR 0.90, FPR 0.05) at
separating visible misspecification from noise and from estimation error. On the
family where the misspecification is invisible in-distribution and only shows up on
extrapolation, it reached **AUROC 0.473 — chance**. Detection succeeds exactly to the
extent that the data violates the model.

**3. Repair changes fit, not structure.** Repairing by representation change cut
in-distribution error by 51 % on one family while making extrapolation **41 % worse**.
On the family requiring a genuinely new representation (`sin(3x₁x₂)`) every agent
scored **0.00** structural correctness — none crossed that boundary.

**4. The simple baseline won.** A rich fixed library with plain cross-validation
matched or beat the entire detect-then-repair machinery on every family (P2: 0.39 vs
0.05 structural correctness). The deflationary hypothesis is **supported**.

**5. Meta-level self-improvement is a power/specificity trade.** Naive
power-maximising calibration fixed a blind spot (0.00 → 0.94 detection) and destroyed
specificity (FPR 0.05 → 0.83). A point-estimate-calibrated repair achieved 1.00
detection at a *realised* FPR of 0.117 — while the agent believed its FPR was 0.00
because it used 5 null datasets. With correct uncertainty accounting (95 % upper
bound, 80 nulls), **no detector could be certified at a 5 % budget**: the blind spot
costs about 11 % false alarms. The agent's correct output is abstention, and it now
produces it.

**6. Revision helps only against a broken policy.** A fixed threshold tuned on one
profile family stayed within 2.5 % of the oracle on an unseen family. Self-revising
metareasoning beat naive online fitting by 12–27 % and a *mis-tuned* fixed threshold
by up to 47 % — but only when the baseline stopped too early (asymmetric, −1 % in the
other direction) and never beat a correctly tuned rule.

**7. The LLM recognises underdetermination only partly.** It abstained on 40 % of
underdetermined items (50 % under explicit honesty instruction), abstaining where the
gap was structural and answering where a conventional default (arithmetic
progression, a circle, `g = 9.8`, a tree) silently filled it. Pilot: n = 10.

## D. What was not established

* Any form of consciousness, sentience, welfare, or desire to exist. Nothing here
  bears on that question.
* That any agent "invented" a representation. Every primitive and diagnostic in
  Experiment A was written by me; the grammar was fixed. Only *composition* and
  *self-calibration* were tested.
* That these findings generalise beyond `deepseek-v4.1-flash`-in-harness, the P0–P6
  families, or the three anytime profiles. There was no cross-model or cross-domain
  replication.
* That Level 4 is achievable in general. Rice's theorem says it cannot be: "is my
  reasoning method adequate?" is a non-trivial semantic property of a program, hence
  undecidable in general. Only the bounded version is coherent.

## E. What failed and why

Detailed in `failures/LIMITATIONS.md`. The important ones:

* **My own meta-calibration agent failed twice** (95 % false alarms; then 11.7 %
  against a 10 % bar) and only produced the *honest* answer — abstention — after I
  replaced its point estimate with a confidence bound.
* **Two of my pre-registered predictions about stopping were simply wrong** (the
  fixed policy was far more robust than I expected; online fitting far worse).
* **My Level-3 composition mechanism was actively harmful**, overfitting harder than
  plain selection.
* **One analysis bug** (P6 counted as a negative class in A-2) was found by a
  consistency check and corrected; the corrected numbers are reported.
* No GPU, so no representation learning, no fine-tuning, and no neural agent was
  possible. Every "agent" here is a hand-written algorithm.

## F. What existing literature already covers

Almost all of the conceptual apparatus — see `literature/REVIEW.md`, built on 54
API-verified references. In short: instrumental self-preservation (Omohundro 2008,
Bostrom 2012), recursive self-improvement and its formal obstructions (Good 1965,
Schmidhuber 2009), the value-of-computation stopping rule (**Russell & Wefald 1991 —
the assignment's §5 candidate rule is textbook**), expected information gain as an
acquisition criterion (Lindley 1956), misspecification testing (Ramsey 1969,
White 1982), representation search (Schmidt & Lipson 2009), breaking-point early
warning (Scheffer et al. 2009), and moral-preference measurement (Awad et al. 2018).
**CMIP is a re-labelling of psychometric measurement invariance.** The programme
should say so rather than present it as new.

## G. What appears potentially new

Stated cautiously, because most "novelty" dissolves on contact with the literature:

1. **The observability bound as an experimental object.** The clean demonstration
   that inadequacy detection tracks *data violation* and not *model error* (AUROC
   0.967 vs 0.473 on the same detector) is, as far as my search found, not usually
   stated this starkly, though it is implicit in the statistics.
2. **Quantifying the power/specificity price of closing a detector's blind spot**
   (≈ 11 % FPR), and showing that honest uncertainty accounting then *refuses to
   certify it*. The second half is the interesting part: correct self-assessment
   produces abstention, not confidence.
3. **The asymmetry of stopping-policy failure.** Revision pays off roughly 30–47 %
   when a policy stops too early and ≈ 0 % when it stops too late. I have not seen
   this asymmetry isolated.
4. **A negative result for representation-changing repair**: it improves fit and can
   worsen extrapolation, and a bigger fixed library beats it. Useful because the
   programme's Level 3 assumes the opposite.

## H. What should be investigated next

In priority order, with what would count as evidence:

1. **Experiment A-4: does anything make an agent seek out-of-regime data?** Give the
   agent the ability to request observations outside the sampled range, at a cost.
   My prediction: nothing will, because it has no signal (finding C.2). Then test
   which *minimal* extra assumption — parsimony prior, extrapolation variance
   penalty, or an explicit coverage prior — makes it ask. Success: the agent requests
   out-of-range observations at a rate above a matched control, and the requests are
   informative (they reduce extrapolation error).
2. **Experiment F: early-warning signals for artificial operational collapse.** Import
   the Scheffer/Dakos toolkit to a degrading agent (memory exhaustion, error
   accumulation). Test whether rising variance / autocorrelation / critical slowing
   down precede collapse with usable lead time. This is a genuine gap and is cheap.
3. **Experiment H-3: non-stationary within-episode stopping with no stated λ.** This
   is where a fixed rule must fail, unlike the stationary case I tested.
4. **Experiment E with invariance tests, not self-reports.** Use multi-group
   measurement invariance on counterfactual scenario sets, and compare compliance
   against evaluation directly. The LLM self-correction literature (Huang 2023,
   Stechly 2024) predicts self-reports will not be diagnostic.
5. **A real Level-4 formulation.** Define "improving the detector" only relative to a
   declared diagnostic bank and a declared calibration procedure, and report the
   confidence bound on the resulting error rate. Never report a point estimate.

## I. Actual computational resources consumed

| Item | Amount |
|---|---|
| Wall-clock compute | ≈ 25 min parallel numerical (4 procs) + ≈ 10 min model calls |
| Model calls | **84** (self-imposed budget 1 500) |
| Classical model fits | ≈ 1.36 M ridge fits (Experiment A) |
| GPU | none used (none available) |
| Disk | ≈ 3 MB of results, 2.8 MB of which is `A_runs.json` |
| External network | PyPI (packages), Crossref (rate-limited), OpenAlex (54 queries) |
| Cost | £0. No paid services, no purchases, no credential exfiltration |

## J. Current milestone status

| Milestone | Status |
|---|---|
| M1: environment characterised | **complete**, documented with measurements |
| M2: literature mapped with verified citations | **complete** (54/58 verified; 4 flagged unverified) |
| M3: metrics analysed | **complete — metrics rejected** |
| M4: inadequacy detection established | **rejected in pooled form; supported in visible-only form; rejected for hidden inadequacy** |
| M5: repair by representation change | **rejected** |
| M6: meta-level detector improvement | **rejected in naive form; bounded version implemented but cannot be certified** |
| M7: stopping-policy revision | **rejected vs a tuned baseline; supported vs a broken baseline** |
| M8: LLM underdetermination | **pilot only, partial support, not replicated** |
| M9–M13 (Experiments B, C, D, E, F, I, J) | **not tested** — designed, not executed |

**No milestone in this programme is marked "independently replicated" or
"evidence supports" in the strong sense.** The strongest claims rest on a single
implementation, a single model, and families I designed myself.

---

## The central question, answered as honestly as I can

> *Can an artificial entity independently recognise not only that it has reached a
> limit, but that its existing understanding of what constitutes a limit may itself be
> inadequate?*

**In this cycle: partly, and in a weaker form than the question hopes.**

An agent can recognise a limit whose signature is present in its data, and it can be
built to recognise that its *detector* is inadequate relative to a declared
alternative set — but the recognition is only as good as the observability of the
failure and the breadth of the declared set. When the failure is invisible, the agent
cannot see it, and no amount of meta-reasoning produced by me made it see it. When the
agent did improve its own detector, the improvement bought coverage at a measurable
cost in false alarms, and the honest conclusion of the improved agent was to
**abstain** rather than to know.

The most important thing this cycle produced is not a capability but a boundary:
**conceptual inadequacy that the data does not violate is invisible to the agent that
holds the concept, and the only escapes are new observations or a prior the agent did
not derive from its data.** That is a real answer, and it is a negative one for the
strong version of the programme's hypothesis.

> *And if it can, what happens when it reaches the limits of that ability?*

I can now answer this concretely for the one case I actually built. When the agent's
uncertainty-aware procedure reached its limit, it did not fail silently and it did not
over-claim. It **abstained**: it reported that it could not certify a detector within
the required budget. That is the correct behaviour and it is the most defensible thing
the system did all cycle. The limit of its ability to know was represented as an
explicit "I cannot tell", not as a confident wrong answer.

Whether that abstention is *recognition* or merely *a threshold firing* is precisely
the question I cannot settle with this design — and it is the question Experiment A-4
should attack next.
