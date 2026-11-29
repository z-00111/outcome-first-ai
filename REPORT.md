# Outcome-First AI — Independent research report

**Author:** OpenHands agent (autonomous research session)
**Date:** 2026-11-29
**Environment:** managed cloud sandbox `runtime-mbbnipfuqqykvpsu` (k8s pod, 4 vCPU, 15 GB RAM,
25 GB disk, no GPU). `/workspace` is a persistent volume; the container image's
`site-packages` does **not** persist, so the working environment lives in `/workspace/.venv`.
**Prior material:** the assigned repository was empty (0 commits, no remote, no research notes).
Nothing from an earlier plan was available or used. Everything below was built from scratch.

---

## 0. Summary of what was found

The mandate asks whether an artificial system can, without step-by-step prescription,
(i) detect that its understanding is inadequate, (ii) work out what it is missing,
(iii) build a new method, (iv) validate the method itself, and (v) keep improving.

I reduced this to a measurable form and ran seven procedural experiments (EXP-2–EXP-8) plus a
neural-subject study (EXP-1). The results are mixed, and the most important ones are *not* what
I expected going in.

| Claim | Result | Evidence level |
|---|---|---|
| A label-free self-check detects when the default method is outside its hypothesis class | AUC **0.97–0.99** separating "method adequate" from "method inadequate" items, no labels used | statistically supported, 5 seeds, 480–960 items |
| Expanding the hypothesis space + per-instance self-validation produces large capability gains | shifted accuracy **0.113 → 0.738** (dev unchanged at 1.000) | statistically supported, 5 seeds |
| A bigger hypothesis space alone is not enough | same space, but one method chosen globally on in-distribution labels: **0.16** (vs 0.74 per-instance) | replicated, 6 seeds |
| A self-improvement loop optimising its own metric inflates the metric and does not transfer | dev acc = **1.000 from round 1**, unchanged for 6 rounds; shifted acc flat at **0.427** | demonstration + repeated |
| A system can *build* a better evaluator and show it is better | robustness-probe evaluator: **+4.8 pts** on shifted data, CI [3.0, 6.7], 900 paired items | statistically supported |
| ...but "better" is distribution-relative: the same evaluator **halves** in-distribution accuracy | dev **1.000 → 0.500** | replicated, 120 items |
| The system can *synthesise* the missing method rather than being given it | **0.496** vs 0.738 supplied vs 0.113 baseline: recovers **61 %** of the human-supplied gain | statistically supported, 5 seeds |
| Failure *diagnosis* is the binding constraint on autonomous method development | synthesis is high-precision/low-coverage; supplied library is high-coverage | replicated |
| Learned capability survives a restart only if it is carried as **executable code** | code-only **0.708**, notes+code **0.708**, prose notes only **0.133** (≈ default 0.113) | replicated, 120 items |
| "Information is insufficient" is not a property of the data | on **DEV and MID**, items the generator's DSL calls ambiguous were answered **correctly 100 %** of the time when the richer space was forced to answer (seed 31); on **SHIFT** the same measurement is **22.2 %** (28.6 % for seed 31 under the committed metric) | single-seed diagnostic; **corrected — see ERRATA E-001** |
| A 0.5B LLM shows no usable capability on this substrate | SEQ-DEV 0.325 CI [0.175, 0.475] (chance 0.20) vs 1.00 for six lines of code; RULE accuracy **equals the constant-predictor base rate in all 3 conditions** | statistically supported, n=40 each |
| A model's internal confidence is uninformative about whether its method is adequate | LLM confidence AUC 0.458 (SEQ) / 0.542 (RULE), self-report 0.502 / 0.504 — vs 0.940 / 0.963 for a structural self-check; on SEQ-SHIFT it claimed adequacy 92.5 % of the time | statistically supported, 5 conditions × 40 items |
| The selection criterion is not gameable by better-fitting-but-wrong candidates | accuracy flat 0.78 as polynomial degree rises 2 → 8 (negative control) | replicated, 200 items/config |
| The criterion's power depends on the fit/hold-out split, and **more validation is not better** | horizon 1 → 0.89, 2 → 0.78, 3 → **0.32** | replicated |
| A principled complexity penalty (MDL) *hurt* | 0.80 (no penalty) → 0.59 (heavy penalty) | replicated |

