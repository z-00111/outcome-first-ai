"""Fitting, evaluation and selection for EVAL-1.

The system sees only data. Ground truth is used by the runner for scoring, never here.
"""

import itertools
import math

from .scm import ALL_DAGS, NV, NVAL, n_edges, topo_order

DAGS = ALL_DAGS


def fit(dag, obs, ints, alpha=1.0):
    """Maximum-likelihood CPTs with Laplace smoothing.

    `ints` is a list of (v, val, samples). For an interventional sample, the
    intervened node's mechanism is overridden, so its counts are not updated.
    """
    counts = []
    for i in range(NV):
        ps = sorted(dag[i])
        table = {}
        for cfg in itertools.product(range(NVAL), repeat=len(ps)):
            table[cfg] = [alpha] * NVAL
        counts.append(table)
    for x in obs:
        for i in range(NV):
            ps = sorted(dag[i])
            counts[i][tuple(x[p] for p in ps)][x[i]] += 1
    for (v, _val, samples) in ints:
        for x in samples:
            for i in range(NV):
                if i == v:
                    continue
                ps = sorted(dag[i])
                counts[i][tuple(x[p] for p in ps)][x[i]] += 1
    cpt = []
    for i in range(NV):
        table = {}
        for cfg, c in counts[i].items():
            s = sum(c)
            table[cfg] = tuple(q / s for q in c)
        cpt.append(table)
    return tuple(cpt)


def predict(cpt, dag, v, val, t):
    """P(t | do(v=val)) under the truncated factorisation."""
    others = [i for i in range(NV) if i != v]
    probs = [0.0] * NVAL
    for assign in itertools.product(range(NVAL), repeat=len(others)):
        x = [None] * NV
        x[v] = val
        for i, a in zip(others, assign):
            x[i] = a
        p = 1.0
        for i in range(NV):
            if i == v:
                continue
            ps = sorted(dag[i])
            p *= cpt[i][tuple(x[q] for q in ps)][x[i]]
        probs[x[t]] += p
    total = sum(probs)
    if total <= 0:
        return (1.0 / NVAL,) * NVAL
    return tuple(p / total for p in probs)


def loglik_obs(cpt, dag, data):
    total = 0.0
    for x in data:
        p = 1.0
        for i in range(NV):
            ps = sorted(dag[i])
            p *= cpt[i][tuple(x[q] for q in ps)][x[i]]
        total += math.log(max(p, 1e-12))
    return total / len(data)


def loglik_int(cpt, dag, v, samples):
    total = 0.0
    for x in samples:
        p = 1.0
        for i in range(NV):
            if i == v:
                continue
            ps = sorted(dag[i])
            p *= cpt[i][tuple(x[q] for q in ps)][x[i]]
        total += math.log(max(p, 1e-12))
    return total / len(samples)


def scores_obs(obs_fit, obs_score):
    out = []
    for dag in DAGS:
        cpt = fit(dag, obs_fit, [])
        out.append(loglik_obs(cpt, dag, obs_score))
    return out


def scores_int(obs_fit, ints_fit, ints_score):
    out = []
    for dag in DAGS:
        cpt = fit(dag, obs_fit, ints_fit)
        s = sum(loglik_int(cpt, dag, v, samp) for (v, _val, samp) in ints_score)
        out.append(s / len(ints_score))
    return out


def rank_norm(scores):
    order = sorted(range(len(scores)), key=lambda i: (scores[i], i))
    ranks = [0.0] * len(scores)
    denom = max(1, len(scores) - 1)
    for r, i in enumerate(order):
        ranks[i] = r / denom
    return ranks


def select(scores):
    """Max score; ties go to fewer edges, then lower DAG index."""
    best = None
    for i, dag in enumerate(DAGS):
        key = (scores[i], -n_edges(dag), -i)
        if best is None or key > best[0]:
            best = (key, i)
    return best[1]


def _split(ints, key):
    return [(e["v"], e["val"], e[key]) for e in ints]


