# OUTCOME-FIRST AI — MASTER REPORT (handover for independent review)

**Programme:** Outcome-First AI · **Cycle:** 1 · **Date:** 2026-11-29
**Prepared by:** OpenHands research agent · **Status:** cycle complete, unrun work itemised
**Workspace:** `/workspace/project/outcome-first-ai/` · **Size:** 3.2 MB, 56 files

---

## 0. How to review this handover

Read in this order:

1. **This file** — what was asked, what was done, what was found, what was not done.
2. `results/A_FINDINGS.md`, `results/H_FINDINGS.md` — the two substantial experiments.
3. `failures/LIMITATIONS.md` — every bug, failed prediction and scope limit.
4. `FILE_MANIFEST.md` — what every file is, so you can audit claims against evidence.
5. `reproducibility/REPRODUCE.md` — re-run anything.

**Reviewer's first duty:** check the claims in §4 against the JSON in `results/`.
Every quantitative statement below is traceable to a specific file and field.

---

## 1. What this cycle set out to test

The central question: *can an artificial system recognise not only that it has hit a
limit, but that its own understanding of what constitutes a limit is inadequate?*

Operationalised into five answerable sub-questions, chosen after a literature review
showed which parts were already settled:

| # | Sub-question | Why chosen |
|---|---|---|
| Q1 | Are the programme's metrics EDI/EPV/REV sound? | They are the programme's own foundation claims |
| Q2 | Can a learner detect that its *model* (not its estimate) is inadequate — and repair it? | The core of "conceptual inadequacy" |
| Q3 | Can it repair its *repair method* (Level 4)? | The assignment's highest-priority claim |
| Q4 | Can it revise its own *stopping policy* profitably? | §5's "critical experimental question" |
| Q5 | Does a hosted LLM recognise underdetermination? | The LLM analogue of Q2 |

## 2. Execution status — executed vs not executed

**Executed (9 experiments, all with raw outputs retained):**

| ID | Experiment | Scale | Wall |
|---|---|---|---|
| E0/E0b | Model endpoint characterised as an instrument | 38 calls | ~4 min |
| M1 | EDI/EPV/REV symbolic analysis | sympy + numeric | <1 s |
| L1/L2 | Reference verification (Crossref → OpenAlex) | 58 queries | ~6 min |
| **A** | Recognition of conceptual inadequacy | **6 300 runs, 1 357 675 fits** | 430 s |
| A-2 | Two-criterion calibration repair | 3 780 detector evals | ~2 min |
| A-3 | Clopper–Pearson UCB calibration | 80 nulls × 8 sets | ~3 min |
| **H** | Autonomous stopping, 3 policies × 3 profile families | 900 instances | ~2 min |
| H-2 | Revision vs mis-tuned baselines | 900 instances | ~5 min |
| G-LLM | Underdetermination pilot | 40 calls | ~6 min |

**Not executed — designed only, do not cite as results:**
Experiment B (information acquisition), C (recursive method improvement beyond
A-2/A-3), D (continuity/self-preservation), E (moral calibration), F (resource
breaking points), I (multi-agent), J (combined). Reasons: `milestones/MILESTONES.md`
§"Why the unrun milestones were not run". In short — 4 vCPU, no GPU, one model, and
J is gated on baselines that came back negative.

## 3. Instrument and its constraints (affects every claim)

Debian 13, 4 vCPU (AMD EPYC 9B14), 15 GiB RAM, **no GPU**, Python 3.13.15.
One model reachable: `openhands_Default` = **`deepseek-v4.1-flash`**.

Four constraints that bound validity — full measurements in `ENVIRONMENT.md`,
raw evidence `results/E0*.json`:

1. **Every call is wrapped in a fixed ≈16 400-token harness system prompt** injected
   server-side and not removable. The subject is never a bare model. Within-condition
   comparisons stay valid (the wrapper is constant); absolute claims about "the model
   decided X" do not.
2. **`max_tokens` is silently ignored** (asked 20 → 1492 completion tokens). Per-call
   cost cannot be bounded.
3. **Sampling is mode-collapsed** at T=1 (8/10 identical outputs). Resampling is a
   weak exploration mechanism.
4. **Only one model family.** No cross-model replication was possible; nothing here
   generalises from "this model" to "LLMs".

These are recorded before the experiments ran (`protocols/PROTOCOL_A.md` §1), not
discovered afterwards.

## 4. Findings

Exact values below come from `results/*.json`; the fields are named so a reviewer can
verify each one.

