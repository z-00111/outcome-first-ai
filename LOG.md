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

## Final preservation pass (2026-11-29, 08:51–09:05 UTC) — reconciliation and handover

This entry was added after the research programme closed. It does not change any decision above.

**What was done.**
- Located the work: the v2.0 repository was still live in the `98b170c5…` sandbox; the v1.0
  programme was in `db0b06c7…`. Both were archived with full Git history (v2.0: 2 commits,
  head `4a77df0`; v1.0: 8 commits, head `bd73710`) and restored here.
- Verified the report against the raw JSON. All summary numbers matched except the EXP-5
  ambiguity claim (E-001). Two metadata errors were also found (E-002 wall clock, E-003 re-run
  claim). All three are recorded in `ERRATA.md` and `INCIDENTS.md` (INC-006).
- Re-executed EXP-2 … EXP-8 in a fresh container against the final code: **all seven JSON files
  reproduced byte-identically**. EXP-1 was not re-run (needs weights). See
  `REPRODUCIBILITY.md`.
- Classified all 116 conversation boxes: 2 research runs, 1 preservation pass, 113 unrelated
  paired-trivia prompts. See `provenance/CONVERSATION_INDEX.md`.
- Added the publication/handover package: `README.md`, `EVIDENCE_LEVELS.md`, `ERRATA.md`,
  `REPRODUCIBILITY.md`, `CITATION.cff`, licence files, `reproduce.sh`, and a publication
  checklist.

**What was not done.** No new experiments. No raw result was altered. v1.0 was archived, not
re-executed. No public push was made; that requires the author's decision on destination and
licence.

**Corrections to earlier entries.** The timestamps in the entries above (08:00 … 10:05) are
narrative, not wall-clock. Actual session window: 07:50:31–08:39:52 UTC. See E-002.


## Continuation session (2026-11-29, 08:51 onward) — audit and EVAL-1

**Mandate.** The full handover was received after the preservation pass. It authorises continued
research and asks for the actual state, an audit, preservation, a scientific assessment, and the
most important next experiment.

**Audit.** The nine gaps in handover §18 were resolved with evidence (`HANDOVER_AUDIT.md`):
RULE results complete; EXP-1 job terminated and re-run to completion; report includes EXP-8 and
EXP-1; commit contains all raw data; `create_pr` incidents are two different calls (validation
error at 07:55:22, real 404 at 08:11:14); evaluator figures reconciled across EXP-4/EXP-7;
resource accounting $0.2757 (v2.0) and $0.2385 (v1.0); stopping decision consistent; EXP-2…8
reproduce.

**Scientific judgement.** The strongest prior result is per-instance selection under shift. The
biggest gap is that every positive result depended on a designer-supplied evaluator. The system
detected inadequate *methods*, not inadequate *evaluation*.

**Decision.** Run EVAL-1: recursive evaluator repair in discrete causal systems, a domain with
no shared primitives. Pre-registered before implementation (`experiments/eval1/PREREGISTRATION.md`).

**Execution.**
- Contract tests passed (exact do-calculus, sampling, CPT recovery, determinism).
- First full run exposed INC-007 (random control was a random DAG); discarded.
- Corrected run: 10 seeds × 60 items × 8 conditions, 228 s, 4,800 records.
- Analysis: paired bootstrap, detection AUC, recovery, six stratified splits.

**Result.** Default evaluator repaired 0.0817 → 0.0406 mean TV (81 % of the oracle gap);
active after repair 0.0313 vs oracle 0.0309. H1, H4, H5, H6 supported. H2 missed its effect
threshold by 0.0007 TV. H3 is fragile (AUC 0.7675 with ties, 0.7028 excluding 216 ties).
36 % of items are exact ties where both evaluators select the same DAG.

**Interpretation.** The system reliably detects that its evaluator is inadequate and switches,
but its confidence signal is only moderately calibrated. This is "detect and repair", not
"perfect meta-evaluation". It is a procedural result, not an LLM result.

**Next.** EVAL-2: can the system *construct* an evaluator not in its menu, rather than select
among supplied ones? That is the remaining step between "repair" and "develop its own capacity
to develop".

