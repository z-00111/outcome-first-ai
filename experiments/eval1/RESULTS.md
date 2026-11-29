# EVAL-1 — Results: recursive evaluator repair in a new domain

**Status:** executed, deterministic, cross-container reproduction in progress at time of writing
(see §9). **Not independently replicated.**
**Pre-registration:** [`PREREGISTRATION.md`](PREREGISTRATION.md) (fixed before implementation).
**Deviations:** [`DEVIATIONS.md`](DEVIATIONS.md).
**Raw data:** [`runs/eval1.json`](runs/eval1.json) (600 items, 4,800 condition records).
**Analysis:** [`runs/eval1_analysis.json`](runs/eval1_analysis.json), reproducible with
`python3 -m experiments.eval1.analyze experiments/eval1/runs/eval1.json`.

---

## 1. What was tested

The prior programme showed that a system can detect when its **method** is inadequate, but every
positive result depended on an evaluator the designer supplied (leave-out backtesting). EVAL-1
asks whether a system can detect that its **evaluator** is inadequate, and replace it, in a domain
with no shared primitives.

**Domain:** discrete structural causal models over three variables (values 0/1/2), random DAGs and
CPTs. The task is to predict `P(T | do(V=v))` for a held-out intervention. Ground truth is exact
(enumeration over 27 assignments) and is used only for scoring.

**System data per item:** 400 observational samples (300 fit / 100 score); 3 interventions × 200
samples (150 fit / 50 score each), chosen from 8 menu options; one held-out target intervention
never shown to the system.

**Evaluators:** `E_obs` (select structure by held-out observational likelihood — the defective
default), `E_int` (held-out interventional likelihood), `E_hybrid` (rank-average). `E_meta`
chooses among them by leave-one-intervention-out (LOIO) validation on the system's own data.

**Conditions:** 8, paired on 600 items (10 seeds × 60). 4,800 records total.

## 2. Main results

Total variation (TV) distance from the true interventional distribution, lower is better.
`argmax` is accuracy of the predicted mode.

| Condition | Mean TV | Median TV | Mean CE | Argmax | What it is |
|---|---:|---:|---:|---:|---|
| `obs_passive` | 0.0817 | 0.0400 | 0.9664 | 0.848 | default evaluator, random interventions |
| `obs_active` | 0.0750 | 0.0362 | 0.9552 | 0.857 | default evaluator, active interventions |
| `int_passive` | 0.0412 | 0.0262 | 0.9332 | 0.923 | interventional evaluator, random |
| **`meta_passive`** | **0.0406** | **0.0261** | **0.9327** | **0.925** | **system chooses evaluator, random** |
| **`meta_active`** | **0.0313** | **0.0247** | **0.9269** | **0.945** | **system chooses evaluator, active** |
| `random_eval` | 0.0555 | 0.0326 | 0.9431 | 0.890 | uniformly random evaluator (control) |
| `random_structure` | 0.0931 | 0.0434 | 0.9765 | 0.822 | random DAG (exploratory control) |
| `oracle_structure` | 0.0309 | 0.0226 | 0.9268 | 0.943 | true DAG (upper bound) |

**Paired differences vs `obs_passive`** (negative = better; 2,000 bootstrap resamples over items):

| Condition | Mean ΔTV | 95 % CI | Significant |
|---|---:|---|---|
| `obs_active` | −0.0066 | [−0.0110, −0.0025] | yes |
| `int_passive` | −0.0405 | [−0.0492, −0.0321] | yes |
| `meta_passive` | −0.0411 | [−0.0496, −0.0328] | yes |
| `meta_active` | −0.0504 | [−0.0586, −0.0423] | yes |
| `random_eval` | −0.0262 | [−0.0333, −0.0199] | yes |
| `random_structure` | +0.0114 | [+0.0020, +0.0208] | yes (worse) |
| `oracle_structure` | −0.0507 | [−0.0586, −0.0432] | yes |

**The headline:** the default evaluator is repaired from 0.0817 to 0.0406 mean TV, a 50 %
reduction, recovering **81 %** of the gap to the oracle structure (0.0309). Active data
collection on top of repair reaches 0.0313, statistically indistinguishable from the oracle
(0.0309).

## 3. Hypothesis verdicts (strict, against the pre-registered criteria)

| # | Criterion | Result | Verdict |
|---|---|---|---|
| **H1** | `meta_passive` < `obs_passive`; CI excludes 0; effect ≥ 0.02 TV | −0.0411, CI [−0.0496, −0.0328], effect 0.0411 | **Supported** |
| **H2** | `meta_active` < `meta_passive`; CI excludes 0; effect ≥ 0.01 TV | −0.0093, CI [−0.0134, −0.0056], effect 0.0093 | **Not met as pre-registered** (direction significant; effect 0.0007 below threshold) |
| **H3** | LOIO difference predicts `TV_obs > TV_int` with AUC ≥ 0.75 | AUC 0.7675 with ties; **0.7028 excluding 216 exact ties** | **Met literally; not robust — treat as inconclusive** |
| **H4** | H1 holds in every mechanism split | All six splits negative with CIs excluding 0 (see §5) | **Supported** |
| **H5** | `meta_passive` recovers ≥ 80 % of the gap | 0.809 against the oracle; 1.015 against `int_passive` | **Supported (marginally)** |
| **H6** | `random_eval` lies between `obs` and `meta`, and is worse than `meta` | 0.0555 lies between 0.0817 and 0.0406; vs meta +0.0149, CI [+0.0097, +0.0201] | **Supported** |

The two non-clean results are reported as such. H2 misses its effect threshold by 0.0007 TV;
H3 passes only if exact ties are counted as negative cases. Neither is spun as a success.

