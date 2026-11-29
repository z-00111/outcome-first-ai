# ERRATA — corrections made during the final preservation pass

This file records every change made to the original reports after they were first written.
The original wording is quoted verbatim, the evidence is cited, and the correction is stated.
Original commits `b326a73` and `4a77df0` retain the uncorrected text, so nothing is erased from
history.

Date of review: 2026-11-29 (final preservation session, conversation `49bdc60e0cd24109a094d97f997559e2`).

---

## E-001 — The EXP-5 "100 % correct on ambiguous items" claim was placed on the wrong group

**Severity:** high — it supported a headline claim.
**Status:** corrected in `REPORT.md` §0 (summary table) and §2 (EXP-5); recorded here and in
`INCIDENTS.md` (INC-006).

**Original wording (verbatim).**

Summary table, §0:

> | "Information is insufficient" is not a property of the data | items the generator calls
> ambiguous were answered **correctly 100 %** of the time when the richer space was forced to
> answer | replicated; refutes my own initial design |

§2, EXP-5, "The failed test":

> - On items the generator's DSL labels **ambiguous**, the richer solver, forced to answer,
>   was **correct 100 %** of the time (seed 31, 70 items).
> - 45 % of DSL-ambiguous items were answered confidently by the solver.

**What the evidence actually says.**

- The 100 % figure comes from the **DEV and MID** groups, not from SHIFT. In the session event
  log (event index 316, `2026-11-29T08:19:45Z`, the pre-rewrite EXP-5 run) the `detailed_seed31`
  record is:
  - `dev.ambiguous_acc_when_answering = 1.0`
  - `mid.ambiguous_acc_when_answering = 1.0`
  - `shift.ambiguous_acc_when_answering = 0.222`
- In the committed post-rewrite JSON (`spike/runs/exp5.json`), the equivalent SHIFT metric
  `acc_on_dsl_ambig_when_forced` is **0.286** for seed 31, with a five-seed mean of **0.3072**
  (seeds 31–35: 0.286, 0.216, 0.235, 0.394, 0.405).
- The "45 %" is a five-seed mean of `dsl_ambig_but_solver_confident` (**0.444**); seed 31 is
  **0.514**. It was presented without saying it was a mean.
- Re-execution of the final code in a fresh container on 2026-11-29 reproduced `exp5.json`
  byte-for-byte (SHA-256 `98719dcb…09f97b`), including `detailed_seed31.dev = 1.0`,
  `mid = 1.0`, `shift = 0.286`.

**Correction applied.** The report now states that the 100 % result holds on DEV and MID
(seed 31, 70 items each) and **fails on SHIFT** (22.2 % in the pre-rewrite record; 28.6 % for
seed 31 under the committed metric; 30.7 % across five seeds). The summary-table row is
downgraded from "replicated" to a single-seed diagnostic with a correction note. The conceptual
paragraph is tempered: "ambiguous" is shown to be *space-relative*, but the stronger claim that
a wider space is generally right where the narrow one says "ambiguous" is **not** supported
under distribution shift.

**What was not changed.** The committed `spike/runs/exp5.json`, `spike/exp5.py`, and the
EXP-5 accuracy table (stump 0.403, parsimony 0.414, abstain 0.274, coverage 0.47) all match the
data and were left untouched.

---

## E-002 — Reported wall-clock and LOG timestamps do not match platform event time

**Severity:** medium — metadata/provenance, not a result.
**Status:** corrected in `REPORT.md` §8; explained here and in `INCIDENTS.md` (INC-006).

**Original wording (verbatim).**

`REPORT.md` §8:

> - Wall clock for the research run: ~2.5 h.

`LOG.md` runs from `## 07:50 — Setup` to `## 10:05 — Closure`, implying about 2 h 15 min.

**What the evidence actually says.**

- The v2.0 conversation (`98b170c5…`) was created at **07:50:31.908Z** and its last event is at
  **08:39:21.948Z**; the record was last updated at **08:39:52.189Z**. That is **≈49 minutes**.
- File modification times in the sandbox agree (report and log written 08:23–08:39).
- The LOG's timestamps are therefore a *narrative* clock, not wall-clock. They are internally
  consistent with the report's "~2.5 h" claim, which suggests the estimate was carried from the
  narrative rather than measured.

**Correction applied.** §8 now gives the actual session window (07:50:31–08:39:52 UTC, ≈49 min)
and states explicitly that the LOG timestamps are narrative. No experimental number changes.

---

## E-003 — "All re-run after INC-003 was fixed" is not accurate

**Severity:** medium — provenance of the committed numbers.
**Status:** corrected in `REPORT.md` §8; recorded here and in `INCIDENTS.md` (INC-006).

**Original wording (verbatim).**

`REPORT.md` §8:

> - Experiments actually executed: EXP-1 ... EXP-8 ... All re-run after INC-003 was fixed; the
>   numbers in this report are from the post-fix runs.

**What the evidence actually says.**

- The `fresh()` fix was applied to `spike/methods.py` at **08:21:09Z**.
- JSON write times recovered from the session event log:
  - `exp2.json`: 08:17:54, re-written **08:21:42** (post-fix)
  - `exp3.json`: 08:18:47 (pre-fix; no later rewrite found)
  - `exp4.json`: 08:19:22, re-written **08:21:12** (post-fix)
  - `exp5.json`: 08:19:45, re-written 08:20:02 (still pre-fix)
  - `exp6.json`: 08:20:41 (pre-fix; no later rewrite found)
  - `exp7.json`: 08:20:56 (pre-fix; no later rewrite found)
  - `exp8.json`: 08:24:08 (post-fix)
  - `exp1_qwen05b.json`: 08:38:00 (post-fix)
- So EXP-3, EXP-5, EXP-6 and EXP-7 were **not** re-run after the fix.
- However, on 2026-11-29 the final committed code was re-executed in a fresh container and
  reproduced **all seven** deterministic JSON files byte-for-byte (see `REPRODUCIBILITY.md`).
  The committed numbers are therefore consistent with the fixed code, even though some were
  first produced before the fix.

**Correction applied.** §8 now states which experiments were re-run at the time and notes that
all deterministic results were later re-executed against the final code with byte-identical
output. The claim "all re-run after the fix" was removed.

---

## E-004 — "Seven experiments" vs eight

**Severity:** low — wording.
**Status:** corrected in `REPORT.md` §0.

**Original wording (verbatim).**

> I reduced this to a measurable form and ran seven experiments.

**Correction applied.** The report now says "seven procedural experiments (EXP-2–EXP-8) plus a
neural-subject study (EXP-1)", which matches §8's list of EXP-1 through EXP-8.

---

## Not changed

- All raw JSON in `spike/runs/` (including `exp1_qwen05b.json`).
- All experiment scripts and substrates.
- `INCIDENTS.md` entries INC-001 … INC-005 (INC-006 was appended).
- The two original commits and their messages.
- The v1.0 archive (`archive/v1.0-independent-research/`), which is preserved as produced.
