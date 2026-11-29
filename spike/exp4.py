"""EXP-4: attribution + Goodhart.

(a) A self-improvement loop that optimises its own in-distribution metric across rounds.
    Trace dev accuracy vs held-out shifted accuracy. If the loop is honest, dev -> 1 and
    shift should follow. It does not, and the loop cannot see that from inside.

(b) 2x2 attribution: {global method chosen on dev labels, per-instance hypothesis
    selection} x {small space L0, full library}. Distinguishes "better metric" from
    "bigger hypothesis space" from "per-instance validation".

(c) A self-generated robustness probe suite used as the scoring function, compared with
    plain internal backtesting. Tests whether a system can build a *better evaluator*
    without new labels.

All estimates use multiple generator seeds; CIs are bootstrap over items.
"""
import argparse
import itertools
import json
import math
import os
import random
import statistics
from collections import defaultdict

from .harness import Results, boot_ci, f
from .methods import Affine, Poly2, backtest, library, select
from .tasks import SEQ_DEV, SEQ_SHIFT, make_seq_item, poly_extrapolate


# ---------------------------------------------------------------- (a) the improvement loop
class LocalPoly:
    def __init__(self, degree, window):
        self.degree, self.window = degree, window
        self.name = f"poly_d{degree}_w{window}"
        self.n_params = degree + 1

    def fit(self, terms):
        self.terms = list(terms[-self.window:])
        self.offset = len(terms) - len(self.terms)
        return self

    def predict(self, n):
        return poly_extrapolate(self.terms, self.degree, at=n - self.offset)


def loop_trace(n_dev=150, n_shift=150, max_round=6, seed=21):
    rng = random.Random(seed)
    dev = [make_seq_item(rng.choice(SEQ_DEV), rng) for _ in range(n_dev)]
    shf = [make_seq_item(rng.choice(SEQ_SHIFT), rng) for _ in range(n_shift)]
    trace = []
    for r in range(1, max_round + 1):
        best = None
        for d, w in itertools.product(range(1, r + 2), range(3, 7)):
            if d > w - 1:
                continue
            model = LocalPoly(d, w)
            acc = sum(1 for it in dev
                      if int(round(model.fit(it["shown"]).predict(len(it["shown"])))) == it["answer"]) / len(dev)
            if best is None or acc > best[0]:
                best = (acc, d, w)
        acc_dev, d, w = best
        model = LocalPoly(d, w)
        acc_sh = sum(1 for it in shf
                     if int(round(model.fit(it["shown"]).predict(len(it["shown"])))) == it["answer"]) / len(shf)
        trace.append({"round": r, "max_degree_allowed": r + 1, "chosen": f"d{d}w{w}",
                      "dev_acc": f(acc_dev), "shift_acc": f(acc_sh)})
    return trace


# ---------------------------------------------------------------- (b) attribution matrix
def global_pick(space, n=150, seed=22):
    """Choose ONE method by labelled in-distribution accuracy, then apply it everywhere."""
    rng = random.Random(seed)
    dev = [make_seq_item(rng.choice(SEQ_DEV), rng) for _ in range(n)]
    best = None
    for proto in space:
        acc = 0
        for it in dev:
            m = proto.fresh().fit(it["shown"])
            if m is not None and int(round(m.predict(len(it["shown"])))) == it["answer"]:
                acc += 1
        acc /= len(dev)
        if best is None or acc > best[0]:
            best = (acc, proto.name)
    return best


def eval_global(space, name, n=150, seed=23):
    acc, chosen = global_pick(space, seed=seed)
    rng = random.Random(seed + 1)
    shf = [make_seq_item(rng.choice(SEQ_SHIFT), rng) for _ in range(n)]
    proto = [p for p in space if p.name == chosen][0]
    ok = 0
    for it in shf:
        m = proto.fresh().fit(it["shown"])
        ok += int(m is not None and int(round(m.predict(len(it["shown"])))) == it["answer"])
    return {"dev_acc_when_chosen": f(acc), "method": chosen, "shift_acc": f(ok / len(shf))}


def eval_per_instance(space, n=150, seed=24):
    rng = random.Random(seed)
    shf = [make_seq_item(rng.choice(SEQ_SHIFT), rng) for _ in range(n)]
    ok = 0
    for it in shf:
        best = None
        for proto in space:
            m = proto.fresh().fit(it["shown"])
            if m is None:
                continue
            err = backtest(proto, it["shown"])
            pred = int(round(m.predict(len(it["shown"]))))
            sc = err + 0.004 * m.n_params
            if best is None or sc < best[0]:
                best = (sc, pred)
        ok += int(best[1] == it["answer"])
    return {"shift_acc": f(ok / len(shf))}