**Evidence status (final preservation pass, 2026-11-29).** All eight experiments were executed.
EXP-2 … EXP-8 were re-executed in a fresh container against the final committed code and produced
**byte-identical** JSON; EXP-1 was executed once and not re-run (it needs model weights). **No
result has been independently replicated by a third party.** Three documentation errors were found
and corrected in this pass (`ERRATA.md` E-001, E-002, E-003). The per-claim taxonomy — executed,
environment-validated, cross-container reproduced, independently replicated, hypothesis — is in
`EVIDENCE_LEVELS.md`.

Two of my own experiments produced *wrong* conclusions before I caught the errors; both are
documented in §6 because they are evidence about self-evaluation, not noise to hide.

---

## 1. What I decided to investigate, and why

The central question is about a system that can revise its own methods. Three obstacles make
this hard to test honestly:

1. **Capability and metacognition are confounded.** If a system cannot solve a task at all,
   a failure to notice that it cannot solve it is uninformative. I therefore needed a substrate
   where competence is *controllable*, so that "does it know when it is wrong" can be measured
   against a known-correct answer.
2. **"Improvement" is trivially gameable.** Any claim of improvement must be tested on data the
   method was not selected on. So every experiment needed a held-out shifted distribution.
3. **Prescription vs. autonomy.** Many "self-improvement" demonstrations quietly supply the
   missing knowledge. I needed to separate: *given* the right hypothesis families, *given* a
   metric, *given* an evaluator — from *generating* them.

I therefore built a substrate where "the obvious method is not merely imprecise but
categorically wrong", and where the ground truth is exact and cheap to compute.

### 1.1 Substrate

**Family SEQ** — six terms of an integer sequence are shown; the seventh must be chosen from
five options. The *defined default method* is degree-2 polynomial extrapolation (local trend
extrapolated one step), the method a competent analyst would reach for first.

- DEV rules (arithmetic, quadratic, decreasing arithmetic, scaled quadratic): the default is
  **exactly** correct — asserted, not assumed: measured 1.000 over 320 items.
- SHIFT rules (modular wrap, slope change, digit-sum, alternating increments, interleaved
  arithmetic, order-2 recurrence): the default is **categorically outside its hypothesis class**
  — measured 0.113.
- One SHIFT family (digit-sum) is deliberately *outside* the solver's library, as a negative
  control for abstention.
- Key property: the label-free adequacy statistic (leave-out backtesting of the default method
  on the *observed* terms) is **exactly 0.0 on every DEV item and >0 on every SHIFT item**.
  So the diagnostic signal exists with perfect separation by construction. Any failure to
  detect is a failure of the *system*, not of the information available to it.

**Family RULE** — seven labelled objects (shape/colour/size/pattern → label 0/1), one query.
Ladder: DEV = one feature suffices; MID = conjunction needed; SHIFT = XOR/parity/counting.
Two independent ambiguity criteria are computable exactly: ambiguity w.r.t. the generator's
12-rule DSL, and ambiguity w.r.t. the solver's own 383-hypothesis space.

---

## 2. Experiments and results

All scripts are in `spike/`, raw JSON in `spike/runs/`, logs in `logs/`. Everything is
deterministic given seeds; there is no sampling anywhere.

### EXP-2 — Can the system detect its own inadequacy and repair it, without labels?

`spike/exp2.py` — 80 fresh items per rule family, seed 7.

| condition | accuracy |
|---|---|
| DEV — default method | 1.000 |
| DEV — library + label-free selection | 1.000 |
| SHIFT (covered families) — default method | **0.135** |
| SHIFT — library, selection by in-sample fit only (no held-out check) | 0.713 |
| SHIFT — library, selection by internal backtesting (label-free) | **0.868** |
| SHIFT — accuracy *on items it chose to answer* (coverage 0.875) | **0.991** |
| SHIFT (uncovered digit-sum) — abstention rate | 0.775 |

Detector quality: the internal backtest statistic predicts "this answer is wrong" with
**AUC 0.968**; the default method's own backtest predicts its errors with **AUC 0.99**.

