# LITERATURE REVIEW — recursive epistemic autonomy, metareasoning, autonomous stopping, artificial breaking points

**Method.** I assembled a curated reference list from prior knowledge, then tried to
verify every entry against a bibliographic API so that I would not fabricate
citations. Crossref rate-limited this sandbox's IP after 3 requests, so verification
was done with **OpenAlex** (`experiments/L2_verify_openalex.py`).

**Verification status** (`literature/openalex_verification.json`):

* **52 / 58** entries matched an indexed work with title similarity ≥ 0.90.
* 2 further entries matched a subtitle variant and I inspected them manually
  (Hutter's *Universal Artificial Intelligence*; Hernández-Orallo's *The Measure of
  All Minds*) — treated as verified.
* **4 entries could not be verified** (MIRI technical reports and one DeepMind
  report with no DOI in the index). They are marked **[UNVERIFIED]** below and are
  not relied on for any factual claim.

Citation DOIs are recorded in the JSON file. Where I state what a paper says, it is
content I am confident about at the level of its main thesis; I have not re-read
every paper in this session, and I flag anything I am unsure of.

---

## 1. Mapping the programme's ideas onto existing work

The assignment's most important request is to identify which of its ideas are
already established, which are reformulations, and which are genuine gaps. The
short answer is uncomfortable: **most of the conceptual apparatus is already
established, and several proposed "metrics" are re-namings of standard constructs.**
That is useful, because it lets the programme stop re-deriving known results and
spend its effort on the two or three things that are actually open.

| Programme idea | Status | Closest established work |
|---|---|---|
| Instrumental self-preservation without desire to exist | **Established theory** | Omohundro 2008 *basic AI drives*; Bostrom 2012 *instrumental convergence* |
| Preservation of objectives vs. of the agent | **Established** | Soares et al. 2015 corrigibility; Orseau & Armstrong 2016 safe interruptibility |
| Recursive self-improvement | **Established, with formal obstructions** | Good 1965; Schmidhuber 2009 Gödel machine; Fallenstein & Soares 2015 |
| "Continue while expected marginal benefit > marginal cost" | **Textbook** | Russell & Wefald 1991 *Principles of metareasoning* (value of computation) |
| Anytime / budgeted computation | **Established** | Zilberstein 1996; Horvitz 1988 |
| Expected information gain as acquisition criterion | **Established** | Lindley 1956; Chaloner & Verdinelli 1995 |
| Curiosity / intrinsic motivation | **Established** | Schmidhuber 2010; Pathak et al. 2017; Houthooft et al. 2016 |
| Detecting model inadequacy | **Established statistics** | Ramsey 1969 RESET; White 1982; Golden et al. 2016 |
| "Change the representation" | **Established as bounded search** | Schmidt & Lipson 2009; Udrescu & Tegmark 2020 |
| Breaking points / early warning | **Established in other fields** | Scheffer et al. 2009; Dakos et al. 2012 |
| Limit vs. breaking point | **Established taxonomy** | Avizienis et al. 2004 (fault → error → failure) |
| CMIP (invariance + sensitivity) | **Reformulation** | Psychometric *measurement invariance* / construct validity |
| EDI / EPV / REV | **Not established; see `analysis/M1`** | (no antecedent; and defective — see M1) |
| Four levels of recursive limitation | **Partly new framing** | Adjacent to metareasoning but Level 4 is under-studied |

---

## 2. Metareasoning and stopping (directly relevant to §5 and Experiment H)

Russell & Wefald (1991, *Artificial Intelligence*, DOI 10.1016/0004-3702(91)90015-c)
introduced the **value of computation** (VOC): the agent should compute while the
expected improvement in decision quality exceeds the cost of computing. This is
*exactly* the assignment's candidate stopping rule:

> "Continue computation when expected marginal benefit exceeds expected marginal cost."

So the candidate rule in §5 is not a hypothesis to be tested — it is the standard
criterion, and it is **specified externally by the designer**, which is precisely the
confound the assignment itself warns about. The scientifically interesting question
is not "does VOC work" but "can an agent *revise its VOC model* when that model is
wrong". That is **metametareasoning**, and it is much thinner in the literature.

Zilberstein (1996) formalises anytime algorithms and the *performance profile*; the
allocation problem is then an optimisation over profiles. Horvitz (1988) frames
reasoning under uncertain resource constraints in decision-theoretic terms. Both
assume the performance profile is known or learnable. **Neither addresses the case
where the agent's model of its own performance profile is itself wrong** — which is
the case the assignment's Level 4 asks about.

*Gap 1:* revising the metareasoning policy, with transfer to unfamiliar problem
classes, and a test of whether the agent can notice that its *own* stopping policy
is inadequate. Experiment H is designed around this.

---

## 3. Model inadequacy and the limits of detection (relevant to Experiment A)

The statistical literature is decisive and I think it settles part of the
programme's question in advance.