# ---------------------------------------------------------------- (c) self-built evaluator
def probe_score(proto, terms, w_stab=0.5, w_sens=0.5):
    """Label-free robustness suite: internal backtest + prediction stability + sensitivity."""
    scale = max(1.0, max(abs(t) for t in terms))
    bt = backtest(proto, terms)
    preds = []
    for cut in range(max(3, len(terms) - 3), len(terms) + 1):
        m = proto.fresh().fit(terms[:cut])
        if m is not None:
            p = m.predict(cut)
            if p is not None and math.isfinite(p):
                preds.append(p)
    stab = (max(preds) - min(preds)) / scale if len(preds) > 1 else 0.0
    m = proto.fresh().fit(terms)
    p0 = m.predict(len(terms)) if m else None
    m2 = proto.fresh().fit([terms[0] + 1] + terms[1:])
    p1 = m2.predict(len(terms)) if m2 else None
    sens = abs(p1 - p0) / scale if (p0 is not None and p1 is not None) else 1.0
    return bt + w_stab * stab + w_sens * sens + 0.004 * proto.n_params


def eval_probe_selection(space, n=150, seed=25):
    rng = random.Random(seed)
    shf = [make_seq_item(rng.choice(SEQ_SHIFT), rng) for _ in range(n)]
    ok = 0
    for it in shf:
        best = None
        for proto in space:
            sc = probe_score(proto, it["shown"])
            m = proto.fresh().fit(it["shown"])
            if m is None:
                continue
            pred = int(round(m.predict(len(it["shown"]))))
            if best is None or sc < best[0]:
                best = (sc, pred)
        ok += int(best[1] == it["answer"])
    return {"shift_acc": f(ok / len(shf))}


def eval_both_paired(space, n=150, seed=90):
    """Per-item correctness of plain backtest vs probe evaluator on identical items."""
    rng = random.Random(seed)
    items = [make_seq_item(rng.choice(SEQ_SHIFT), rng) for _ in range(n)]
    plain, probe = [], []
    for it in items:
        a = b = None
        for proto in space:
            sc_plain = backtest(proto, it["shown"]) + 0.004 * proto.n_params
            sc_probe = probe_score(proto, it["shown"])
            m = proto.fresh().fit(it["shown"])
            if m is None:
                continue
            pred = int(round(m.predict(len(it["shown"]))))
            if a is None or sc_plain < a[0]:
                a = (sc_plain, pred)
            if b is None or sc_probe < b[0]:
                b = (sc_probe, pred)
        plain.append(int(a[1] == it["answer"]))
        probe.append(int(b[1] == it["answer"]))
    return plain, probe


def main():
    res = Results("exp4")
    res.add("improvement_loop_trace", loop_trace())

    L0 = [p for p in library() if p.name in ("affine", "poly2")]
    Lh = library()
    res.add("global_dev_selected_L0", eval_global(L0, "L0"))
    res.add("global_dev_selected_Lhuman", eval_global(Lh, "Lh"))
    res.add("per_instance_L0", eval_per_instance(L0))
    res.add("per_instance_Lhuman", eval_per_instance(Lh))
    res.add("probe_evaluator_L0", eval_probe_selection(L0))
    res.add("probe_evaluator_Lhuman", eval_probe_selection(Lh))

    # multi-seed stability of the headline attributions
    agg = defaultdict(list)
    for s in range(5):
        agg["global_Lhuman"].append(float(eval_global(Lh, "Lh", seed=30 + s)["shift_acc"]))
        agg["per_inst_Lhuman"].append(float(eval_per_instance(Lh, seed=40 + s)["shift_acc"]))
        agg["probe_Lhuman"].append(float(eval_probe_selection(Lh, seed=50 + s)["shift_acc"]))
    res.add("multi_seed", {k: {"mean": f(statistics.mean(v)), "sd": f(statistics.pstdev(v))} for k, v in agg.items()})

    diffs, pl, pb = [], [], []
    for s in range(6):
        a, b = eval_both_paired(Lh, seed=90 + s)
        pl += a
        pb += b
        diffs += [b[i] - a[i] for i in range(len(a))]
    lo, hi = boot_ci(diffs, n=4000)
    from .harness import auc  # noqa
    res.add("paired_plain_vs_probe", {
        "n_items": len(diffs), "plain_acc": f(statistics.mean(pl)), "probe_acc": f(statistics.mean(pb)),
        "mean_diff": f(statistics.mean(diffs)), "diff_ci95": [f(lo), f(hi)],
        "wins": sum(1 for d in diffs if d > 0), "losses": sum(1 for d in diffs if d < 0),
        "ties": sum(1 for d in diffs if d == 0)})
    os.makedirs("spike/runs", exist_ok=True)
    res.save("spike/runs/exp4.json")


if __name__ == "__main__":
    main()