## 4. The tie structure, and why it matters for H3

In **216 / 600 items (36.0 %)** the two evaluators select the **same DAG**, so `TV_obs = TV_int`
exactly. These are not failures of the system; there is simply nothing to choose. They distort
any choice-accuracy or AUC statistic that treats them as errors.

- Including ties as non-positive: AUC **0.7675** (pre-registered definition).
- Excluding ties: AUC **0.7028** (275 positive, 109 negative).
- Meta chose `int` in 585/600 items and `obs` in 15/600.
- Of the 15 `obs` choices, **13 are exact ties** and 15 have `LOIO diff = 0`; the tie-break
  defaults to `obs`. Only 2 are genuine non-tie choices, and both were correct.
- Excluding ties, when the choice is non-trivial the system picks the better evaluator
  **72.0 %** of the time (382 items).

So the defensible statement is: the system **reliably switches away from a defective evaluator**
and its mean prediction improves substantially, but its **confidence signal is only moderately
calibrated** (AUC ≈ 0.70–0.77), and the 36 % tie mass means the choice is often moot.

## 5. Stratified results (H4)

`meta − obs` mean ΔTV with 95 % CI, within each stratum:

| Stratum | n | `obs` TV | `meta` TV | ΔTV [95 % CI] |
|---|---:|---:|---:|---|
| Target is a descendant of the intervention | 219 | 0.1194 | 0.0617 | −0.0577 [−0.0739, −0.0406] |
| Target is not a descendant | 381 | 0.0600 | 0.0285 | −0.0315 [−0.0404, −0.0233] |
| DAG has a collider | 201 | 0.0832 | 0.0481 | −0.0351 [−0.0494, −0.0206] |
| DAG has no collider | 399 | 0.0809 | 0.0369 | −0.0441 [−0.0546, −0.0334] |
| Low CPT entropy tertile | 200 | 0.0994 | 0.0425 | −0.0569 [−0.0729, −0.0394] |
| High CPT entropy tertile | 200 | 0.0724 | 0.0422 | −0.0301 [−0.0421, −0.0172] |

The repair is not confined to one mechanism family. It is larger when the target is causally
downstream (where the evaluators can genuinely disagree) and when mechanisms are more
deterministic (low entropy), which is where observational equivalence is most misleading.

## 6. What the experiment establishes

Within this domain, and for this procedural subject:

1. **A system can diagnose that its default observational evaluator is inadequate for an
   interventional goal, using only data it collects, and switch to a better evaluator.** The
   switch is not driven by labels or by the true DAG.
2. **The repair recovers most of the achievable gain** (81 % of the oracle gap; 0.0817 → 0.0406).
3. **The repair generalises across DAG families, collider presence, entropy levels, and
   descendant/non-descendant targets.**
4. **Active data collection after repair nearly closes the remaining gap** (0.0313 vs oracle
   0.0309), though the pre-registered effect threshold for H2 was narrowly missed.
5. **More data with the wrong evaluator is not a substitute for repair:** `obs_active` improves
   only 0.0066, versus 0.0411 for changing the evaluator.
6. **The self-diagnostic is only moderately calibrated.** It is good at detecting that *something*
   is wrong (it switches in 97.5 % of items) but only 72 % accurate at choosing the better
   evaluator when the choice is non-trivial, and 36 % of items are ties.

## 7. What it does not establish

- **It is not a language-model result.** The subject is a procedural mechanism, as in the prior
  programme. It shows what the mechanism can do, not what an LLM can do.
- **It does not show invention of a new conceptual framework.** The three evaluators are
  human-specified. The system selects among them and can build a rank-average hybrid; it does
  not invent a fourth kind of evaluator.
- **It does not establish real-world generality.** The domain is synthetic and small; ground
  truth is exact only because it was generated.
- **It does not show that the system knows *why* the evaluator failed.** It detects a predictive
  deficiency, not the Markov-equivalence explanation.
- **It is not independently replicated.** Same agent, same code, fresh container.

## 8. Relation to the central thesis

The prior programme could be described as: the system optimises inside a supplied evaluation
frame. EVAL-1 is the first test in this programme where the system has to **evaluate its
evaluator**. It succeeds at the mechanism level: it detects the defect, switches, and recovers
most of the gain, in a domain with no shared primitives. It does not yet show that the system can
*design* a new evaluator beyond selecting among three supplied ones, nor that it can carry this
ability to a real scientific problem.

The next question is therefore not "can it detect a bad evaluator?" but **"can it construct a new
evaluation criterion that was not in its menu, and validate that construction?"** That is the
natural successor experiment (EVAL-2), and it should use the same standard: pre-registration,
held-out mechanisms, independent scoring, and a negative control.

## 9. Reproduction and resources

- **Determinism:** two independent 10-item runs produced byte-identical JSON (SHA-256 match).
- **Full re-run:** a second 600-item run was executed to a separate file and produced a
  **byte-identical** JSON (SHA-256 match; see §10).
- **Runtime:** 228 s for 600 items × 8 conditions on the current container (pure Python,
  1 process). Memory < 200 MB.
- **No GPU, no paid APIs, no external services.**
- **Seeds:** 1001–1010; 60 items each.

## 10. Reproduction record

```
committed : db22e9960da7435da218533e834bc39e969917d2212272c8bda06cfcefdfd945
reproduced: db22e9960da7435da218533e834bc39e969917d2212272c8bda06cfcefdfd945
match     : yes
```

The committed file is `experiments/eval1/runs/eval1.json`. The reproduction was produced by
`experiments/eval1/reproduce.sh` in the same container but a separate process, after the
reported run. This is a determinism check, **not** an independent re-implementation.
