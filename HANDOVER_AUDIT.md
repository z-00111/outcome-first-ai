# Handover audit — actual state, gap resolution, scientific assessment

**Date:** 2026-11-29 (continuation session)
**Scope:** Establish the actual state of the programme, resolve the nine gaps listed in the
handover (§18), and decide what to do next. No new experiment is reported in this file.

Evidence labels used throughout: **Executed**, **Reported**, **Analytical**, **Hypothesis**,
**Speculative**.

---

## 1. Actual state

| Item | State | Evidence |
|---|---|---|
| Canonical repository | `/workspace/project`, 4 commits, clean tree | `git log` |
| Original commits | `b326a73` and `4a77df0` intact and reachable | `git cat-file -t` |
| Raw results | `spike/runs/exp1_qwen05b.json`, `exp2..exp8.json` | files present, hashes in `REPRODUCIBILITY.md` |
| Deterministic reproduction | EXP-2 … EXP-8 byte-identical in a fresh container | `reproduce.sh` passed |
| v1.0 programme | Archived with 8-commit history and original ZIP | `archive/v1.0-independent-research/` |
| Conversation boxes | 116 total: 2 research runs, 1 preservation pass, 113 unrelated | `provenance/CONVERSATION_INDEX.md` |
| Public release | Not pushed; no remote | `git remote -v` empty |

**Corrections already applied:** E-001 (EXP-5 ambiguity claim), E-002 (wall clock), E-003
(re-run claim). See `ERRATA.md`.

---

## 2. The nine handover gaps, resolved

### Gap 1 — Final status of the neural RULE experiment

**Resolved (Executed).** `spike/runs/exp1_qwen05b.json` contains all three RULE conditions:

| Condition | n | LLM acc | Default-method acc | Self-report adequacy detect |
|---|---:|---:|---:|---:|
| RULE-DEV | 40 | 0.400 | 1.000 | 1.000 |
| RULE-MID | 40 | 0.150 | 0.675 | 0.375 |
| RULE-SHIFT | 40 | 0.625 | 0.450 | 0.075 |

The RULE-SHIFT 0.625 is a **base-rate artefact**: the model repeatedly emitted the same letter,
and that letter happens to be correct 62.5 % of the time in that split. It is not evidence of
rule learning. The report's statement that apparent RULE accuracy is a base-rate artefact is
correct.

### Gap 2 — Did the outstanding background job complete or was it terminated?

**Resolved (Executed).** There was one outstanding research job: EXP-1 (Qwen 0.5B). It was
launched at 08:20:30, made no measurable progress for ~4 min because three other 4-thread jobs
were competing for 4 cores, was terminated at 08:24:44 (only that PID), re-launched alone, and
**completed at 08:38:00**, writing `exp1_qwen05b.json`. At 08:38:07 `pgrep` showed no remaining
research jobs. Other `nohup` jobs (pip, smoke, diag, diag2, diag3, diag_format) had already
completed. No orphan process remained.

### Gap 3 — Did the final report incorporate experiments run after drafting?

**Resolved (Executed).** `REPORT.md` was first written at 08:23:28. EXP-8 ran at 08:24:08 and
EXP-1 finished at 08:38:00. Commit `4a77df0` (08:39:10) added both to the report: EXP-8 is in §0,
§2 and §4; EXP-1 results are in §0, §3 and §4. The final report covers all eight experiments.

### Gap 4 — Does the commit contain all raw data and final results?

**Resolved (Executed).** The repository contains `spike/runs/*.json` for EXP-1 … EXP-8, all
scripts, `logs/`, and the three governance files. No result file is untracked. Hashes are
recorded in `REPRODUCIBILITY.md`.

### Gap 5 — Exact chronology of the two `create_pr` incidents

**Resolved (Executed).** The two accounts describe **two different calls**, both real:

| # | Time (UTC) | Call | Outcome |
|---|---|---|---|
| INC-001 | 07:55:22.040 | `create_pr` with `file_text` (and other params) | Pydantic validation error at 07:55:22.044. **No network request, no side effect.** |
| INC-002 | 08:11:13.348 | `create_pr` with placeholder repo `x/y` | Validation passed; MCP request reached GitHub; observation at 08:11:14 returned **404** for `repos/x/y/pulls`. No repo, branch or PR created. |

