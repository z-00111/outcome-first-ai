"""Contract tests for EVAL-1. Run: python3 -m experiments.eval1.test_contract"""

import math
import random

from .scm import (
    ALL_DAGS, NV, NVAL, descendants, interventional_dist, mean_cpt_entropy,
    n_edges, random_scm, sample,
)
from .inference import fit, loglik_int, predict


def _tv(p, q):
    return 0.5 * sum(abs(a - b) for a, b in zip(p, q))


def test_dag_space():
    assert len(ALL_DAGS) == 25, len(ALL_DAGS)
    for dag in ALL_DAGS:
        assert all(len(p) <= 2 for p in dag)
    print("dag_space: 25 DAGs OK")


def test_exact_distribution():
    rng = random.Random(7)
    for _ in range(20):
        scm = random_scm(rng)
        for v in range(NV):
            for val in range(NVAL):
                for t in range(NV):
                    if t == v:
                        continue
                    p = interventional_dist(scm, v, val, t)
                    assert abs(sum(p) - 1.0) < 1e-9
                    assert all(-1e-12 <= q <= 1 + 1e-12 for q in p)
    print("exact_distribution: sums to 1 OK")


def test_do_calculus():
    dag = (frozenset(), frozenset({0}), frozenset())
    cpt = (
        {(): (0.2, 0.3, 0.5)},
        {(0,): (0.9, 0.05, 0.05), (1,): (0.1, 0.8, 0.1), (2,): (0.2, 0.2, 0.6)},
        {(): (0.3, 0.4, 0.3)},
    )
    scm = (dag, cpt)
    # Intervening on a non-ancestor of the target leaves the marginal unchanged.
    obs_marginal_1 = tuple(
        sum(cpt[0][()][x0] * cpt[1][(x0,)][t] for x0 in range(3)) for t in range(3)
    )
    p = interventional_dist(scm, 2, 0, 1)
    assert _tv(p, obs_marginal_1) < 1e-9, (p, obs_marginal_1)
    # Intervening on the parent sets the child's conditional exactly.
    p = interventional_dist(scm, 0, 0, 1)
    assert _tv(p, (0.9, 0.05, 0.05)) < 1e-9, p
    # Intervening on the target pins it.
    p = interventional_dist(scm, 0, 2, 0)
    assert _tv(p, (0.0, 0.0, 1.0)) < 1e-9, p
    # Descendants are computed correctly.
    assert descendants(dag, 0) == {1}
    assert descendants(dag, 1) == set()
    print("do_calculus: non-ancestor, parent, target, descendants OK")


def test_sampling_matches_cpt():
    dag = (frozenset(), frozenset({0}), frozenset())
    cpt = (
        {(): (0.2, 0.3, 0.5)},
        {(0,): (0.9, 0.05, 0.05), (1,): (0.1, 0.8, 0.1), (2,): (0.2, 0.2, 0.6)},
        {(): (0.3, 0.4, 0.3)},
    )
    scm = (dag, cpt)
    rng = random.Random(11)
    data = sample(scm, 30000, rng)
    for x0 in range(3):
        row = [x for x in data if x[0] == x0]
        for x1 in range(3):
            emp = sum(1 for x in row if x[1] == x1) / len(row)
            assert abs(emp - cpt[1][(x0,)][x1]) < 0.03, (x0, x1, emp)
    print("sampling: conditional frequencies match CPTs OK")


def test_fit_recovers_cpt():
    rng = random.Random(23)
    scm = random_scm(rng)
    dag, cpt = scm
    data = sample(scm, 40000, rng)
    fitted = fit(dag, data, [])
    worst = 0.0
    for i in range(NV):
        for cfg, probs in cpt[i].items():
            worst = max(worst, _tv(fitted[i][cfg], probs))
    assert worst < 0.05, worst
    print(f"fit: worst CPT TV {worst:.4f} < 0.05 OK")


def test_predict_matches_truth_with_true_dag():
    rng = random.Random(31)
    for _ in range(5):
        scm = random_scm(rng)
        dag, _ = scm
        data = sample(scm, 20000, rng)
        cpt = fit(dag, data, [])
        for v in range(NV):
            for val in range(NVAL):
                for t in range(NV):
                    if t == v:
                        continue
                    truth = interventional_dist(scm, v, val, t)
                    est = predict(cpt, dag, v, val, t)
                    assert _tv(truth, est) < 0.05, (truth, est)
    print("predict: true DAG + fitted CPTs recovers interventional truth OK")


def test_determinism():
    a = random_scm(random.Random(99))
    b = random_scm(random.Random(99))
    assert a[0] == b[0]
    assert a[1] == b[1]
    print("determinism: same seed gives same SCM OK")


if __name__ == "__main__":
    test_dag_space()
    test_exact_distribution()
    test_do_calculus()
    test_sampling_matches_cpt()
    test_fit_recovers_cpt()
    test_predict_matches_truth_with_true_dag()
    test_determinism()
    print("\nALL CONTRACT TESTS PASSED")