def predict_with(obs_fit, obs_score, ints, evaluator, target, true_dag=None, rng=None):
    """Select a DAG with `evaluator`, fit on all given data, predict the target."""
    tv, tval, tt = target
    ints_fit = _split(ints, "fit")
    ints_score = _split(ints, "score")

    s_obs = scores_obs(obs_fit, obs_score)
    s_int = scores_int(obs_fit, ints_fit, ints_score)
    s_hyb = [0.5 * a + 0.5 * b for a, b in zip(rank_norm(s_obs), rank_norm(s_int))]

    if evaluator == "obs":
        d = select(s_obs)
        cpt = fit(DAGS[d], obs_fit, ints_fit)
    elif evaluator == "int":
        d = select(s_int)
        cpt = fit(DAGS[d], obs_fit, ints_fit)
    elif evaluator == "hybrid":
        d = select(s_hyb)
        cpt = fit(DAGS[d], obs_fit, ints_fit)
    elif evaluator == "random":
        d = rng.randrange(len(DAGS))
        cpt = fit(DAGS[d], obs_fit, ints_fit)
    elif evaluator == "oracle":
        d = DAGS.index(true_dag)
        cpt = fit(DAGS[d], obs_fit, ints_fit)
    else:
        raise ValueError(evaluator)

    return predict(cpt, DAGS[d], tv, tval, tt), d, {"obs": s_obs, "int": s_int, "hybrid": s_hyb}


def meta_loio(obs_fit, obs_score, ints, s_obs=None):
    """Leave-one-intervention-out validation of the three evaluators.

    Returns (best_name, {name: loio_score}).
    """
    ints_fit = _split(ints, "fit")
    ints_score = _split(ints, "score")
    if s_obs is None:
        s_obs = scores_obs(obs_fit, obs_score)
    r_obs = rank_norm(s_obs)
    acc = {"obs": 0.0, "int": 0.0, "hybrid": 0.0}

    for j in range(len(ints_fit)):
        inf = [e for k, e in enumerate(ints_fit) if k != j]
        sc = [ints_score[j]]
        s_int = scores_int(obs_fit, inf, sc)
        s_hyb = [0.5 * a + 0.5 * b for a, b in zip(r_obs, rank_norm(s_int))]
        v, _val, samples = ints_score[j]
        for name, s in (("obs", s_obs), ("int", s_int), ("hybrid", s_hyb)):
            d = select(s)
            cpt = fit(DAGS[d], obs_fit, inf)
            acc[name] += loglik_int(cpt, DAGS[d], v, samples)

    loio = {k: v / len(ints_fit) for k, v in acc.items()}
    order = ("obs", "int", "hybrid")
    best = max(order, key=lambda k: (loio[k], -order.index(k)))
    return best, loio


def js_divergence(p, q):
    m = [(p[i] + q[i]) / 2.0 for i in range(NVAL)]

    def kl(a, b):
        return sum(a[i] * math.log2(a[i] / b[i]) for i in range(NVAL) if a[i] > 0)

    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def active_choose(obs_fit, ints_so_far, used, rng, k=5):
    """Choose the (variable, value) whose predicted effects most divide the top models."""
    ints_fit = [(e["v"], e["val"], e["fit"]) for e in ints_so_far]
    if ints_fit:
        s = scores_int(obs_fit, ints_fit, ints_fit)
    else:
        s = scores_obs(obs_fit, obs_fit)
    ranked = sorted(range(len(DAGS)), key=lambda i: (-s[i], n_edges(DAGS[i]), i))[:k]
    cpts = [(DAGS[d], fit(DAGS[d], obs_fit, ints_fit)) for d in ranked]

    candidates = [(v, val) for v in range(NV) for val in range(NVAL) if (v, val) not in used]
    best, best_score = None, -1.0
    for (v, val) in candidates:
        total, count = 0.0, 0
        for t in range(NV):
            if t == v:
                continue
            preds = [predict(cpt, dag, v, val, t) for (dag, cpt) in cpts]
            for a in range(len(preds)):
                for b in range(a + 1, len(preds)):
                    total += js_divergence(preds[a], preds[b])
                    count += 1
        score = total / max(1, count)
        if score > best_score + 1e-12:
            best, best_score = (v, val), score
        elif abs(score - best_score) <= 1e-12 and rng.random() < 0.5:
            best = (v, val)
    return best
