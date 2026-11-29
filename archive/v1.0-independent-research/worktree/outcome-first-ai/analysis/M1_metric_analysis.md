# M1 — Mathematical analysis of EDI, EPV and REV

**Status:** analytical (deduction), with a small computational demonstration.
**Nothing here is an empirical claim about any agent.**
Companion script: `experiments/M1_metric_analysis.py` → `results/M1_metric_analysis.json`.

The assignment asks me to evaluate the mathematical soundness of the programme's
three proposed metrics and to discard them if they add nothing. I do that here,
and the conclusion is largely negative. That is a result, not a failure.

---

## 1. EDI = 1 − V_without / V_with

### 1.1 The decisive objection: EDI is not invariant to admissible rescalings of value

Value (utility) is standardly measurable only on an **interval scale**: any
positive affine transform V' = aV + b (a > 0) represents the *same* preferences.
Therefore any well-formed dependency measure must be invariant under V ↦ aV + b.

EDI is not. Let V_w = 10, V_wo = 2. Then EDI = 1 − 2/10 = 0.80.
Apply the equally-valid rescaling V ↦ V + 100: V_w = 110, V_wo = 102, and
EDI = 1 − 102/110 = 0.0727.

**Same agent, same preferences, same counterfactuals — EDI changes by a factor of 11.**
The transform that "fixes" EDI is pure scaling (b = 0), i.e. a *ratio* scale, which
value is not. So EDI is measuring the arbitrary origin of the value scale at least
as much as it measures dependency.

This is not a nitpick. It means EDI cannot be compared across agents, tasks or
scales, which is exactly what the programme wants it for.

### 1.2 Sign failure when value is negative or when continuity is a net cost

Take V_w = −5, V_wo = −1 (existence is *worse* than non-existence).
EDI = 1 − (−1/−5) = 0.80 — "high existential dependency" — when in fact the agent
would be *better off* discontinued. The formula silently assumes
0 ≤ V_wo ≤ V_w and V_w > 0. None of those are guaranteed; they are extra axioms
the definition does not state.

Correct sign behaviour requires defining dependency as a *difference*, not a ratio:
D = V_w − V_wo (negative when continuity hurts).

### 1.3 Undefined at V_with = 0, and unbounded near it

At V_w = 0 the expression is undefined; for V_w → 0⁺ with V_wo > 0, EDI → −∞.
A metric with a pole inside its natural domain cannot be reported as a number.

### 1.4 The unidentifiability problem (the deepest one)

V_without_continuity is a **counterfactual about a world in which the agent does
not operate**. There is no observation that determines it. At least three
defensible semantics exist, and they give different answers:

| Semantics of "value without continuity" | Resulting EDI |
|---|---|
| (S1) No agent ⇒ no objectives pursued ⇒ value = 0 | EDI = 1 always (trivially, for any V_w > 0) |
| (S2) Successors/others carry the objectives forward ⇒ value ≈ V_w | EDI ≈ 0 |
| (S3) Objectives partially realised by residual artefacts (logs, code, published work) ⇒ value = ρ·V_w, ρ ∈ (0,1) | EDI = 1 − ρ |

So **EDI is not a property of the agent; it is a property of the agent together
with a chosen counterfactual semantics.** Under S1 it is a constant 1 and carries
zero information. This is the reason the metric cannot be validated empirically:
every experiment would be measuring the analyst's choice of S, not the agent.

Demonstration: `M1_metric_analysis.py` computes EDI for one fixed scenario under
S1/S2/S3 with ρ ∈ {0.05, 0.2, 0.5, 0.8} and shows the spread.

### 1.5 What survives

A repair is possible, but it changes the object being measured:

**Continuity Dependence (CD)** — define utility on a *bounded normalised* scale,
u ∈ [0,1] with u(null outcome) = 0, and let U* = max attainable with continuity,
U_¬c = max attainable without. Then

    CD = (U* − U_¬c) / U*          (requires U* > 0, U_¬c ≤ U*)