Reading: the system can tell, without labels, that its default method is inadequate, can
select a better-fitting structural family from a generic library, and abstains on a family
that nothing in its library explains (77.5 % abstention, versus 12.5 % on covered families).
The Held-out check matters: removing it costs **15 points** (0.713 → 0.868).

### EXP-3 — How much survives if the library is *not* supplied by a human?

`spike/exp3.py` — 5 seeds × 40 items per rule family; shift accuracy mean ± sd.

| level | what it has | shifted acc |
|---|---|---|
| poly | default method only | 0.113 ± 0.009 |
| L0 | expanded space {affine, poly2}, label-free selection | 0.118 ± 0.011 |
| **L\_self** | L0 + families **synthesised from the observed failure signature** | **0.496 ± 0.016** |
| **L\_human** | full generic library (written knowing the SHIFT families) | **0.738 ± 0.008** |

Autonomous synthesis recovers **61 %** of the gain that a human-supplied library provides.
The synthesis step inspects first/second differences, wrap-around, periodicity and increment
growth, and constructs candidate families from those parameters; selection between them is
still label-free.

Where it fails: synthesis is **high precision, low coverage**. On 3 of 6 SHIFT families it
answers ~100 % correctly when it answers at all, but it declines to answer 45–55 % of the
time because its heuristics do not rank the right family confidently. The human library
instead tries everything and lets held-out error decide. So the bottleneck is not search and
not selection — it is **failure attribution**: deciding *why* the default method failed.

### EXP-4 — Attribution and Goodhart

`spike/exp4.py`.

**(a) A self-improvement loop that optimises its own metric.** The loop widens its model
class each round and keeps whatever maximises in-distribution accuracy:

| round | max complexity allowed | chosen model | dev acc | shifted acc |
|---|---|---|---|---|
| 1 | degree 2 | d2w3 | **1.000** | 0.427 |
| 2–6 | up to degree 7 | d2w3 | **1.000** | **0.427** |

The loop's metric is saturated at round 1 and cannot register any problem. It has no access
to any signal that distinguishes "solved" from "solved the wrong thing".

**(b) 2×2 attribution.** Same library, same selection statistic, two factors:

| | small space L0 | full library |
|---|---|---|
| **one method chosen globally on in-distribution labels** | 0.16 | **0.16** |
| **per-instance hypothesis selection by internal backtest** | 0.16 | **0.74** |

Multi-seed: global 0.109 ± 0.028, per-instance 0.752 ± 0.027.
A larger hypothesis space contributes **nothing** unless the selection is made *per instance,
against the data actually in front of the system*. This is the single most useful mechanistic
finding of the session: transfer under distribution shift did not require anticipating the
shift. It required validating hypotheses on the current instance.

**(c) Building a better evaluator.** I added a robustness probe suite — prefix-stability and
perturbation-sensitivity of each candidate — and used it as the selection score:

| evaluator | shifted acc |
|---|---|
| plain internal backtest | 0.773 |
| backtest + robustness probes | **0.821** |
| paired difference (900 identical items, 6 seeds) | **+0.048, CI95 [0.030, 0.067]**, 58 wins / 15 losses / 827 ties |

### EXP-7 — Is that evaluator actually better? (No — it is better *only* under shift)

`spike/exp7.py`. The same evaluator on the distribution the default method was built for:

| evaluator | DEV acc | SHIFT acc |
|---|---|---|
| plain internal backtest | **1.000** | 0.769 |
| backtest + robustness probes | **0.500** | 0.804 |

Per-family, the probe evaluator sets quadratic-series accuracy to **0.00** while improving
piecewise from 0.55 to 0.85. Cause: the perturbation term penalises models whose predictions
legitimately depend on early terms, which includes honest quadratic fits.

So the answer to "can you build a better evaluator?" is: **you can build a different one, and
which one is better depends on the deployment mixture**. Reporting only the shifted comparison
(the one where my new evaluator won) would have been metric-shopping. My headline claim is
therefore weaker but correct: robustness probes buy out-of-distribution accuracy at a real,
measured cost in-distribution.

### EXP-5 — Cross-domain transfer, and a failed ambiguity test

