# Experiment H — findings: autonomous stopping and revision of the stopping policy

Raw: `results/H_stopping.json`, `results/H2_mistuned.json`.

## Setup

Anytime computation with gains `a_1, a_2, …`, utility = Σa − λk, λ = 0.05,
observation noise σ = 0.02, K_MAX = 40. Oracle stops at the true optimum. Three
profile families: **exp** (geometric decay), **power** (heavy tail), **trap**
(plateau then second wind).

* **H1** fixed VOC threshold, tuned *only* on the exp family (λ and gain scale known).
* **H2** online: fits an exponential decay to observed gains, continues while the
  predicted next gain > λ.
* **H3** H2 + self-monitoring: when the normalised one-step prediction error stays
  above τ = 0.5 for 3 consecutive steps, refits across {exponential, power-law,
  linear} and switches to the best fit.

Utility as a fraction of the oracle (n = 300 per class):

| Class | H1 (fixed, tuned on A) | H2 (online exp) | H3 (self-revising) |
|---|---|---|---|
| exp | **0.998** | 0.732 | 0.958 |
| power | **0.975** | 0.826 | 0.933 |
| trap | 0.958 | 0.685 | **0.968** |

## The main result, and it is not the one I predicted

**A single fixed threshold, tuned once on one profile family, is within 2.5 % of the
oracle on a different family.** My pre-registered prediction R1 (>15 % loss under
distribution shift) was **falsified**. The VOC threshold is much more robust than I
assumed, because the marginal-gain scale is set by the same λ across families.

H2 is *worse* than H1 everywhere, and catastrophically so on power and trap: the
exponential fit predicts a next gain above λ essentially forever, so H2 computes the
full budget (mean k = 40) and pays for it. **R2 was falsified.** Fitting a model and
trusting it blindly is worse than a crude constant, because a mis-specified model
extrapolates confidently in the wrong direction.

H3 recovers most of what H2 loses (0.933–0.968) without any tuning, and beats H2 on
the non-monotone class (3.32 vs 2.35 utility; **R3 supported**). Its revision fires on
100 % of power-class instances and 52 % of trap-class instances (**R4 supported**).

So: **self-revision works, but it does not beat a well-tuned fixed rule.** It only
beats a *broken* rule.

## Follow-up: when does revision actually pay? (H-2)

The obvious objection is that H1's threshold was tuned with knowledge the agent might
not have. H-2 mis-sets H1's threshold by 10× in each direction and compares:

| Class | H3 vs 10× too-high threshold | H3 vs 10× too-low threshold |
|---|---|---|
| exp | **+46.8 %** | −0.9 % |
| power | **+31.7 %** | −1.0 % |
| trap | +6.2 % | −0.3 % |

**The benefit of revision is strongly asymmetric.** When the fixed policy stops too
*early*, revision recovers 30–47 %. When it stops too *late*, revision gains nothing —
because over-computing is cheap when λ is small relative to the gains. Prediction S1
("≥10 % in both directions") is falsified; the asymmetry is the finding.

H3 is within 6 % of the best possible fixed threshold for each class (S2 supported),
and does not beat a correctly tuned policy (S3 supported).

## Interpretation for the programme's §5

The assignment asks whether an entity can "recognise that its own stopping policy is
inadequate, develop a better one, and demonstrate that it performs better on
unfamiliar problems". My answer, for this design:

* **It can develop one that performs better than a broken one** (H3 > H2 by 12–27 %
  utility, H3 > mis-tuned H1 by up to 47 %).
* **It does not outperform a well-tuned simple rule** on unfamiliar families.
* The reason is not mysterious: the VOC criterion already encodes the right
  economics, and a threshold is a surprisingly good estimator of where marginal gain
  crosses marginal cost. Elaborate machinery mostly adds variance.

The honest framing is therefore: **the "expected marginal benefit > marginal cost"
rule is not a hypothesis about autonomy, it is the correct decision rule, and it is
robust. Demonstrating that an agent "decides when to stop" by implementing VOC does
not demonstrate autonomy; it demonstrates that VOC works.** As in Experiment A, the
simple baseline is the thing to beat, and my mechanisms did not beat it.

## What would be a real test

Make the *gain process non-stationary within a single episode* (so a fixed threshold
is provably wrong) and give the agent no λ. Then the question is whether it can
estimate λ from its own revealed preferences or from a stated objective, and revise
online. That is a genuinely harder and more interesting experiment than the one I ran.