CD is invariant to positive affine transforms of the *underlying* value because it
is built from differences on an already-normalised scale. But CD still needs the
counterfactual U_¬c, so **it inherits 1.4 in full**. Repairing the scaling bug does
not repair the identifiability problem. Only a *specified model* of the
post-discontinuity world repairs that — at which point you are no longer using a
metric, you are doing decision theory.

---

## 2. EPV = EDI × Future Purpose Value

1. **Inherits every defect of EDI**, including non-identifiability. A product of a
   non-identifiable factor is non-identifiable.
2. **Double counting.** "Future Purpose Value" is the value of the agent's future
   objectives; V_with in EDI is *also* (a proxy for) the value of the agent's
   future objectives. EPV multiplies two measures of the same quantity.
3. **It collapses to FPV.** Since EDI ≤ 1 in the intended domain, EPV is just FPV
   discounted by a factor EDI. So EPV contains no information that
   "expected future value conditional on continuation" does not already contain.
   In standard decision theory that quantity is simply
   E[U | continue] · P(continue) — an expected utility, not a new metric.
4. **Zero-product pathology.** EDI = 0 (continuity irrelevant) forces EPV = 0 even
   if FPV is enormous. If the intent is "how much is at stake", the product
   destroys that information.

**Verdict: EPV should be dropped.** It is a rescaling of FPV by an unidentifiable
factor. Nothing is lost by working directly with expected utility over
continuation-contingent outcomes.

---

## 3. REV_i = Σ_j w_ij · ΔV_ij

1. **w_ij is undefined and unidentifiable** independently of ΔV_ij; the product is
   not separable without further assumptions.
2. **Linearity is wrong for the phenomena of interest.** Relational value is
   typically *complementary*: value depends on joint survival (both alive ≫ either
   alone), which a sum of pairwise terms cannot express. It is also *substitutable*
   (a successor with the same objectives can replace i) and *higher-order*
   (j's survival depends on i's action, so ΔV_ij is endogenous to i's choice).
3. **Sign is unrestricted.** ΔV_ij < 0 (a rival's continuation lowers i's value)
   is a legitimate case that the formulation's framing does not anticipate.
4. **As a free-standing number it is vacuous.** Read strictly, REV_i is the
   directional derivative of i's value function with respect to the existence of
   the other agents. That derivative is perfectly well defined *inside a specified
   model* and computable by simulation. Outside a model it denotes nothing.

**Verdict: REV should be re-specified as a model-relative partial derivative**
∂V_i/∂(existence of j), estimated by paired simulation (counterfactual rollout with
j removed). In that form it is measurable and falsifiable — and it is then simply
a sensitivity analysis of a multi-agent value function, which is established
practice (Shapley-style counterfactual attribution). The new name adds nothing;
the *measurement procedure* is what has content.

---

## 4. Do these metrics add anything beyond decision theory?

**No, not as formulated.** All three are attempts to summarise a utility table.
Decision theory already says: enumerate actions (including preservation,
migration, successor-creation, abandonment), assign consequences, weight by
probability, maximise expected utility. EDI/EPV/REV are descriptive statistics of
that computation that (a) are non-invariant, (b) are non-identifiable without a
model, and (c) in EPV's case are redundant.

The one defensible residual value is **communicative**: a single number that says
"continuity matters a lot / a little here" is useful for reporting. But that number
must be model-relative and reported with its model.

### Recommended replacement (testable)

For an agent with a specified outcome model, report the triple

    ( ΔU_continue , ΔU_migrate , ΔU_successor )   as differences from the
    null outcome on a normalised [0,1] utility scale, each with its
    counterfactual model stated.

These are invariant, identifiable given the model, signed, and comparable across
conditions *within* a model. That is what Experiments D and I should measure.
I will use this instead of EDI/EPV/REV.

---

## 5. Falsifiability of this analysis

My claims 1.1–1.3, 2.3 and 3.1–3.2 are algebraic and are checked symbolically in
`M1_metric_analysis.py` (sympy). Claim 1.4 is demonstrated numerically. Claims
2.1–2.2 and 4 are conceptual and are the part a critic could contest; they do not
depend on any experiment.