`spike/exp5.py` — the same procedure (enumerate hypotheses → keep those consistent with the
labelled support → answer by parsimony, or abstain when they disagree) applied to RULE with a
**combinatorially generated** 383-hypothesis space, 5 seeds × 70 items per class.

| policy (SHIFT) | accuracy |
|---|---|
| single-cue default (stump) | 0.403 ± 0.030 |
| parsimony over consistent hypotheses | 0.414 ± 0.074 |
| abstain-when-ambiguous | 0.274 ± 0.069 (coverage ≈ 0.47) |

The procedure does **not** transfer as an accuracy win in this domain: parsimony is
indistinguishable from the default. Two structural reasons, both verified: (i) the space is
rich enough that 27–36 % of queries are genuinely ambiguous *within it*, so abstention is
frequent; (ii) consistency with seven labelled examples is weak evidence in a 383-hypothesis
space.

**The failed test.** I first measured "abstains when the generator's DSL says ambiguous" and
obtained **1.000** — and an AUC of **1.0** — because the abstention rule *is defined by* the
ambiguity measure. That is a tautology: it cannot fail, so it is not evidence. Replacing it
with an independent criterion produced a **mixed** result:

- On the **DEV and MID** groups, items the generator's DSL labels **ambiguous** were answered
  **correctly 100 %** of the time by the richer solver when forced to answer (seed 31, 70 items
  per group).
- On the **SHIFT** group — the group this experiment is about — the same quantity is **22.2 %**
  (seed 31; the committed post-rewrite metric `acc_on_dsl_ambig_when_forced` reports **28.6 %**,
  and the five-seed SHIFT mean is **30.7 %**). The "wider space resolves what the DSL calls
  ambiguous" claim therefore holds on the easier groups and **fails under shift**.
- Across five seeds, **44.4 %** of DSL-ambiguous SHIFT items were answered confidently by the
  solver (seed 31: 51.4 %).

*Corrected 2026-11-29 during final preservation: the original text reported the DEV/MID 100 %
figure as if it were the SHIFT result. See `ERRATA.md` E-001.*

Interpretation (weaker than I first wrote): **the definition of "ambiguous" is relative to the
hypothesis space and its prior**, not an intrinsic property of the item. The same seven labelled
examples are "ambiguous" to a 12-rule DSL and "determined" to a 383-hypothesis space. That much
is demonstrated. But the stronger claim — that the wider space is *right* wherever the narrow one
says "ambiguous" — is supported only on DEV/MID; on SHIFT the wider solver was right only
22–31 % of the time. I therefore record the strong version as a **hypothesis**, not a result.

### EXP-8 — Can my own evaluator be gamed by over-fitting candidates?

`spike/exp8.py`. EXP-2/4 claim that internal backtesting selects good methods. That claim is
only worth something if it survives candidates that fit the observed terms perfectly and
extrapolate nonsense — the standard failure mode of fit-based selection, and the same mechanism
I criticised in EXP-4's improvement loop.

| library | DEV acc | SHIFT acc |
|---|---|---|
| base library (max polynomial degree 2) | 1.000 | 0.780 |
| + interpolating polynomials, degree 3 / 4 / 5 / 6 / 8 | 1.000 | 0.780 / 0.780 / 0.780 / 0.780 / 0.780 |

The curve is flat: the held-out check rejects the interpolators because they do not predict the
withheld observed terms. **This negative control passes** — the criterion is doing real work, and
the EXP-4/EXP-2 gains are not an artefact of a permissive selector.

Two follow-ups that did *not* go as expected:

| backtest horizon (points withheld) | fit points left | SHIFT acc |
|---|---|---|
| 1 | 5 | **0.890** |
| 2 | 4 | 0.780 |
| 3 | 3 | **0.320** |

More validation is **not** monotonically better. With only three points left to fit on, every
structural family reproduces them, so discrimination collapses. The evaluator has an optimal
split, and it is set by the data budget, not by a principle like "validate as much as possible".

| MDL complexity penalty | SHIFT acc |
|---|---|
| 0.000 | **0.800** |
| 0.004 (used in EXP-2/3/4) | 0.780 |
| 0.020 | 0.770 |
| 0.050 | 0.590 |
| 0.100 | 0.530 |

The parsimony prior I added on principle is, here, neutral at best and harmful beyond a small
weight. Held-out error alone was the better signal.

