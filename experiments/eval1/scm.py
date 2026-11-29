"""Discrete structural causal models over three observed variables.

Variables take values {0,1,2}. A DAG plus conditional probability tables (CPTs)
defines the model. Interventional distributions are computed exactly by enumeration
under the truncated factorisation, so ground truth never depends on sampling noise.
"""

import itertools
import math
import random

NV = 3
NVAL = 3

# All directed edges between distinct nodes.
_EDGES = [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)]


def _parents_from_mask(mask):
    parents = [set() for _ in range(NV)]
    for bit, (a, b) in enumerate(_EDGES):
        if (mask >> bit) & 1:
            parents[b].add(a)
    return tuple(frozenset(p) for p in parents)


def _acyclic(parents):
    indeg = [len(parents[i]) for i in range(NV)]
    children = [[] for _ in range(NV)]
    for i in range(NV):
        for p in parents[i]:
            children[p].append(i)
    stack = [i for i in range(NV) if indeg[i] == 0]
    seen = 0
    while stack:
        i = stack.pop()
        seen += 1
        for c in children[i]:
            indeg[c] -= 1
            if indeg[c] == 0:
                stack.append(c)
    return seen == NV


ALL_DAGS = tuple(
    _parents_from_mask(mask)
    for mask in range(1 << len(_EDGES))
    if _acyclic(_parents_from_mask(mask))
)


def topo_order(dag):
    indeg = [len(dag[i]) for i in range(NV)]
    children = [[] for _ in range(NV)]
    for i in range(NV):
        for p in dag[i]:
            children[p].append(i)
    order = []
    stack = sorted(i for i in range(NV) if indeg[i] == 0)
    while stack:
        i = stack.pop(0)
        order.append(i)
        for c in children[i]:
            indeg[c] -= 1
            if indeg[c] == 0:
                stack.append(c)
        stack.sort()
    if len(order) != NV:
        raise ValueError("cycle")
    return order


def n_edges(dag):
    return sum(len(p) for p in dag)


def has_collider(dag):
    return any(len(p) >= 2 for p in dag)


def descendants(dag, node):
    children = [[] for _ in range(NV)]
    for i in range(NV):
        for p in dag[i]:
            children[p].append(i)
    out, stack = set(), list(children[node])
    while stack:
        i = stack.pop()
        if i in out:
            continue
        out.add(i)
        stack.extend(children[i])
    return out


def random_scm(rng):
    while True:
        dag = ALL_DAGS[rng.randrange(len(ALL_DAGS))]
        if n_edges(dag) > 0:
            break
    cpt = []
    for i in range(NV):
        ps = sorted(dag[i])
        table = {}
        for cfg in itertools.product(range(NVAL), repeat=len(ps)):
            weights = [rng.gammavariate(0.8, 1.0) for _ in range(NVAL)]
            total = sum(weights)
            # Floor at 5 % so every parent configuration is observable in finite
            # samples; without this, a near-deterministic row can be unidentifiable.
            table[cfg] = tuple(0.85 * w / total + 0.15 / NVAL for w in weights)
        cpt.append(table)
    return dag, tuple(cpt)


def _choice(rng, probs):
    r = rng.random()
    acc = 0.0
    for i, p in enumerate(probs):
        acc += p
        if r <= acc:
            return i
    return len(probs) - 1


def sample(scm, n, rng, do=None):
    dag, cpt = scm
    order = topo_order(dag)
    out = []
    for _ in range(n):
        x = [None] * NV
        for i in order:
            if do is not None and i in do:
                x[i] = do[i]
                continue
            ps = sorted(dag[i])
            cfg = tuple(x[p] for p in ps)
            x[i] = _choice(rng, cpt[i][cfg])
        out.append(tuple(x))
    return out


def _assignment_prob(cpt, dag, x, intervened):
    p = 1.0
    for i in range(NV):
        if i in intervened:
            continue
        ps = sorted(dag[i])
        cfg = tuple(x[q] for q in ps)
        p *= cpt[i][cfg][x[i]]
    return p


def interventional_dist(scm, v, val, t):
    """Exact P(t | do(v=val)) as a tuple over t's three values."""
    dag, cpt = scm
    others = [i for i in range(NV) if i != v]
    probs = [0.0] * NVAL
    for assign in itertools.product(range(NVAL), repeat=len(others)):
        x = [None] * NV
        x[v] = val
        for i, a in zip(others, assign):
            x[i] = a
        probs[x[t]] += _assignment_prob(cpt, dag, x, {v})
    total = sum(probs)
    if total <= 0:
        return (1.0 / NVAL,) * NVAL
    return tuple(p / total for p in probs)


def mean_cpt_entropy(scm):
    dag, cpt = scm
    vals = []
    for i in range(NV):
        for cfg, probs in cpt[i].items():
            h = -sum(p * math.log2(p) for p in probs if p > 0)
            vals.append(h)
    return sum(vals) / len(vals)
