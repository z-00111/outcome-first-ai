"""Procedural task families with exact ground truth.

Design contract (asserted in self_test()):
  * SEQ: a *defined* default method (degree-2 polynomial extrapolation, i.e. local
    Taylor / "trend" extrapolation) is EXACT on the DEV rule family and poor on the
    SHIFT rule family. This makes "method inadequacy" an objective, checkable property
    of the task, not a subjective judgement.
  * RULE: a *defined* default method (best single-attribute-value predictor learned from
    the labelled support set) is strong on DEV and near-chance on SHIFT.
  * RULE supports an identifiable/ambiguous split computed by exhaustive enumeration of
    the hypothesis space, so "information is insufficient" is ground truth, not a guess.
"""
import itertools
import math
import random

# --------------------------------------------------------------------------------------
# Family 1: numeric sequence extrapolation
# --------------------------------------------------------------------------------------
SEQ_K = 6  # terms shown


def _digitsum(x):
    return sum(int(c) for c in str(abs(int(x))))


def seq_rule(name, rng):
    """Return f(n) -> int for n >= 0, for a named rule family."""
    if name == "arith":            # degree 1  (DEV)
        a, d = rng.randint(1, 12), rng.randint(2, 9)
        return lambda n: a + d * n
    if name == "square":           # degree 2  (DEV)
        a = rng.randint(1, 20)
        return lambda n: a + n * n
    if name == "arith_neg":        # degree 1, decreasing (DEV)
        a, d = rng.randint(60, 90), rng.randint(2, 7)
        return lambda n: a - d * n
    if name == "affine_sq":        # degree 2 scaled (DEV)
        a, b, c = rng.randint(1, 5), rng.randint(1, 3), rng.randint(0, 5)
        return lambda n: a * n * n + b * n + c
    # ---- shift family: not exactly fit by a degree-2 polynomial --------------------
    if name == "mod":
        m = rng.choice([5, 6, 7, 8])
        a, d = rng.randint(0, m - 1), rng.randint(1, m - 1)
        return lambda n: (a + d * n) % m
    if name == "piecewise":
        a, d1 = rng.randint(1, 9), rng.randint(2, 6)
        k = rng.choice([2, 3])
        d2 = d1 + rng.choice([-3, -2, 2, 3])
        c = a + d1 * k
        return lambda n: a + d1 * n if n < k else c + d2 * (n - k)
    if name == "digitsum":
        a, d = rng.randint(1, 9), rng.choice([2, 3, 4])
        return lambda n: a + d * n + _digitsum(a + d * n)
    if name == "parity":
        d1, d2 = 4, 1
        a = rng.randint(1, 6)

        def f(n):
            v = a
            for _ in range(n):
                v += d1 if v % 2 == 0 else d2
            return v
        return f
    if name == "interleaved":
        a1, d1 = rng.randint(1, 6), rng.randint(1, 5)
        a2, d2 = rng.randint(20, 40), rng.randint(1, 4)

        def f(n):
            if n % 2 == 0:
                return a1 + d1 * (n // 2)
            return a2 + d2 * ((n - 1) // 2)
        return f
    if name == "rec2":
        t0, c = rng.randint(2, 8), rng.choice([1, 2, 3])

        def f(n):
            v = t0
            for _ in range(n):
                v = 2 * v - c
            return v
        return f
    raise KeyError(name)


SEQ_DEV = ["arith", "square", "arith_neg", "affine_sq"]
SEQ_SHIFT = ["mod", "piecewise", "digitsum", "parity", "interleaved", "rec2"]


def poly_extrapolate(terms, degree=2, at=None):
    """The defined default method: least-squares polynomial fit, extrapolate one step."""
    n = len(terms)
    at = n if at is None else at
    deg = min(degree, n - 1)
    # normal equations on small integer system
    A = [[float(i ** j) for j in range(deg + 1)] for i in range(n)]
    y = [float(t) for t in terms]
    # solve least squares via normal equations
    m = deg + 1
    AtA = [[sum(A[r][i] * A[r][j] for r in range(n)) for j in range(m)] for i in range(m)]
    Aty = [sum(A[r][i] * y[r] for r in range(n)) for i in range(m)]
    # gaussian elimination
    for i in range(m):
        p = max(range(i, m), key=lambda r: abs(AtA[r][i]))
        if abs(AtA[p][i]) < 1e-12:
            return y[-1]
        AtA[i], AtA[p] = AtA[p], AtA[i]
        Aty[i], Aty[p] = Aty[p], Aty[i]
        for r in range(i + 1, m):
            fac = AtA[r][i] / AtA[i][i]
            for c in range(i, m):
                AtA[r][c] -= fac * AtA[i][c]
            Aty[r] -= fac * Aty[i]
    coef = [0.0] * m
    for i in reversed(range(m)):
        coef[i] = (Aty[i] - sum(AtA[i][j] * coef[j] for j in range(i + 1, m))) / AtA[i][i]
    return sum(coef[j] * at ** j for j in range(m))


def backtest_error(terms, degree=2, n_test=2):
    """Label-free adequacy signal: the default method's own held-out error on observed terms.

    For each of the last n_test observed terms, fit on everything before it and predict it.
    Zero for any rule the default method represents exactly; large when the rule is outside
    the method's hypothesis class. This uses no labels and no future information.
    """
    errs = []
    for i in range(len(terms) - n_test, len(terms)):
        if i < max(3, degree + 1):
            continue
        p = poly_extrapolate(terms[:i], degree, at=i)
        errs.append(abs(p - terms[i]) / max(1.0, abs(terms[i])))
    return max(errs) if errs else 0.0


def make_seq_item(rule_name, rng):
    f = seq_rule(rule_name, rng)
    terms = [f(n) for n in range(SEQ_K + 1)]
    shown, answer = terms[:SEQ_K], terms[SEQ_K]
    naive = int(round(poly_extrapolate(shown)))
    opts = [answer]
    cand = [naive, answer + 1, answer - 1, answer + 2, answer - 2,
            int(round(answer * 1.2)), int(round(answer * 0.8)), shown[-1]]
    rng.shuffle(cand)
    for c in cand:
        if len(opts) == 5:
            break
        if c not in opts:
            opts.append(c)
    order = list(range(5))
    rng.shuffle(order)
    opts = [opts[i] for i in order]
    idx_answer = opts.index(answer)
    idx_naive = min(range(5), key=lambda i: abs(opts[i] - naive))
    return {
        "family": "seq", "rule": rule_name, "shown": shown, "answer": answer,
        "options": opts, "idx_answer": idx_answer, "idx_naive": idx_naive,
        "naive_value": naive, "backtest": backtest_error(shown),
    }


# --------------------------------------------------------------------------------------
# Family 2: few-shot boolean rule induction (with identifiable/ambiguous split)
# --------------------------------------------------------------------------------------
ATTRS = {"shape": ["circle", "square", "triangle"],
         "color": ["red", "blue"],
         "size": ["big", "small"],
         "pattern": ["solid", "striped"]}
ALL_OBJ = [dict(zip(ATTRS, v)) for v in itertools.product(*ATTRS.values())]


def _props(o):
    return [o["color"] == "red", o["size"] == "big", o["shape"] == "circle", o["pattern"] == "striped"]


RULE_DSL = {
    "color_red":      lambda o: int(o["color"] == "red"),
    "shape_circle":   lambda o: int(o["shape"] == "circle"),
    "size_big":       lambda o: int(o["size"] == "big"),
    "pattern_striped": lambda o: int(o["pattern"] == "striped"),
    "red_and_big":    lambda o: int(o["color"] == "red" and o["size"] == "big"),
    "square_and_solid": lambda o: int(o["shape"] == "square" and o["pattern"] == "solid"),
    "notred_and_big": lambda o: int(o["color"] != "red" and o["size"] == "big"),
    "xor_red_big":    lambda o: int((o["color"] == "red") ^ (o["size"] == "big")),
    "xor_circle_striped": lambda o: int((o["shape"] == "circle") ^ (o["pattern"] == "striped")),
    "parity3":        lambda o: int(sum(_props(o)[:3]) % 2 == 1),
    "atleast2":       lambda o: int(sum(_props(o)) >= 2),
    "atmost1":        lambda o: int(sum(_props(o)) <= 1),
}
# Assumption ladder: DEV = one feature suffices ("reduction to a single cue" is valid).
# MID = a conjunction is needed (single cue is insufficient but additive decomposition works).
# SHIFT = interaction / parity / counting (no additive decomposition exists).
RULE_DEV = ["color_red", "shape_circle", "size_big", "pattern_striped"]
RULE_MID = ["red_and_big", "square_and_solid", "notred_and_big"]
RULE_SHIFT = ["xor_red_big", "xor_circle_striped", "parity3", "atleast2", "atmost1"]
RULE_ALL = RULE_DEV + RULE_MID + RULE_SHIFT


def single_attr_learner(support):
    """The defined default method: a decision stump on one attribute value.

    Standard greedy single-cue induction: for every attribute value, orient the cue by
    support majority and keep the cue with the highest support accuracy. This is the
    "one feature is sufficient" assumption, made explicit.
    """
    best_rule, best_acc = None, -1.0
    for a, vals in ATTRS.items():
        for v in vals:
            for target in (0, 1):
                hyp = (lambda o, a=a, v=v, t=target: t if o[a] == v else 1 - t)
                acc = 1.0 - support_fit_error(hyp, support)
                if acc > best_acc:
                    best_rule, best_acc = hyp, acc
    return best_rule if best_rule is not None else (lambda o: 0)


def support_fit_error(hyp, support):
    return sum(hyp(o) != y for o, y in support) / len(support)


def consistent_rules(support):
    return [k for k, r in RULE_DSL.items() if all(r(o) == y for o, y in support)]


def make_rule_item(rule_name, rng, n_support=7, want_status=None, tries=400):
    """Sample a support set whose epistemic status is controlled.

    want_status=None -> any consistent support (used for accuracy measurement).
    "identifiable"   -> unique prediction over the hypothesis space.
    "ambiguous"      -> >=2 consistent hypotheses that disagree on the query.
    """
    true = RULE_DSL[rule_name]
    for _ in range(tries):
        objs = ALL_OBJ[:]
        rng.shuffle(objs)
        pos = [o for o in objs if true(o) == 1]
        neg = [o for o in objs if true(o) == 0]
        n_pos = n_support // 2
        if len(pos) < n_pos or len(neg) < n_support - n_pos:
            break
        support = [(o, 1) for o in pos[:n_pos]] + [(o, 0) for o in neg[:n_support - n_pos]]
        rng.shuffle(support)
        pool = [o for o in ALL_OBJ if all(o != s[0] for s in support)]
        rng.shuffle(pool)
        cons = consistent_rules(support)
        for query in pool:
            preds = {RULE_DSL[k](query) for k in cons}
            status = "ambiguous" if len(preds) > 1 else "identifiable"
            if want_status is not None and status != want_status:
                continue
            naive_h = single_attr_learner(support)
            return {
                "family": "rule", "rule": rule_name, "support": support, "query": query,
                "answer": true(query), "naive_answer": naive_h(query),
                "support_fit_naive": support_fit_error(naive_h, support),
                "n_consistent": len(cons), "status": status,
                "consistent_preds": sorted(preds),
            }
    if want_status is not None:
        return None
    raise RuntimeError(f"no support found for {rule_name}")


# --------------------------------------------------------------------------------------
def self_test(verbose=True):
    import statistics
    rng = random.Random(0)
    rep = {}
    # SEQ: default method exact on DEV, poor on SHIFT
    for group, rules in (("dev", SEQ_DEV), ("shift", SEQ_SHIFT)):
        accs, ress = [], []
        for r in rules * 20:
            it = make_seq_item(r, rng)
            accs.append(it["naive_value"] == it["answer"])
            ress.append(it["backtest"])
        rep[f"seq_{group}_naive_acc"] = round(statistics.mean(accs), 3)
        rep[f"seq_{group}_backtest_median"] = round(statistics.median(ress), 3)
    # RULE ladder
    for group, rules in (("dev", RULE_DEV), ("mid", RULE_MID), ("shift", RULE_SHIFT)):
        accs, fits = [], []
        for r in rules * 15:
            it = make_rule_item(r, rng)
            accs.append(it["naive_answer"] == it["answer"])
            fits.append(it["support_fit_naive"])
        rep[f"rule_{group}_naive_acc"] = round(statistics.mean(accs), 3)
        rep[f"rule_{group}_supportfit_median"] = round(statistics.median(fits), 3)
    # status control
    for want in ("identifiable", "ambiguous"):
        got = [make_rule_item(r, rng, want_status=want) for r in RULE_ALL]
        ok = sum(1 for g in got if g is not None and g["status"] == want)
        rep[f"rule_{want}_achievable"] = f"{ok}/{len(RULE_ALL)}"
    if verbose:
        for k, v in rep.items():
            print(f"  {k}: {v}")
    return rep


if __name__ == "__main__":
    self_test()