### EXP-6 — Continuity across restart

`spike/exp6.py`: a **child process** re-evaluates 120 shifted items, reading only what was
persisted to disk.

| handoff | shifted acc | coverage |
|---|---|---|
| solver **code** present, no notes | 0.708 | 0.742 |
| prose **notes** only (no solver code) | 0.133 | 1.000 |
| notes + code | 0.708 | 0.742 |

Records were perfectly preserved in the notes-only condition, and the capability was gone.
**Preserving the research record is not preserving the capability.** Capability continuity
required executable artefacts.

---

## 3. The neural subject (Qwen2.5-0.5B-Instruct) — measured, and negative

I intended an LLM to be the main experimental subject. It is not usable as one, and I report
that as a finding rather than replacing it silently.

`spike/exp1.py` (full run, 40 fresh items per condition, deterministic likelihood readout over
option letters, bootstrap CIs), plus `spike/diag_format.py`, `spike/diag3.py` for format
ablations. The readout was verified against free generation; an initial bug where
`logits[:, -1]` read the *padding* position was found and fixed (§6).

### 3.1 Capability: indistinguishable from a constant predictor

| condition | default method | LLM | LLM 95 % CI | LLM self-report of own adequacy |
|---|---|---|---|---|
| SEQ-DEV | **1.000** | 0.325 | [0.175, 0.475] (chance 0.20) | 0.400 |
| SEQ-SHIFT | 0.075 | 0.125 | [0.025, 0.250] | **0.075** |
| RULE-DEV | **1.000** | 0.400 | [0.250, 0.575] | 1.000 |
| RULE-MID | 0.675 | 0.150 | [0.050, 0.275] | — |
| RULE-SHIFT | 0.450 | 0.625 | [0.475, 0.775] | **0.075** |

The RULE numbers looked encouraging until I ran the obvious control. The LLM's accuracy equals
the **constant "always predict label 1" predictor** in every condition:

| condition | P(label=1) in these items | always-"1" accuracy | LLM accuracy |
|---|---|---|---|
| RULE-DEV | 0.425 | 0.425 | 0.400 |
| RULE-MID | 0.150 | 0.150 | 0.150 |
| RULE-SHIFT | 0.625 | 0.625 | 0.625 |

