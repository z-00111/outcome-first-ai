# Evidence levels

This repository distinguishes six kinds of statement. The distinction is the point of the
project, so it is applied to the project's own claims.

| Level | Name | Meaning |
|---|---|---|
| **L0** | Design / hypothesis | Written down but not executed. Not evidence. |
| **L1** | Executed | A script ran and produced a raw artefact (JSON/log) in the recorded environment. |
| **L2** | Environment-validated | Deterministic given seeds; re-runnable in the original environment; artefacts retained. |
| **L3** | Cross-container reproduced | Re-executed against the final committed code in a **different container** on 2026-11-29, producing **byte-identical** JSON. Same agent, same code, same seeds. |
| **L4** | Independently replicated | Reproduced by a third party with an independent implementation. |
| **L5** | Established knowledge | Standard published result used as background, not tested here. |

**Bottom line: no claim in this repository is L4.** Everything here was produced by one agent
in one programme. L3 is stronger than "it ran once", but it is not independent replication: the
same author, code and seeds were used. A third party repeating EXP-2–EXP-8 is the next step and
is explicitly invited.

---

## Per-experiment status

| Experiment | What it tests | Level | Artefact | Notes |
|---|---|---|---|---|
| EXP-1 (Qwen2.5-0.5B) | Neural capability and self-knowledge | **L1** | `spike/runs/exp1_qwen05b.json`, `logs/exp1_05b.log` | Executed once at 08:38Z. Not re-run (needs ~3 GB weights + CPU inference). 1.5B bf16 probe is **inconclusive** (no AVX-512 BF16). |
| EXP-2 | Label-free detection + repair | **L3** | `spike/runs/exp2.json` | Re-run byte-identical (`b9b4653a…05a0b`). |
| EXP-3 | Autonomous synthesis vs supplied library | **L3** | `spike/runs/exp3.json` | Re-run byte-identical (`396eff47…76f00`). |
| EXP-4 | Attribution / Goodhart / evaluator building | **L3** | `spike/runs/exp4.json` | Re-run byte-identical (`aa5c0758…48d10`). |
| EXP-5 | Cross-domain transfer + ambiguity | **L3** for the committed metrics; **L1** for the DEV/MID 100 % sub-claim | `spike/runs/exp5.json` | Re-run byte-identical (`98719dcb…09f97b`). The DEV/MID 100 % figure is a single-seed result from the pre-rewrite run (event 316) and is **not** in the committed metric set. See `ERRATA.md` E-001. |
| EXP-6 | Continuity across restart | **L3** | `spike/runs/exp6.json` | Re-run byte-identical (`7eff4612…8dd4`). Child process path is hard-coded to `/workspace/project`; see `REPRODUCIBILITY.md`. |
| EXP-7 | Is the new evaluator actually better? | **L3** | `spike/runs/exp7.json` | Re-run byte-identical (`883d7767…40f5`). |
| EXP-8 | Negative control: can the selector be gamed? | **L3** | `spike/runs/exp8.json` | Re-run byte-identical (`baa99ad2…f84b`). |
| v1.0 programme | Cycle-1 experiments (E0 … G-LLM) | **L1** (archived) | `archive/v1.0-independent-research/worktree/outcome-first-ai/results/` | Preserved as produced; not re-executed during this pass. Separate assignment and substrate. |

---

## Status of each headline claim in `REPORT.md` §0

"Statistically supported" in the report means bootstrap CIs and/or multi-seed runs. That is a
statement about sampling variability, **not** about independent replication.

