"""Autonomous library extension: synthesise a repair from the observed failure signature.

Start from a deliberately impoverished library L0 = {affine, poly2}. When internal
backtesting shows the series is outside L0, inspect the *structure of the misfit*
(first/second differences, wrap-around, periodicity, growth) and CONSTRUCT candidate
families from the detected parameters. Selection among the constructed candidates is
again label-free (internal backtest + MDL). No knowledge of the generator's rule names
is used: only generic structural signatures.

What is still human-supplied: the vocabulary of structural signatures and the
constructors themselves. What is NOT supplied: which family applies, its parameters,
and the decision to expand at all.
"""
import math
from collections import Counter

from .methods import (Affine, Geometric, InterleavedAffine, Method, ModularAffine,
                      PiecewiseAffine, Poly2, Recurrence2, backtest)
from .tasks import poly_extrapolate

L0 = [Affine, Poly2]


def _diff(xs):
    return [xs[i + 1] - xs[i] for i in range(len(xs) - 1)]


def signature(terms):
    """Extract generic structural evidence from the observed terms only."""
    d1 = _diff(terms)
    d2 = _diff(d1)
    n = len(terms)
    scale = max(1.0, max(abs(t) for t in terms))
    ev = {}

    # constant increments -> affine
    ev["affine"] = 1.0 - (max(abs(x) for x in d2) / scale if d2 else 0.0)

    # period p in increments (period 2 or 3), ignoring sign flips from wrap
    for p in (2, 3):
        if len(d1) > p + 1:
            matches = sum(1.0 for i in range(len(d1) - p) if d1[i] == d1[i + p])
            ev[f"interleaved_affine(p{p})"] = matches / (len(d1) - p)

    # wrap-around: a large downward jump that is inconsistent with the rest
    big_drop = min(d1) if d1 else 0
    ev["modular_affine"] = (abs(big_drop) / scale) if big_drop < -0.15 * scale else 0.0

    # slope change: one sign/magnitude change in second differences
    if len(d2) >= 3:
        jumps = [abs(d2[i + 1] - d2[i]) for i in range(len(d2) - 1)]
        if jumps:
            k = jumps.index(max(jumps)) + 1
            monotone_ok = all(d2[i] <= 0 for i in range(k)) or all(d2[i] >= 0 for i in range(k))
            ev["piecewise_affine"] = (max(jumps) / scale) * (1.0 if monotone_ok else 0.5)

    # growth: ratios of successive non-zero increments
    rats = [abs(d1[i + 1]) / abs(d1[i]) for i in range(len(d1) - 1) if d1[i] != 0]
    if rats:
        m = sorted(rats)[len(rats) // 2]
        ev["recurrence2"] = min(1.0, abs(m - 1.0) * 2) if m > 1.3 else 0.0
        ev["geometric"] = min(1.0, abs(m - 1.0) * 2) if m > 1.3 else 0.0
    return ev


CONSTRUCTORS = {
    "affine": Affine, "poly2": Poly2, "geometric": Geometric, "modular_affine": ModularAffine,
    "piecewise_affine": PiecewiseAffine, "recurrence2": Recurrence2,
    "interleaved_affine(p2)": lambda: InterleavedAffine(2),
    "interleaved_affine(p3)": lambda: InterleavedAffine(3),
}


def propose(terms, top_k=3):
    ev = signature(terms)
    ranked = sorted(((v, k) for k, v in ev.items() if v > 0.05), reverse=True)
    names = [k for _, k in ranked[:top_k]]
    return names, ev


def solve(terms, tau=0.02, mdl_weight=0.004, use_l0=True):
    names, ev = propose(terms)
    protos = [c for c in L0] if use_l0 else []
    for nm in names:
        mk = CONSTRUCTORS.get(nm)
        if mk is not None:
            protos.append(mk)
    seen, uniq = set(), []
    for p in protos:
        inst = p()
        if inst.name in seen:
            continue
        seen.add(inst.name)
        uniq.append(p)
    cands = []
    for proto in uniq:
        proto_inst = proto()
        err = backtest(proto_inst, terms)
        m = proto_inst.fit(terms)
        if m is None:
            continue
        pred = m.predict(len(terms))
        if pred is None or not math.isfinite(pred):
            continue
        cands.append((err + mdl_weight * m.n_params, err, m.name, pred))
    cands.sort()
    best = cands[0]
    return {
        "pred": int(round(best[3])), "chosen": best[2], "backtest": best[1],
        "abstain": best[1] > tau, "proposed": names, "evidence": ev,
        "score": best[0],
    }