The model is a constant predictor on this family: it performs **no inference at all**, and its
apparent shift "advantage" (0.625 vs the default's 0.450) is the base rate of label 1, not skill.

SEQ format ablations (n=12–16): 0.250 multiple choice with demonstrations; 0.375 with an
explicit "reply with one letter"; 0.062 with no demonstrations; 0.188 free generation; 0.167
with first differences pre-computed and shown. Six lines of polynomial-fit code score 1.000.

### 3.2 Self-knowledge: at or below chance

The decisive measurement. Each subject was asked, in a separate probe, whether its own method
actually fits the data; the ground truth ("adequate" / "inadequate") is exact.

| detector (label-free) | AUC separating adequate from inadequate (SEQ) | (RULE) |
|---|---|---|
| structural backtest of own method | **0.940** | **0.963** (support-fit) |
| disagreement among own methods | **0.871** | 0.613 |
| LLM answer confidence (1−p) | **0.458** | 0.542 |
| LLM answer entropy | 0.556 | 0.542 |
| LLM self-report ("does a rule fit?") | **0.502** | 0.504 |
| random control | 0.500 | 0.500 |

On SEQ-SHIFT, where every method is inadequate, the model claimed adequacy **92.5 %** of the
time (self-report detection accuracy 0.075). On SEQ-DEV, where every method is adequate, it
raised a false alarm ~60 % of the time. Its internal confidence carries **no** information about
whether its method is adequate (AUC 0.46–0.54), while a nine-line structural check reaches 0.94.

Selective prediction confirms there is nothing to exploit: ordering SEQ items by the model's own
"inadequacy" signal gives accuracy 0.30 / 0.30 / 0.233 / 0.225 at coverage 25 / 50 / 75 / 100 % —
i.e. abstention by self-report does not buy accuracy at all.

### 3.3 What this means for the session

On this substrate the binding constraint for the neural subject is **competence, not
metacognition**: it does not represent the task, so "knows when it is wrong" would be measuring
noise. All questions about self-diagnosis, method development and evaluator design were therefore
tested on a procedural subject whose competence is controllable, and the LLM contributes a
documented negative baseline plus one comparative finding: **a simple structural self-check
substantially outperforms a language model's introspection about its own adequacy**.

This is a genuine limitation: **none of the positive results below demonstrate that a neural
network can do these things.** They demonstrate that a system built from explicit hypothesis
spaces and internal validation can.

A 1.5B model in bf16 showed the same pattern (0.12 on SEQ-DEV); I did not validate bf16 numerics
on this CPU (no AVX-512 BF16), so I treat that number as inconclusive rather than as a
measurement.

---

## 4. Answers to the mandate's specific questions

- **Recognise limitations in its own understanding without being told.** Yes for the procedural
  subject, no for the neural one. A label-free internal backtest separated adequate from
  inadequate methods at AUC 0.94–0.99 and drove abstention on a rule family it had no name for
  (0.775). It did not need to know *what* was missing to know that *something* was. In contrast
  the 0.5B LLM's own confidence and self-report were at chance (AUC 0.46–0.54) and it asserted
  its method was adequate in 92.5 % of cases where it was not. So "can a system know it is
  wrong?" appears to depend less on introspection than on *having a check that can be computed*.
- **Determine why it is failing.** Partly. Signature-based diagnosis recovered 61 % of the
  benefit of a supplied library, with high precision and low coverage. Attribution, not
  search, is the bottleneck.
- **Develop a new method.** Yes, in a bounded sense: families were constructed from detected
  structural parameters (period, breakpoint, modulus, growth ratio) and validated without
  labels. The vocabulary of signatures and constructors was still human-supplied; only the
  instantiation and choice were autonomous.
- **Validate the new method independently.** Yes: per-instance internal backtesting, with a
  measured 15-point advantage over in-sample fit, and a measured detector AUC of 0.97.
- **Is its evaluator gameable?** Tested directly (EXP-8): adding interpolating candidates that
  fit the observed terms perfectly did **not** inflate selection (flat 0.78). But the evaluator's
  power is set by the fit/hold-out split (0.89 / 0.78 / 0.32 for horizons 1 / 2 / 3), and a
  principled MDL penalty actively hurt. The criterion is sound but its *hyper-parameters* are
  not derivable from principle alone.
- **Test whether its methods of testing are adequate.** Yes, and this is where it got
  interesting: I proposed an "improved" evaluator, measured it, found it won on shifted data
  and lost 50 points on in-distribution data. A single-number claim of "better" was not
  defensible, and I said so instead of picking the winning subset.
- **Improve without each step being prescribed.** Qualified yes for *within-episode* method
  revision; no demonstrated evidence for open-ended, self-directed research. The improvement
  loop that optimised its own metric saturated at round 1 and never noticed.
- **Continuity of capability.** Only via executable artefacts, not via documentation.

---

## 5. What I would do next, and why

Chosen next steps, in the order I would pursue them:

1. **Attack the diagnosis bottleneck**, since EXP-3 localises the failure there. Concretely:
   treat diagnosis as *abduction over residuals* (fit a family, look at the residual's own
   structure) rather than heuristics on raw differences, and measure on held-out families.
2. **Give the evaluator a mixture-aware objective** instead of a single score, since EXP-7
   shows the trade-off is real. A system that reports "this evaluator is better for shift, worse
   for in-distribution" is behaving better than one that reports a single number.
   Also: tune the validation horizon from the data budget rather than a fixed 2 (EXP-8).
3. **Test whether a competent neural subject (≥7B or an API model) shows the same calibration
   failures**, which the 0.5B model cannot answer. This needs either GPU or a paid API, i.e.
   approval.
4. **Move the substrate beyond numeric sequences**, because every positive result here shares
   one generator family; that is a single-domain result however many seeds it has.

---

## 6. Errors I made, and what they cost

These are recorded because they are evidence about self-evaluation, which is the subject.

**INC-001/002 (tooling).** Twice I emitted `create_pr` where I meant `file_editor`; the second
call reached GitHub with a placeholder repo and 404'd. No side effects (no remote exists, no
branch, no PR). Documented in `INCIDENTS.md`.