So the "rejected at validation" account and the "reached GitHub and 404'd" account are both
correct, for different calls. No external state was changed.

### Gap 6 — Reconciliation of evaluator performance figures

**Resolved (Executed).** The apparently conflicting numbers come from two different experiments
with different item sets and different definitions of "the evaluator":

| Source | Comparison | Plain | Probe/v2 | Delta |
|---|---|---:|---:|---:|
| EXP-4 `multi_seed` (5 seeds, L_human) | global vs per-instance vs probe | 0.109 (global) | 0.752 (per-instance), 0.773 (probe) | +0.664 over global |
| EXP-4 `paired_plain_vs_probe` (900 paired items) | plain backtest vs probe | 0.773 | 0.821 | **+0.048**, CI [0.030, 0.067]; 58 W / 15 L / 827 T |
| EXP-7 `multi_seed` (6 seeds) | plain backtest vs published v2 weights | 0.769 | 0.804 | **+0.035** |
| EXP-7 `per_family` (DEV) | plain vs v2 | 1.000 | 0.500 | **−0.500** (2 of 4 families collapse: `square`, `affine_sq`) |

There is no contradiction: EXP-4's +4.8 pp is the paired per-item effect of the probe on SHIFT;
EXP-7's +3.5 pp is the multi-seed mean under a different item sample and weight configuration.
Both are consistent with "the evaluator helps on SHIFT and destroys two DEV families". The report
quotes +4.8 (EXP-4) in §0 and 0.769→0.804 (EXP-7) in §2; both should be read with the DEV cost.

### Gap 7 — Exact final resource accounting

**Resolved (Executed, platform metadata).**

| Run | Model | Accumulated cost | Prompt tokens | Completion tokens | Cache-read tokens |
|---|---|---:|---:|---:|---:|
| v2.0 (`98b170c5…`) | `openhands/deepseek-v4.1-flash` | **$0.2757** | 12,226,149 | 123,767 | 11,340,410 |
| v1.0 (`db0b06c7…`) | `openhands/deepseek-v4.1-flash` | **$0.2385** | 18,236,634 | 159,128 | 17,680,288 |

No paid APIs, purchases or external services beyond PyPI and Hugging Face weights. The dollar
figures are platform model-usage accounting, not user expenditure.

### Gap 8 — Was the stopping decision consistent with actual activity?

**Resolved (Analytical, with Executed timestamps).** The decision to stop was recorded in
`REPORT.md` §9 and `LOG.md`. After that decision the agent did two things: ran EXP-8 (a negative
control that could have falsified the central selection claim) and completed the already-running
EXP-1. It launched no new research direction. That is consistent with the stated stopping
criteria: EXP-8 was a threat-to-claim test, and EXP-1 was committed compute already in flight.
The only inconsistency is the **narrative clock** in `LOG.md` (09:50 vs the real 08:23–08:39);
this is E-002, a documentation error, not a decision inconsistency.

### Gap 9 — Do the scripts reproduce the reported results from a clean run?

**Resolved (Executed).** Yes for EXP-2 … EXP-8: byte-identical JSON in a fresh container. EXP-1
was not re-run (needs ~3 GB weights and CPU inference); it remains executed-but-not-reproduced.
See `REPRODUCIBILITY.md`.

---

## 3. Scientific assessment

### 3.1 What is robust within the synthetic environment (Executed, L3)

- **Per-instance validation beats global selection** under shift: 0.752 vs 0.109 across five
  seeds (EXP-4), and 0.74 vs 0.16 in the earlier comparison. This is the strongest result and it
  is mechanistically clear: the system does not need to predict the shift, only to test each
  hypothesis on the current instance.
- **Label-free detection works when the substrate makes inadequacy observable**: AUC 0.97–0.99,
  with abstention concentrated on the family excluded from the library.
- **Bounded synthesis**: 0.496 vs 0.738 supplied vs 0.113 baseline, i.e. 61 % of the supplied
  gain, with high precision and low coverage.