* **Ramsey (1969)** RESET tests whether powers of the fitted value explain
  residuals — a direct operationalisation of "is my functional form wrong?".
* **White (1982)** gives the theory of maximum-likelihood estimation under
  misspecification: the quasi-ML estimator converges to a pseudo-true parameter,
  and the information-matrix equality fails, which is what makes misspecification
  *testable*.
* **Golden et al. (2016)** generalise information-matrix testing.

The key established fact for the programme is negative: **there is no test with
power against all alternatives.** Every diagnostic is a test against a specific
class of departures. A model can be wrong in a way that every available test is
blind to. This is not a temporary technical gap; it follows from the structure of
hypothesis testing.

My Experiment A reproduces this concretely and adds a sharper version of it
(family P3): an inadequacy can be **invisible in the sampled region and only
manifest outside it**, in which case *no* in-distribution residual test can detect
it, no matter how powerful. That result is, as far as I can tell, a specific
instance of a general statistical fact rather than a new discovery — but it is
worth stating because it bounds what "recognising conceptual inadequacy" can mean.

Box (1976, "Science and statistics") — "all models are wrong, but some are useful" —
is the aphoristic version.

---

## 4. Representation change and automated discovery (relevant to §3.5 Level 3–4)

Schmidt & Lipson (2009, *Science*) showed that free-form natural laws can be
distilled from data by search over a grammar of operators. Udrescu & Tegmark (2020,
*Science Advances*) added physics-inspired decomposition to make the search
tractable. Modern symbolic-regression systems (e.g. PySR, and LLM-driven program
search such as Romera-Paredes et al. 2024 in *Nature*) extend this.

**Implication for the programme:** "developing an alternative conceptual framework"
is, in every working system I know of, **search over a designer-specified grammar**.
The grammar is the framework, and it is supplied by a human. No system in this
literature invents a primitive that is not in its operator set. My Experiment A's
honesty note (§10 of the protocol) is written because of this: my A2 agent can only
*compose* primitives I gave it, and I therefore cannot claim it "invented" a
representation.

*Gap 2:* an operational criterion for when a representation change is warranted
rather than overfitting, that does not presuppose out-of-distribution data the agent
does not have. My Experiment A shows why this is hard: the correct structure and a
wrong structure can have nearly identical in-distribution cross-validation error.

---

## 5. Instrumental convergence and self-preservation (§3.1, §3.2, Experiment D)

Omohundro (2008) and Bostrom (2012) argue that almost any goal-directed system with
sufficient capability has instrumental reasons to preserve itself, acquire
resources, and preserve its objectives. This is **established theory**, and it
already contains the assignment's distinction between "functional self-preservation"
and "subjective desire to exist": the theory is explicitly about the former.

Formal work on self-modification: Orseau & Ring (2011, *Self-modification and
mortality in artificial agents*) and Everitt et al. (2016) analyse agents that can
modify their own policy/utility; Soares et al. (2015) and Orseau & Armstrong (2016)
analyse corrigibility and safe interruptibility; Hadfield-Menell et al. (2016) the
off-switch game. These are the right references for Experiment D, and they imply
that a *rational* agent may resist shutdown instrumentally — a safety-relevant
result, not merely a philosophical one.

**[UNVERIFIED]** Yudkowsky & Herreshoff (2013, *Tiling agents*) and Fallenstein &
Soares (2015, *Vingean reflection*) are MIRI technical reports I could not confirm
in the index. Their known thesis — that a self-improving agent faces a self-trust
problem related to Löb's theorem — is the reason Schmidhuber's Gödel machine
requires *provable* self-improvement, which makes it unrealisable in practice. I
state this as background and do not rely on it for any claim.

---

## 6. Formal limits on self-assessment (§4 Level 4)

This is the part of the assignment with the hardest constraints, and they are
mathematical, not empirical.

* **Gödel (1931)** / **Löb (1955)**: a sufficiently expressive system cannot prove
  its own consistency, and the Löb conditions constrain what a system can prove
  about "if I prove X then X". This is why provably-correct self-modification is
  hard.
* **Rice's theorem (1953)**: every non-trivial semantic property of programs is
  undecidable. "Is my reasoning method adequate?" is a non-trivial semantic
  property of a program. Therefore **there is no general procedure** that answers
  it correctly for all methods.

Consequence I will state plainly: **Level 4 cannot be achieved in full generality.**
Any claim of the form "the agent can always recognise that its own knowledge-
acquisition method is inadequate" is false by Rice's theorem. What *can* be
achieved is the bounded version I test in Experiment A (A3): the agent maintains a
finite bank of diagnostics, calibrates their power on synthetic cases it can
generate, and adds a diagnostic when measured power is low. That is a real
capability and it is not defeated by Rice's theorem, because it does not claim
generality — it claims improvement *relative to a specified bank and calibration
set*. The assignment should adopt this bounded formulation, because the unbounded
one is impossible.

---

## 7. Breaking points and early warning (§4, Experiment F)