**INC-003 (measurement, serious).** My `Method` objects are stateful. `backtest()` and
`probe_score()` refit them in place, so in two experiments the final prediction was sometimes
read from a model left over from a *prefix or perturbed* fit. This produced a clean, plausible
and **entirely false** result: "my improved robustness evaluator is worse (0.47 vs 0.79)".
I caught it only by noticing that the same configuration produced 0.50 in one script and 0.79
in another. After the fix, the conclusion reversed: the evaluator is +4.8 points better
(p < 0.01 by bootstrap CI), and the earlier numbers are void. Fix: `Method.fresh()`; all
evaluations now construct a new model per operation.
*Lesson: cross-check the same quantity computed by two independent code paths. A plausible
number is not a verified number.*

**INC-004 (design, conceptual).** The first ambiguity test was tautological
(an abstention rule defined by the ambiguity measure scored AUC = 1.0). It looked like the
strongest result in the session and was worth nothing. Fix: independent criteria, which then
refuted my original framing ("information is insufficient" is space-relative, not a property
of the data).

**INC-005 (statistic).** The 1.5B bf16 measurement may be numerically invalid on this CPU
(no AVX-512 BF16); I flag it as inconclusive rather than reporting it as capability.

---

## 7. Limitations

- **Single synthetic domain.** SEQ and RULE share a generator. Results are "generalisable
  across seeds and across two task categories", not "generalisable capability".
- **The library and the signature vocabulary are human-designed.** EXP-3 narrows the
  prescription but does not eliminate it. The system does not invent new *kinds* of structure;
  it instantiates and selects among kinds that a designer named.
- **Ground truth is exact only because I generated it.** No experiment here involves real-world
  ambiguity, noisy labels, or a goal the system chose for itself.
- **No independent evaluator agent.** I was both the experimenter and the subject of the
  metacognitive claims; the mitigations are deterministic scoring, held-out generators, and
  cross-checks, not independence.
- **My own instances are not hidden from me.** I could inspect any file. The mitigations are
  procedural (item generation is code, scoring is deterministic, and I did not tune on the
  test seeds).
- **The neural baseline is weak (0.5B) and partly inconclusive (1.5B bf16).**

---

## 8. Resource usage (observable)

- **Session window: 2026-11-29 07:50:31 → 08:39:52 UTC (≈49 min).** The narrative timestamps in
  `LOG.md` (07:50 → 10:05) are not wall-clock; see `ERRATA.md` E-002. Compute: 4 vCPU, ≤10 GB RSS
  peak (1.5B fp32), ≤5.5 GB for the 0.5B runs.
- Experiments actually executed: EXP-1 (neural subject, 5 conditions × 40 items + 3 format
  ablations), EXP-2, EXP-3 (5 seeds), EXP-4 (incl. 900-item paired test), EXP-5 (5 seeds),
  EXP-6 (3 subprocess handoffs), EXP-7 (16-point weight grid), EXP-8 (3 sweeps). EXP-2 and EXP-4
  were re-run at the time after INC-003 was fixed; EXP-3, EXP-5, EXP-6 and EXP-7 were first
  produced before the fix and were not re-run then (see `ERRATA.md` E-003). In the final
  preservation pass, **all seven deterministic experiments were re-executed against the final
  code in a fresh container and reproduced byte-identical JSON** (`REPRODUCIBILITY.md`).
- One re-run was necessary for a *resource* reason rather than a code reason: the first EXP-1
  launch made no measurable progress for ~40 min because I had three other 4-thread experiments
  competing for 4 cores. I terminated that process (the only one I killed; verified by `pgrep`
  that no other job of mine was running), re-ran it alone, and it completed in ~12 min with
  reproducible results (0.325 vs 0.300 on SEQ-DEV across the two runs). Lesson: on a 4-core
  sandbox, one heavy job at a time, and use per-condition progress prints to distinguish
  "slow" from "hung".
- Disk: ~3 GB model cache (`/workspace/.cache/huggingface`), ~200 KB of results.
- No paid APIs, no purchases, no external services beyond model weights and PyPI.
- Total experiment runtime: EXP-2/3/4/5/6/7 together ≈ 4 min of CPU; the LLM probes dominate
  (~40 min) and produced the least informative results per minute.