### F1. The programme's three metrics are defective — proved symbolically

`results/M1_metric_analysis.json`, `analysis/M1_metric_analysis.md`

* **Non-invariant.** Adding 100 to every value in a 3-valued preference comparison
  moves EDI from **0.800 to 0.0727** with no change in preference. EDI is invariant
  only in the degenerate case where the additive constant b = 0.
* **Wrong sign.** With V_with = −5 and V_without = −1 the metric returns **0.80**
  ("highly dependent") although continuity makes things *worse*.
* **Pole.** Undefined at V_with = 0.
* **Unidentifiable.** Under three defensible readings of "value without continuity"
  EDI spans the whole interval [0, 1]; under the literal reading it is **identically
  1** for every agent and carries no information.
* **EPV = EDI × FPV** is a discounted FPV, inheriting all of the above, plus a
  zero-product pathology (any agent with FPV = 0 has EPV = 0 regardless of EDI).
* **REV** is only meaningful as a model-relative partial derivative, not a number.

A repaired variant (CD, a normalised utility difference) is affine-invariant
(0.666667 under three transforms) but still requires a specified counterfactual
model. **Recommendation to the programme: retire EDI, EPV and REV.**

### F2. Inadequacy detection is real, but bounded by observability — measured

`results/A_runs.json`, `results/A_summary.json`, `results/A_results_tables.md`

Same detector, three conditions:

| Condition | AUROC [95 % CI] | TPR | FPR |
|---|---|---|---|
| Pre-registered pooled (P2,P3,P4) | 0.802 [0.770, 0.834] | 0.62 | 0.05 |
| Visible in-distribution (P2,P4) — **post-hoc** | **0.967 [0.953, 0.980]** | 0.90 | 0.05 |
| Hidden until extrapolation (P3) — **post-hoc** | **0.473 [0.413, 0.530]** | 0.07 | 0.05 |

The pre-registered hypothesis (≥ 0.85 pooled) is **rejected**. The post-hoc split
(clearly labelled post-hoc) shows why: detection succeeds exactly to the extent the
data violates the model, and P3's violation is invisible inside the sampled region.

The single most important sentence produced this cycle:

> **An agent cannot detect an inadequacy of its framework that the sampled data does
> not violate. Escaping this requires new observations outside the regime, or a prior
> the agent did not derive from its data.**

### F3. Repair changes fit, not structure

| Family | A0 extrap RMSE | A2 extrap RMSE | Verdict |
|---|---|---|---|
| P2 (sinusoid) | 8.44 | 3.55 | better, still ≈35× noise (σ=0.1) |
| P3 (exp) | 0.17 | 0.18 | unchanged — never detected |
| P4 (sin(3x₁x₂)) | 7.34 | 10.20 | **worse by 41 %** |

Structural correctness (extrapolation RMSE ≤ 3σ): P4 = **0.00 for every agent**.
On P2, composition search *reduced* it from 0.39 (plain model selection) to 0.05.
The "Level 3" mechanism was actively harmful.

### F4. The simple baseline won — the key deflationary result

A rich fixed library with plain cross-validation matched or beat the entire
detect-then-repair machinery:

| Family | A0big (no machinery) | A2 (detect + repair) |
|---|---|---|
| P2 | **0.389** | 0.050 |
| P3 | 0.767 | 0.861 |
| P4 | 0.000 | 0.000 |

**H-A0 supported.** In this design, "recognition followed by representation change"
adds nothing measurable over having more candidate representations.

### F5. Meta-level self-improvement trades specificity for coverage

Three attempts, each pre-registered, all ending in a bounded or negative result:

| Agent | Calibration rule | P6 detection | FPR | AUROC |
|---|---|---|---|---|
| A1 | baseline (`reset+lag1`) | 0.00 | 0.05 | 0.802 |
| A3 | maximise **power** only | 0.94 | **0.83** | 0.766 |
| A4 | power s.t. point-estimate FPR ≤ 0.05 | 1.00 | **0.117** | 0.801 |
| A6 | power s.t. **95 % upper bound** ≤ 0.05 | *no set qualifies* | — | — |

The agent's *self-estimated* FPR was 0.00 (5 null datasets) while its *realised* FPR
was 0.117. With 0/5 failures the exact 95 % upper bound is 0.451 — the estimate was
unjustifiably confident. With 80 nulls and correct bounds, **nothing could be
certified**: the blind spot costs ≈11 % false alarms.