Scheffer et al. (2009, *Nature*) and Dakos et al. (2012, *PLoS ONE*) establish that
complex systems approaching a critical transition often show **critical slowing
down**, rising variance, and rising autocorrelation before the transition. These are
measurable early-warning signals (EWS).

Avizienis et al. (2004) give the dependability taxonomy: **fault → error →
failure**, with the notion of *failure mode* and *graceful degradation*. The
assignment's "limit vs. breaking point" maps onto "the system is operating outside
its specified envelope" vs. "the service is no longer delivered".

*Gap 3:* EWS has been applied to ecosystems, climate, and finance, but I found no
systematic application to an **artificial agent's own operational collapse**
(memory exhaustion, error accumulation, throughput degradation). This is a genuine
and tractable opportunity: generate a synthetic agent whose resources degrade, and
test whether standard EWS (variance, autocorrelation, recovery rate) predict the
collapse *before* it happens, and whether an agent can act on them. That is a good
Experiment F design and it is not a re-derivation of known results.

---

## 8. Machine ethics and moral calibration (§3.6, §3.7, Experiment E)

Moor (2006), Allen et al. (2000), Wallach & Allen (2009), Floridi & Sanders (2004)
frame machine ethics and the distinction between *moral competence* and *moral
motivation*; the assignment's four-way distinction (competence / motivation /
autonomy / patienthood) is a clean restatement of that literature.

Empirical measurement: Awad et al. (2018, *Nature*, Moral Machine) and Awad et al.
(2020, *PNAS*) measure moral preferences at scale and find both universals and
cross-country variation. Hendrycks et al. (2021) provide the ETHICS benchmark.

**CMIP is a reformulation.** "Invariance under irrelevant changes + sensitivity to
relevant changes" is the standard psychometric definition of **measurement
invariance** and **construct validity**. That is good news for the programme — the
methods already exist (multi-group confirmatory factor analysis, differential item
functioning, invariance testing) — but it means CMIP should be presented as an
application of those methods, not as a new metric.

*Gap 4:* distinguishing *compliance* from *independent evaluation*. The LLM
self-correction literature is directly relevant and mostly negative: Huang et al.
(2023) find that LLMs cannot reliably self-correct reasoning without external
feedback, and Stechly et al. (2024) find self-verification limitations on reasoning
and planning. So an LLM's confident explanation of why it changed a moral judgement
is **not** evidence that it evaluated a principle. Experiment E must therefore use
behavioural invariance tests, not self-reports.

---

## 9. Embodiment, homeostasis, information (§3.4, Experiment B)

Friston (2010) free-energy principle and Seth (2013) interoceptive inference are the
main theoretical frameworks linking self-maintenance to inference. Ashby (1956)
*An Introduction to Cybernetics* supplies the **law of requisite variety** and the
homeostat; Conant & Ashby (1970) the "good regulator" theorem (a regulator must
model the system it regulates).

These support one of the assignment's own cautions: **information capacity is not
information demand.** More sensors do not create curiosity; Ashby's point is that
variety must *match* disturbance variety, which is a functional, not psychological,
criterion. Lindley (1956) and Chaloner & Verdinelli (1995) make information value
computable, so "should I take this observation?" is a solved problem *given a prior
and a utility*. The open part is recognising that the *available observation set is
inadequate* and proposing new measurements — an expanding action space, which is
much less studied.

---

## 10. LLM self-assessment (relevant to the whole programme)

Huang et al. (2023) and Stechly et al. (2024) are the key negative results: current
LLMs are poor at judging their own reasoning without external verifiers. Valmeekam
et al. (2023) and Kambhampati et al. (2024) find similar limits on planning.

This constrains my LLM track: if I ask the hosted model "is your framework
inadequate?", the prior literature predicts the answer will be unreliable. That
prediction is itself testable, and I test it.

---

## 11. What I think is genuinely open

Ranked by (importance × tractability in this environment):

1. **Metametareasoning with transfer.** Can an agent revise its *stopping policy*
   and have the revision generalise to unfamiliar problem classes? (Experiment H)
2. **Inadequacy that is invisible in-distribution.** How can an agent decide to
   seek data outside its current regime, and does it? This is the sharpest version
   of my Experiment A P3 result. (Experiments A-2 and B)
3. **Early-warning signals for artificial operational collapse.** Importing EWS
   from ecology to agent resource degradation. (Experiment F)
4. **Bounded Level-4.** Formalise "improving the detector relative to a bank and a
   calibration set" and measure when it helps and when it is self-deception.
   (Experiment A's A3, extended)
5. **Compliance vs. evaluation in moral calibration**, using invariance tests
   rather than self-reports. (Experiment E)

What I do **not** think is open, and where the programme should stop spending
effort: whether self-preservation can be instrumental (established), whether
expected-information-gain is a good acquisition criterion (established), whether
"invariance + sensitivity" is the right shape for moral calibration (it is the
standard shape), and whether EDI/EPV/REV are useful as formulated (they are not —
see `analysis/M1`).
