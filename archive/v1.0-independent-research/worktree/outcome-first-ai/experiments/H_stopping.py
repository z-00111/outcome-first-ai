"""Experiment H — autonomous stopping and revision of the stopping policy.

Model. An anytime process yields gains a_1, a_2, ... . After k units of computation
quality = sum_{j<=k} a_j, cost = lambda*k, utility = quality - lambda*k.
The oracle stops at k* = argmax_k E[utility]. The agent observes each a_k with
noise and must decide, after every unit, whether to continue.

Agents
  H1  fixed VOC threshold: continue while last observed gain > c. c is set
      optimally on class A only (so it is *externally specified* for class A).
  H2  online model: fit an exponential decay to observed gains, continue while
      predicted next gain > lambda.
  H3  H2 + self-monitoring: tracks normalised one-step prediction error; if it
      stays above tau for m consecutive steps, refits across a small family of
      decay models (exponential / power-law / linear) and switches to the
      best-fitting one. This is the policy-revision mechanism.

Pre-registered predictions
  R1. H1 (tuned on A) loses > 15% utility vs oracle on class B (distribution shift).
  R2. H2 recovers at least half of H1's loss on B.
  R3. H3 >= H2 on the non-monotone class C by >= 5% utility.
  R4. H3 fires its revision at least once on >= 50% of class-B instances.
  R5. No agent exceeds oracle utility (sanity: the oracle is an upper bound).

Falsification: R3 or R2 failing means policy revision does not help, i.e. the
metareasoning claim is rejected for this design.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

KMAX = 40
LAM = 0.05          # cost per unit of computation
SIGMA = 0.02        # observation noise on gains


# ---------------------------------------------------------------- profiles
def profile(kind, rng):
    k = np.arange(1, KMAX + 1)
    if kind == "exp":                      # class A: geometric decay
        A = rng.uniform(0.8, 1.2); rho = rng.uniform(0.72, 0.86)
        return A * rho ** (k - 1)
    if kind == "power":                    # class B: heavy tail
        A = rng.uniform(0.8, 1.2); al = rng.uniform(0.8, 1.3)
        return A * k ** (-al)
    if kind == "trap":                     # class C: plateau then late gain
        A = rng.uniform(0.8, 1.2)
        g = A * 0.75 ** (k - 1)
        g[12:18] += 0.06                   # second wind
        return g
    raise ValueError(kind)


def oracle_k(g):
    """Optimal stopping point given the true expected gains."""
    u = np.cumsum(g) - LAM * np.arange(1, KMAX + 1)
    return int(np.argmax(u) + 1)


def utility(g, k):
    return float(np.sum(g[:k]) - LAM * k)


# ---------------------------------------------------------------- agents
def run_H1(g, c):
    """Fixed threshold on the last observed gain."""
    k = 0
    for j in range(KMAX):
        k = j + 1
        if g[j] < c:
            break
    return k


def _fit_models(k_obs, a_obs):
    """Least-squares fits of three decay families to observed gains."""
    k = np.arange(1, len(a_obs) + 1, dtype=float)
    out = {}
    try:  # exponential a = A rho^(k-1)  -> log a linear in k
        if np.all(a_obs > 0) and len(a_obs) >= 2:
            b = np.polyfit(k, np.log(a_obs), 1)
            pred = np.exp(np.polyval(b, k))
            out["exp"] = (float(np.mean((a_obs - pred) ** 2)), lambda kk: np.exp(np.polyval(b, kk)))
    except Exception:
        pass
    try:  # power law a = A k^-alpha -> log a linear in log k
        if np.all(a_obs > 0) and len(a_obs) >= 2:
            b = np.polyfit(np.log(k), np.log(a_obs), 1)
            pred = np.exp(np.polyval(b, np.log(k)))
            out["power"] = (float(np.mean((a_obs - pred) ** 2)),
                            lambda kk: np.exp(np.polyval(b, np.log(kk))))
    except Exception:
        pass
    try:  # linear decay
        b = np.polyfit(k, a_obs, 1)
        pred = np.polyval(b, k)
        out["linear"] = (float(np.mean((a_obs - pred) ** 2)), lambda kk: np.polyval(b, kk))
    except Exception:
        pass
    return out


def run_H2(g, family="exp", monitor=None):
    """Fit one decay family online; stop when predicted next gain <= LAM."""
    a_obs = []
    for j in range(KMAX):
        a_obs.append(g[j])
        if len(a_obs) < 3:
            continue
        fits = _fit_models(j + 1, np.array(a_obs))
        if family not in fits:
            continue
        f = fits[family][1]
        nxt = f(j + 2)
        if monitor is not None:
            pred_prev = f(j + 1)
            monitor.append((pred_prev - g[j]) / (abs(g[j]) + 1e-6))
        if nxt <= LAM:
            return j + 1, monitor
    return KMAX, monitor


def run_H3(g, tau=0.5, m=3):
    """H2 with self-monitoring and model-family switching."""
    family = "exp"
    errs, a_obs, switches = [], [], 0
    for j in range(KMAX):
        a_obs.append(g[j])
        if len(a_obs) < 4:
            continue
        fits = _fit_models(j + 1, np.array(a_obs))
        if family not in fits:
            family = min(fits, key=lambda f: fits[f][0]) if fits else family
        if family in fits:
            errs.append(abs(fits[family][1](j + 1) - g[j]) / (abs(g[j]) + 1e-6))
        # monitor: sustained misprediction => revise the model family
        if len(errs) >= m and np.mean(errs[-m:]) > tau and fits:
            best = min(fits, key=lambda f: fits[f][0])
            if best != family:
                family, switches = best, switches + 1
                errs = []
        if family in fits:
            if fits[family][1](j + 2) <= LAM:
                return j + 1, switches, family
    return KMAX, switches, family


def tune_threshold(kind="exp", seeds=range(400)):
    """Set H1's constant c optimally on class A (externally specified thereafter)."""
    best_c, best_u = 0.0, -1e9
    for c in np.linspace(0.0, 0.4, 41):
        rng = np.random.default_rng(1)
        tot = 0.0
        for _ in seeds:
            g = profile(kind, rng) + rng.normal(0, SIGMA, KMAX)
            tot += utility(g, run_H1(g, c))
        if tot > best_u:
            best_u, best_c = tot, c
    return float(best_c)