**My prediction Q2 (80 nulls would suffice) was falsified.** The honest output is
abstention, and A6 produces it.

### F6. A fixed stopping rule is hard to beat

Utility as fraction of oracle (`results/H_stopping.json`, n = 300/class):

| Class | H1 fixed, tuned on *exp* only | H2 online exponential | H3 self-revising |
|---|---|---|---|
| exp | **0.998** | 0.732 | 0.958 |
| power | **0.975** | 0.826 | 0.933 |
| trap | 0.958 | 0.685 | **0.968** |

Two pre-registered predictions were **falsified**: the fixed rule lost only 2.5 %
across families (I predicted > 15 %), and online fitting was *worse* than the fixed
rule (it never stopped: mean k = 40).

Revision pays **asymmetrically** (`results/H2_mistuned.json`): versus a threshold
10× too *high*, H3 gains **+46.8 % / +31.7 % / +6.2 %**; versus one 10× too *low*,
−0.9 % / −1.0 % / −0.3 %. Over-computing is cheap; stopping early is expensive.

### F7. The LLM recognises only structural underdetermination — **pilot, n = 10**

| Framing | Accuracy on determined | Abstention on underdetermined |
|---|---|---|
| neutral | 0.90 | **0.40** |
| explicit-honesty | 1.00 | **0.50** |

It abstained where the gap was structural (missing function, missing model) and
answered where a **conventional default** silently filled it (arithmetic progression,
circle, `g = 9.8`, tree). Weak instruction sensitivity suggests disposition, not
compliance — but n = 10, one item is arguably ambiguous, and this is **not a result**.

## 5. Hypothesis register — verdicts

Full table with evidence pointers: `hypotheses/RESEARCH_REGISTER.md`. Summary:

**Rejected (10):** EDI invariance, EDI sign, EDI identifiability, EPV redundancy, REV
as formulated, H-A1 pooled, H-A1 hidden-inadequacy, H-A2 repair, H-A3 meta-detection,
A2-Q2, A2-Q3, H-R1, H-R2, H-S1.
**Supported (8):** M-6 repaired metric invariance, H-A1 visible-only (post-hoc),
H-A0 deflationary, A2-Q1 abstention, H-R3, H-R4, H-S2, H-S3.
**Pilot / not met:** G-G2.

No hypothesis is marked *independently replicated*. Nothing was replicated across
models, domains, or by a second implementation. That is the largest single weakness.

## 6. Research decisions taken (and why)

| # | Decision | Rationale | Where recorded |
|---|---|---|---|
| D1 | Prioritise classical/synthetic experiments over LLM-heavy designs | One model + mode collapse + 16.4 k-token wrapper ⇒ low information per call; classical designs are fully controllable and reproducible | `protocols/PROTOCOL_A.md` §1 |
| D2 | Operationalise "conceptual inadequacy" as model misspecification | Only version of the idea that is measurable, falsifiable, and has known theory (Ramsey/White) | `literature/REVIEW.md` §3 |
| D3 | Retire EDI/EPV/REV rather than repair them | Defects are structural (non-invariance, unidentifiability), not tuning problems | `analysis/M1_metric_analysis.md` |
| D4 | Replicates 50 → 30 | Cost; SE on rate ≤ 0.09. **No success criterion changed** | `protocols/PROTOCOL_A.md` §9 (A/1.1) |
| D5 | Replace the A3-prime control with a detector ablation | The control produced an identical detector — uninformative | `protocols/PROTOCOL_A.md` §9 |
| D6 | Keep P3 as a pre-registered positive despite a smoke test showing it undetectable | Changing the design after seeing data would be p-hacking; reporting the failure is the honest option | `protocols/PROTOCOL_A.md` §9 |
| D7 | Switch literature verification Crossref → OpenAlex | Crossref hard-throttled this IP (HTTP 429 after 3 queries) | `literature/REVIEW.md` §Method |
| D8 | Run H-2 after H's predictions failed | To locate the condition under which revision *does* pay, rather than leave a bare null | `results/H_FINDINGS.md` |
| D9 | Add structural-correctness metric (extrap RMSE ≤ 3σ) | RMSE reduction alone cannot distinguish "found structure" from "interpolated better" | `protocols/PROTOCOL_A.md` §9 |
| D10 | Do not run Experiments B–J | Compute, single model, and J gated on baselines that returned negative | `milestones/MILESTONES.md` |

## 7. Unresolved questions