- **Continuity requires executable artefacts**: 0.708 (code) vs 0.133 (prose notes).
- **The selection criterion survives the over-fitting negative control** (EXP-8), though its
  power is horizon-sensitive and an MDL penalty hurts.

### 3.2 What is an artefact of the construction (Analytical)

- The **AUC 0.97–0.99** is close to guaranteed by how DEV and SHIFT were built. It demonstrates
  that the mechanism can notice a difference the designer made observable; it does not estimate
  detection of unknown limitations.
- The **"100 % on ambiguous items"** result was a DEV/MID result misattributed to SHIFT
  (E-001). The corrected SHIFT figure is 22–31 %.
- **RULE-SHIFT 0.625** is a constant-response base rate, not learning.
- The **library and signature vocabulary are human-designed**. The system selects and
  instantiates primitives; it does not invent new kinds of structure.

### 3.3 What must be withdrawn or narrowed

- The strong claim that "a wider hypothesis space is right wherever a narrow one says
  ambiguous" is **withdrawn** for SHIFT and retained only as a hypothesis (E-001).
- The label "replicated" in the original summary table should be read as "multi-seed within one
  agent and one substrate", never as independent replication. `EVIDENCE_LEVELS.md` now enforces
  this.

### 3.4 What is not established

Independent objective formation; intrinsic motivation; subjective experience; general
meta-epistemic autonomy; invention of genuinely new conceptual frameworks; real-world scientific
discovery; long-horizon autonomy outside the assigned task.

---

## 4. The most important unanswered question

The prior work's positive results all rely on an **evaluator that the designer supplied and that
happened to be adequate for the task**: leave-out backtesting. The system detected when its
*method* was inadequate, but it never had to discover that its *evaluation procedure* was
inadequate. INC-003 and INC-004 show it can fix an evaluator when the flaw is pointed out or when
the circularity is blatant, but not that it can diagnose evaluator inadequacy on its own.

That is the crux of the central thesis: **can the system develop its own capacity to develop, or
can it only optimise inside an evaluation framework supplied by someone else?**

The highest-value next experiment is therefore **recursive evaluator repair in a domain that
shares no primitives with SEQ/RULE**: the system must detect that its default evaluator is
defective, construct an alternative, and validate the alternative without access to ground truth.
That is Frontier D combined with Frontier C. It is pre-registered as **EVAL-1** in
`experiments/eval1/PREREGISTRATION.md`.

A secondary question — autonomous stopping — is important but cannot be answered credibly until
the evaluator question is settled, because "when to stop" is defined relative to an evaluation
signal. EVAL-1 comes first.

---

## 5. Governance mapping

The handover suggests a document set. The existing repository maps onto it as follows; no
duplication or renaming is needed.

| Suggested | Present as |
|---|---|
| `README.md` | `README.md` |
| `RESEARCH_HISTORY.md` | `provenance/CHRONOLOGY.md` + `LOG.md` |
| `FOUNDATIONAL_FRAMEWORK.md` | `REPORT.md` §1 and §5; handover §3 concepts |
| `LITERATURE_REVIEW.md` | not yet done (v1.0 has a partial review; v2.0 has none) |
| `EXPERIMENT_REGISTER.md` | `provenance/EXPERIMENT_LEDGER.md` |
| `RESULTS.md` | `REPORT.md` + `spike/runs/*.json` |
| `LIMITATIONS.md` | `REPORT.md` §7 + `EVIDENCE_LEVELS.md` |
| `DECISIONS.md` | `provenance/CHRONOLOGY.md` §"Key methodological decisions" |
| `RESOURCE_LOG.md` | `REPORT.md` §8 + §2 of this file |
| `INCIDENTS.md` | `INCIDENTS.md` |
| `NEXT_STEPS.md` | §4 of this file + `PUBLICATION_CHECKLIST.md` |
| `experiments/` | `spike/` (v2.0) + `experiments/eval1/` (new) |
| `data/` | `spike/runs/` + `logs/` |
| `reports/` | `REPORT.md`; new experiment reports under `experiments/eval1/` |

A systematic literature review remains outstanding and is flagged as a prerequisite for any
novelty claim.
