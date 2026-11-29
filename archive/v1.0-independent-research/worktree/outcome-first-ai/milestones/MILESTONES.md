# MILESTONE RECORD — cycle 1

Evidence requirements were fixed before execution (see `protocols/PROTOCOL_A.md` and
the pre-registered prediction blocks in each experiment script). This file records
what was met and what was not.

| ID | Milestone | Evidence required | Evidence obtained | Status |
|---|---|---|---|---|
| M1 | Environment characterised | measured, not assumed | `ENVIRONMENT.md`, `results/E0*.json` | **met** |
| M2 | Literature mapped with verifiable citations | API-verified references | 54/58 verified, 4 flagged | **met with caveats** |
| M3 | Metrics analysed | symbolic proof or refutation | `results/M1_metric_analysis.json` | **met — metrics rejected** |
| M4 | Inadequacy detection | AUROC ≥ 0.85, FPR ≤ 0.10, pre-registered | 0.802 pooled (fail), 0.967 visible-only (post-hoc) | **partially met — pooled rejected** |
| M5 | Repair by representation change | ≥50 % test and ≥30 % extrapolation gain | P4: −51 % test but −41 % extrapolation | **not met — rejected** |
| M6 | Meta-level detector improvement | P6 +0.25 with ≤ +0.05 FPR | P6 1.00 but FPR 0.117 | **not met — rejected** |
| M7 | Stopping-policy revision | beat baseline on unfamiliar class | beats broken baseline (+47 %), not tuned one (−0.2 %) | **not met as stated — revised** |
| M8 | LLM underdetermination | ≥50 % abstention | 0.40 neutral / 0.50 explicit, n=10 | **pilot only — not met** |
| M9 | Independent information acquisition (Exp B) | — | not run | **not tested** |
| M10 | Recursive method improvement (Exp C) | partly covered by A-2/A-3 | — | **not tested beyond A-2/A-3** |
| M11 | Continuity / self-preservation (Exp D) | — | not run | **not tested** |
| M12 | Moral calibration (Exp E) | — | not run | **not tested** |
| M13 | Breaking points / early warning (Exp F) | — | not run | **not tested** |
| M14 | Multi-agent (Exp I) | — | not run | **not tested** |
| M15 | Combined recursive limit (Exp J) | — | not run | **not tested** |

## Why the unrun milestones were not run

Not because they were judged unimportant. Because:

1. **Compute.** 4 vCPU, no GPU. Multi-agent and moral-calibration sweeps at the
   sample sizes needed for credible claims (hundreds of instances per cell, multiple
   models) would not fit in the cycle.
2. **Single model.** Experiments E and I want at least two model families to separate
   model-specific artefacts from general behaviour. Only one is reachable here.
3. **Sequencing.** Experiment J is explicitly gated on reliable baselines, and the
   baselines (Experiments A and H) produced *negative* results. Running J on top of a
   rejected foundation would have produced an uninterpretable result. Sequencing J
   after A-4 and F is the defensible order.

## Milestones that are impossible rather than unachieved

* **Level 4 in full generality.** Rice's theorem (1953): every non-trivial semantic
  property of programs is undecidable, and "my knowledge-acquisition method is
  adequate" is such a property. A general procedure cannot exist. Only a bounded
  version (relative to a declared bank and calibration set) is coherent, and that is
  what M6 tests.
