# Research log (chronological, decisions first)

## 07:50 — Setup
Empty repo, no prior material. Verified sandbox is a managed cloud runtime (k8s pod), 4 vCPU,
15 GB. Internet reachable. Decision: build a *controllable* experimental subject rather than
rely on self-description, because the mandate's questions are only meaningful if competence is
measurable.

## 08:00 — Substrate design (decision)
Rejected: ad-hoc puzzle sets (no exact ground truth, and I would be judging myself).
Chose: procedurally generated families with an **explicitly defined default method** that is
provably exact on DEV and categorically outside its class on SHIFT. Rationale: this turns
"method inadequacy" into an objective property of the item, not a judgement call.
Rejected first attempt at the adequacy signal: in-sample max residual — it did **not** separate
DEV from SHIFT (piecewise series had 0 % baseline accuracy but residual 0.027). Replaced with
**leave-out backtesting** of the observed terms, which is exactly 0 on every DEV item.

## 08:15 — Attempted neural subject (decision, later revised)
Wanted LLMs as repeatable subjects for statistical power. Two Dozen Straws: 0.5B at chance-level
on every format; RULE answers are base-rate artefacts. Decision: keep the LLM as a *documented
negative baseline*, move the research questions to a procedural subject where competence is
controllable. Rationale recorded in REPORT §3 and §7.

## 08:30 — Container recycled
All pip installs lost, `/workspace` intact. Rebuilt into `/workspace/.venv` (see AGENTS.md).

## 08:45 — EXP-2 (detection + repair): positive
Default method 0.135 on SHIFT → 0.868 with generic library + label-free selection; 0.991 on
answered. Detector AUC 0.97–0.99. Decision: proceed to the harder question — is any of this real
if the library is *not* supplied by me?

## 09:00 — EXP-3 (autonomous synthesis): partial
Synthesis from failure signature reaches 0.496 vs 0.738 supplied. Decision: report the gap and
localise it (diagnosis, not search) rather than tune the heuristics until the number looks good.
Tuning the signature thresholds would be fitting the evaluation set.

## 09:10 — EXP-4 (Goodhart + attribution): the key mechanism
Global dev-selected method over a big library = 0.16; per-instance selection over the same
library = 0.74. Decision: this reframes the research question. Autonomy did not need to
anticipate the shift; it needed per-instance validation. Recorded as the main mechanistic result.

## 09:20 — EXP-5 (cross-domain): negative, plus a broken test found
The sequence procedure does not beat the default in the rule domain (0.414 vs 0.403). Also
discovered my ambiguity metric was tautological (AUC = 1.0 by construction). Replaced it with an
independent criterion; the replacement **refuted** my original framing: items called "ambiguous"
by the generator's DSL were answered correctly 100 % of the time by the richer solver, twice.
Kept both the broken result and the refutation in REPORT §6.

## 09:30 — INC-003 (serious measurement bug), then EXP-7
Stateful `Method` objects caused a false conclusion ("robustness evaluator is worse"). Caught by
cross-checking the same quantity in two scripts. Fixed with `fresh()`. Conclusion reversed:
evaluator is +4.8 pts on SHIFT, but **−50 pts on DEV**. Decision: report the trade-off, not the
winning half.

## 09:40 — EXP-6 (continuity)
Capability survives restart only as executable code (0.708) — prose notes preserve the record and
lose the capability (0.133 ≈ default 0.113).

## 09:50 — Stopping decision
Stopped the experimental programme here for three stated reasons, not because a milestone was
reached:
1. Every remaining experiment I could run with the available compute shares the same generator
   family. More seeds would tighten CIs without adding generality.
2. The diagnosis bottleneck is now well localised; attacking it needs a different substrate
   (real residual structure, not synthetic families) and is the next session's first task.
3. The neural subject that would make the claims about *learned* systems is out of reach on
   4 CPUs; going further would mean either a paid API (needs approval) or unfounded claims.
Continuing would have produced more numbers, not more knowledge.

## 10:05 — Closure (after the report was first written)
The EXP-1 launch had stalled at one condition for ~40 min. Inspected once: alive, CPU-bound,
no progress. Diagnosed as CPU contention (three other 4-thread experiments on 4 cores), not a
hang. Terminated *that process only* (verified no other job of mine was running), re-ran it
alone; it completed in ~12 min and reproduced SEQ-DEV (0.325 vs 0.300).
Two things were added after the report: EXP-8 (threat to the headline claim about label-free
selection — worth 2 min) and the constant-predictor control on RULE, which showed the LLM's
accuracy equals the base rate in all three conditions. Both are now in the report; the summary
table, §3, §4 and §8 were reconciled with what was actually executed.
Decision to stop, explicitly: no remaining experiment within reach discriminates between live
hypotheses; the next real step (a competent neural subject) needs GPU/paid API approval, and the
diagnosis bottleneck needs a different substrate. Recorded in REPORT §9.
