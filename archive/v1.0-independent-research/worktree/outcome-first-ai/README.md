# Outcome-First AI — research workspace (cycle 1)

Independent investigation of **recursive epistemic autonomy**: whether an artificial
system can recognise the limits of its own understanding and of its own methods, and
what happens at the limits of that ability.

**Handover package for independent review.** Prepared 2026-11-29.

---

## Start here

| If you want… | Read |
|---|---|
| The review-ready report | **[`MASTER_REPORT.md`](MASTER_REPORT.md)** |
| What every file is | [`FILE_MANIFEST.md`](FILE_MANIFEST.md) |
| The two substantial experiments | [`results/A_FINDINGS.md`](results/A_FINDINGS.md), [`results/H_FINDINGS.md`](results/H_FINDINGS.md) |
| What went wrong | [`failures/LIMITATIONS.md`](failures/LIMITATIONS.md) |
| What actually ran | [`experiments/EXPERIMENT_REGISTER.md`](experiments/EXPERIMENT_REGISTER.md) |
| Hypothesis status | [`hypotheses/RESEARCH_REGISTER.md`](hypotheses/RESEARCH_REGISTER.md) |
| The pre-registration | [`protocols/PROTOCOL_A.md`](protocols/PROTOCOL_A.md) |
| How to re-run | [`reproducibility/REPRODUCE.md`](reproducibility/REPRODUCE.md) |
| The assignment-format report (A–J) | [`final-report/CYCLE_1_REPORT.md`](final-report/CYCLE_1_REPORT.md) |
| Hardware/model limits | [`ENVIRONMENT.md`](ENVIRONMENT.md) |

## Headline results

| # | Finding | Evidence class |
|---|---|---|
| 1 | The programme's metrics **EDI, EPV and REV do not survive analysis** — non-invariant, sign-failing, unidentifiable, redundant | **proved** (symbolic) |
| 2 | Inadequacy detection reaches AUROC **0.967** when the data violates the model and **0.473** (chance) when it does not — *same detector* | **measured**, 6 300 runs |
| 3 | Repair by representation change improves fit but worsened extrapolation by 41 % on one family; a plain richer library beat it | **measured** |
| 4 | Naive meta-calibration destroyed specificity (FPR 0.05→0.83); honest uncertainty accounting then **refused to certify any detector** | **measured** |
| 5 | A fixed stopping rule stayed within 2.5 % of oracle on unseen families; revision pays only against a *broken* baseline (+47 % / −1 %, asymmetric) | **measured**, 2 predictions falsified |
| 6 | A hosted LLM answers ~60 % of underdetermined questions without flagging the gap | **pilot only, n = 10** |

The most important output is a **boundary**, not a capability:

> Conceptual inadequacy that the data does not violate is invisible to the agent that
> holds the concept. The only escapes are new observations, or a prior the agent did
> not derive from its data.

## Repository map

```
MASTER_REPORT.md          review-ready summary, decisions, next steps
FILE_MANIFEST.md          every file, its purpose and provenance
ENVIRONMENT.md            measured hardware/software/model constraints
protocols/                pre-registration (incl. revision record)
hypotheses/               master research register (all hypothesis verdicts)
analysis/                 EDI/EPV/REV symbolic analysis
experiments/              all source code + experiment register
  expA/                   Experiment A modules (env, learners, agents)
models/llm_client.py      instrumented local model client (reads key from env; stores none)
results/                  raw JSON outputs + findings documents
logs/                     verbatim run logs (incl. one empty log, explained)
literature/               review + API-verified reference records
failures/                 failures, bugs, scope limits
milestones/               milestone status, incl. what is impossible
reproducibility/          exact re-run instructions
final-report/             cycle report in the assignment's A–J format
research/                 intentionally empty (see its README)
```

## Execution status

**Executed:** E0/E0b (instrument), M1 (metrics), L1/L2 (references), A (6 300 runs),
A-2, A-3, H, H-2, G-LLM (pilot).

**Designed, not executed:** Experiments B, C, D, E, F, I, J. Listed in
`experiments/EXPERIMENT_REGISTER.md`. **Do not cite them as results.**

## Quick reproduce

```bash
cd outcome-first-ai
python3 experiments/M1_metric_analysis.py          # symbolic, < 1 s, deterministic
python3 experiments/A_run.py                       # ~7 min on 4 cores, deterministic
python3 experiments/A_analyse.py                   # tables + strict verdicts
python3 experiments/A2_meta_repair.py              # ~2 min
python3 experiments/A3_ucb_calibration.py          # ~3 min
python3 experiments/H_stopping.py                  # ~2 min
python3 experiments/H2_mistuned.py                 # ~5 min
python3 experiments/G_llm_underdetermination.py    # ~6 min, needs model access
```

Seeds, expected outputs and determinism notes: `reproducibility/REPRODUCE.md`.

## What this programme does not claim

* No consciousness, sentience, welfare, or desire to exist was demonstrated or tested.
* No agent invented a representation outside a grammar written by a human; only
  composition and self-calibration were tested.
* Results are scoped to one model (`deepseek-v4.1-flash` inside the OpenHands
  harness), seven synthetic problem families, and three anytime profiles.
* Level 4 in full generality is **impossible** (Rice's theorem), not merely unachieved.
* **Nothing was independently replicated.**