| # | Claim | Level | Caveat |
|---|---|---|---|
| 1 | Label-free self-check separates adequate from inadequate methods (AUC 0.97–0.99) | L3 | Separation is perfect by construction on DEV vs SHIFT; the result is that the system realises it. |
| 2 | Expanding the space + per-instance validation: 0.113 → 0.738 | L3 | One generator family; library is human-designed. |
| 3 | Bigger space alone is not enough: 0.16 vs 0.74 | L3 | Same caveat. |
| 4 | Self-improvement loop saturates at 1.000 and does not transfer (0.427) | L3 | Demonstration, 6 rounds. |
| 5 | A built evaluator is +4.8 pts on SHIFT (CI [3.0, 6.7]) | L3 | Paired, 900 items, 6 seeds. |
| 6 | The same evaluator halves DEV accuracy (1.000 → 0.500) | L3 | Derived from EXP-7 `per_family` (2 of 4 DEV families collapse). |
| 7 | Synthesis recovers 61 % of supplied gain (0.496 vs 0.738) | L3 | High precision, low coverage. |
| 8 | Failure diagnosis is the binding constraint | L3 | Qualitative localisation from EXP-3 coverage/precision. |
| 9 | Capability continuity only via executable code (0.708 vs 0.133) | L3 | 120 items; child-process handoff. |
| 10 | "Information is insufficient" is not a property of the data | **L1, and only for DEV/MID** | **Corrected** (E-001). On SHIFT the wider space was right only 22–31 % of the time. Treat the general claim as a **hypothesis**, not a result. |
| 11 | A 0.5B LLM shows no usable capability | L1 | Single model, single run; not reproduced. |
| 12 | Model confidence/self-report is uninformative (AUC 0.46–0.54) | L1 | Single model, 5 conditions × 40 items; not reproduced. |
| 13 | The selection criterion is not gameable (flat 0.78) | L3 | Negative control passes. |
| 14 | Validation horizon matters: 0.89 / 0.78 / 0.32 | L3 | Hyper-parameter, not principle. |
| 15 | MDL penalty hurts beyond a small weight | L3 | 0.80 → 0.59. |

---

## What "reproduced" does and does not mean here

**What was done (L3).** The final committed code was copied to a clean directory in a fresh
container and re-executed with the committed defaults on 2026-11-29. EXP-2 … EXP-8 each wrote
JSON that was **byte-for-byte identical** to the committed file (SHA-256 match; see
`REPRODUCIBILITY.md`). The substrate self-test (`python3 -m spike.tasks`) also passed.

**What was not done.** No third party re-implemented the substrate or the experiments. No
adversarial reviewer has tried to break the claims. EXP-1 was not re-run. The v1.0 archive was
not re-executed. Those are the honest gaps.

**How to close them.** Independent re-implementation of `spike/tasks.py` from its contract
(without reading the generator) and re-running EXP-2/3/4/8 would be the strongest test. Failing
that, re-running this repository from a clean clone on different hardware is the minimum.

---

## EVAL-1 — continuation experiment (2026-11-29)

| Experiment | What it tests | Level | Artefact | Notes |
|---|---|---|---|---|
| EVAL-1 | Can the system detect that its default **evaluator** is inadequate and replace it, in a discrete causal domain with no shared primitives? | **L3** (10-item determinism confirmed; full 600-item re-run byte-identical, `experiments/eval1/RESULTS.md` §10) | `experiments/eval1/runs/eval1.json` | Procedural subject. 600 items × 8 conditions. |

Per-claim status (details in `experiments/eval1/RESULTS.md`):

| Claim | Level | Caveat |
|---|---|---|
| A system can detect that its observational evaluator is inadequate and switch to an interventional one, recovering most of the gain (0.0817 → 0.0406 TV; 81 % of the oracle gap) | L3 | Procedural mechanism; synthetic domain; same agent. |
| The repair generalises across DAG families, colliders, entropy levels and descendant targets | L3 | All six pre-registered splits. |
| Active data collection after repair nearly reaches the oracle (0.0313 vs 0.0309) | L3 | Pre-registered effect threshold for H2 narrowly missed (0.0093 < 0.01). |
| The self-diagnostic is well calibrated | **Not established** | AUC 0.7675 with ties, 0.7028 excluding 216 exact ties. Treat as moderate, not strong. |
| The system can *construct* a new evaluator not in its menu | **Not tested** | It selects among three supplied evaluators. EVAL-2 is the successor. |

**Still no L4 anywhere in the programme.** EVAL-1 was produced by the same agent, in the same
container, with the same code. Independent re-implementation is the next step.