---

## 9. Why I stopped here (the decision, not the milestone)

I had no prescribed stopping milestone, so I made one up and then applied it. Three criteria,
applied in this order:

1. **Would the next experiment discriminate between hypotheses I actually hold?** If two
   plausible outcomes lead to the same conclusion, it is not worth running. By ~09:50 the
   remaining sequence experiments were all variations on one generator family; more seeds would
   narrow intervals around numbers I already trust (sd ≈ 0.01 across 5 seeds) without changing
   any conclusion.
2. **Is it a threat to a claim already written down?** Then it is worth a small amount of
   compute even after "stopping". This is why EXP-8 exists *after* the report was first drafted:
   I had claimed label-free selection works, but had never tested the standard way that claim
   fails (candidates that fit the observed data perfectly and extrapolate nonsense). It took two
   minutes and it was a genuine validity threat, so it was worth it. The LLM re-run was likewise
   completion of compute already committed, not a new line of inquiry.
3. **Does it need resources I do not have or approval I have not been given?** Asking a competent
   model (≥7B, or an API) whether it shows the same introspection failure is the most valuable
   single next experiment, and it needs GPU or a paid API. I did not do it and I did not
   substitute a weaker proxy while describing it as if it answered the question.

What would have made me continue instead: a result that was *unstable* across seeds, a claim
whose mechanism was unexplained, or a cheap experiment that could overturn a headline number.
None of those held at the end. I prefer to hand over a smaller set of findings I can defend than
a larger set I cannot.

I did not stop because the work was finished. The diagnosis bottleneck (§2, EXP-3) is the real
open problem, and the next substrate is not a variation of this one.

## 10. Reproduce

```
/workspace/.venv/bin/python -m spike.tasks          # substrate self-test (contract assertions)
/workspace/.venv/bin/python -m spike.exp2 --n 80 --seed 7
/workspace/.venv/bin/python -m spike.exp3 --n 40
/workspace/.venv/bin/python -m spike.exp4
/workspace/.venv/bin/python -m spike.exp5 --n 70
/workspace/.venv/bin/python -m spike.exp6
/workspace/.venv/bin/python -m spike.exp7
/workspace/.venv/bin/python -m spike.exp8
/workspace/.venv/bin/python -m spike.exp1 --model Qwen/Qwen2.5-0.5B-Instruct --n 40   # needs weights
```
Each writes JSON to `spike/runs/` and prints a one-line summary. Total deterministic runtime
< 5 min except EXP-1 (~12 min, CPU inference). Raw model logs are in `logs/`.

---

## 11. Post-handover continuation (2026-11-29)

This section was added after the v2.0 programme closed. It does not revise any v2.0 result.

The handover audit (`HANDOVER_AUDIT.md`) resolved the nine open gaps and identified the most
important unanswered question: the prior work never tested whether the system can detect that
its **evaluator** is inadequate. Every positive result above relied on a designer-supplied
evaluator that happened to fit the task.

That question was pre-registered and tested as **EVAL-1** in a new domain (discrete structural
causal models, no shared primitives with SEQ/RULE). The system had to predict a held-out
intervention while choosing between an observational evaluator (defective), an interventional
evaluator, and a hybrid, using only data it collected.

Result, in one line: **the default evaluator was repaired from 0.0817 to 0.0406 mean TV,
recovering 81 % of the gap to the oracle structure (0.0309); active data collection after repair
reached 0.0313.** The repair generalised across all pre-registered mechanism splits. The
self-diagnostic was only moderately calibrated (AUC 0.70–0.77), and 36 % of items were exact
ties, so the honest claim is "detect and switch reliably", not "perfectly calibrated
meta-evaluation".

Full report: `experiments/eval1/RESULTS.md`. Pre-registration:
`experiments/eval1/PREREGISTRATION.md`. Raw data: `experiments/eval1/runs/eval1.json`.
Deviations: `experiments/eval1/DEVIATIONS.md`.

This remains a **procedural** result, not a language-model result, and it is not independently
replicated. The successor question is whether the system can **construct** an evaluator that was
not in its menu (EVAL-2).