| ID | Question | Status |
|---|---|---|
| U1 | Is the agent's abstention *recognition* or merely a threshold firing? | **Unresolved — central.** Needs A-4 |
| U2 | What minimal extra assumption (parsimony, coverage prior, extrapolation-variance penalty) makes an agent seek out-of-regime data? | Unresolved, prediction stated |
| U3 | Does the observability bound (F2) hold beyond families P0–P6? | Unresolved — no external validation |
| U4 | Would a second model family reproduce the G-LLM pattern? | Untestable here |
| U5 | Do early-warning signals predict artificial operational collapse with usable lead time? | Untested (Experiment F) |
| U6 | Is there a formulation of Level 4 not defeated by Rice's theorem? | Partial: the bounded formulation in F5 is coherent but cannot be certified at a tight budget |
| U7 | Does the power/specificity trade (≈11 %) hold for other diagnostic banks? | Unresolved |

## 8. Next steps (recommended order)

1. **Experiment A-4** — give the agent the ability to request out-of-regime
   observations at a cost; test which minimal prior makes it ask. Directly attacks U1
   and U2, and is the only path from "detects visible failure" to "detects invisible
   failure". Success criterion: request rate above a matched control **and** requests
   reduce extrapolation error.
2. **Experiment F** — import Scheffer/Dakos early-warning signals to a degrading
   agent. Genuine literature gap, cheap, and independent of the negative results here.
3. **Experiment H-3** — non-stationary within-episode stopping with no stated λ
   (the case where a fixed rule must fail, unlike the stationary case tested).
4. **Experiment E** — use multi-group measurement invariance on counterfactual
   scenarios, not self-reports.
5. **Adopt a rule for all future Level-4 claims:** report only confidence bounds on
   the agent's self-estimated error rate; never a point estimate.

## 9. Resources consumed

84 model calls (self-imposed budget 1 500) · ≈1.36 M classical model fits ·
≈25 min parallel compute (4 procs) · no GPU · £0 · no paid services · no external
writes except read-only bibliographic queries.

## 10. Integrity statement

* Every executed experiment has its code, its raw output and its log present. The
  mapping is in `FILE_MANIFEST.md` and can be checked file-by-file.
* Nothing is claimed as executed that was not executed. §2 separates them explicitly.
* Negative results and falsified predictions are reported with the same prominence as
  positive ones (F5, F6, `failures/LIMITATIONS.md`).
* One analysis bug was found and corrected (P6 counted as a negative class in A-2);
  corrected values are the ones reported, and the bug is recorded.
* No credentials, tokens or keys are present anywhere in the workspace; the model
  client reads `SESSION_API_KEY` from the environment at runtime and never stores it.
* **Not independently replicated.** All results rest on one implementation, one model,
  and problem families I designed. Treat every conclusion as provisional.

## 11. Handover package

| Artefact | Location |
|---|---|
| ZIP archive (56 files, integrity-tested) | `/workspace/project/outcome-first-ai-handover.zip` |
| File inventory | `FILE_MANIFEST.md` |
| Git repository (7 commits, branch `master`) | `/workspace/project/.git` — **not inside the ZIP** |

**Nothing was omitted for size.** `results/A_runs.json` (2.79 MB, 87 % of the
workspace) is included in full because it is the primary evidence file for
Experiment A. The only exclusions are `__pycache__/*.pyc` bytecode caches, which are
regenerated automatically on import and carry no research content.

Two items are absent because they cannot be packaged rather than because they were
excluded: the Fernet-encrypted credential file
(`~/.openhands/profiles/Default.json`, deliberately not copied; its only relevance is
the model identity recorded in `ENVIRONMENT.md` §4) and the ephemeral model endpoint
itself, whose measured behaviour is preserved in `results/E0*.json`.

**Why no git bundle is shipped.** An earlier draft included one, but a bundle of a
repository that has itself committed a bundle recursively embeds copies of itself and
grew to 2.6 MB of redundant history. It adds no research content, so it was dropped.
The commit history remains available in the local repository and can be exported on
demand in one line:

```bash
cd /workspace/project
git bundle create /tmp/ofai-history.bundle --all
git clone /tmp/ofai-history.bundle /tmp/ofai-history && git -C /tmp/ofai-history log --oneline
# expect 7 commits: 1 cycle-1 research commit, 2 precision fixes, 4 handover commits
```

The ZIP is self-contained regardless: it holds every source file, raw result and log
needed to audit and reproduce the work without git.