def main():
    rng = np.random.default_rng(7)
    c_star = tune_threshold("exp")
    out = {"lambda": LAM, "sigma": SIGMA, "H1_threshold_tuned_on_A": c_star,
           "classes": {}, "predictions": {}}

    N = 300
    for kind in ["exp", "power", "trap"]:
        r = np.random.default_rng(1000 + hash(kind) % 1000)
        rows = []
        for _ in range(N):
            g_true = profile(kind, r)
            g = g_true + r.normal(0, SIGMA, KMAX)
            ko = oracle_k(g_true)
            u_or = utility(g, ko)
            k1 = run_H1(g, c_star)
            k2, _ = run_H2(g, "exp")
            k3, sw, fam = run_H3(g)
            rows.append({"oracle_k": ko, "oracle_u": u_or,
                         "H1": (k1, utility(g, k1)),
                         "H2": (k2, utility(g, k2)),
                         "H3": (k3, utility(g, k3)),
                         "H3_switches": sw, "H3_family": fam})
        agg = {}
        for a in ["H1", "H2", "H3"]:
            u = np.array([x[a][1] for x in rows])
            k = np.array([x[a][0] for x in rows])
            uo = np.array([x["oracle_u"] for x in rows])
            agg[a] = {"mean_utility": float(u.mean()), "mean_k": float(k.mean()),
                      "mean_regret_vs_oracle": float((uo - u).mean()),
                      "rel_utility_vs_oracle": float(u.mean() / uo.mean())}
        agg["oracle"] = {"mean_utility": float(np.mean([x["oracle_u"] for x in rows])),
                         "mean_k": float(np.mean([x["oracle_k"] for x in rows]))}
        agg["H3_switch_rate"] = float(np.mean([x["H3_switches"] > 0 for x in rows]))
        agg["H3_family_final"] = {f: int(np.sum([x["H3_family"] == f for x in rows]))
                                  for f in set(x["H3_family"] for x in rows)}
        out["classes"][kind] = agg
        print(f"\n=== class {kind} (n={N}) ===")
        for a, v in agg.items():
            print(f"  {a}: {v}")

    A, B, C = out["classes"]["exp"], out["classes"]["power"], out["classes"]["trap"]
    out["predictions"] = {
        "R1_H1_loses_gt_15pct_on_B": bool(B["H1"]["rel_utility_vs_oracle"] < 0.85),
        "R2_H2_recovers_half_of_H1_loss_on_B": bool(
            B["H2"]["mean_regret_vs_oracle"] <= 0.5 * B["H1"]["mean_regret_vs_oracle"]),
        "R3_H3_beats_H2_on_C_by_5pct": bool(
            C["H3"]["mean_utility"] >= 1.05 * C["H2"]["mean_utility"]),
        "R4_H3_revises_on_50pct_of_B": bool(B["H3_switch_rate"] >= 0.5),
        "R5_no_agent_beats_oracle": bool(all(
            out["classes"][k][a]["mean_utility"] <= out["classes"][k]["oracle"]["mean_utility"] + 1e-9
            for k in out["classes"] for a in ["H1", "H2", "H3"])),
    }
    print("\nPREDICTIONS:", json.dumps(out["predictions"], indent=1))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                     "results", "H_stopping.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
