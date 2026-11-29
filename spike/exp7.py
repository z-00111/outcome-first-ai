"""EXP-7: why did the "improved" robustness evaluator hurt? Ablate its weights.

The probe evaluator scored candidates by backtest + w_stab*prefix_instability +
w_sens*perturbation_sensitivity. It underperformed plain backtesting (0.47-0.53 vs 0.79).
Hypothesis: the sensitivity term punishes genuinely marginal structures (wrapped,
interleaved) whose prediction legitimately changes when an early term is perturbed.
"""
import itertools
import json
import os
import random
import statistics

from .exp4 import probe_score
from .harness import Results, f
from .methods import library
from .tasks import SEQ_SHIFT, make_seq_item


def evaluate(space, w_stab, w_sens, n=120, seed=77):
    rng = random.Random(seed)
    items = [make_seq_item(rng.choice(SEQ_SHIFT), rng) for _ in range(n)]
    ok = 0
    for it in items:
        best = None
        for proto in space:
            sc = probe_score(proto, it["shown"], w_stab=w_stab, w_sens=w_sens)
            m = proto.fresh().fit(it["shown"])
            if m is None:
                continue
            pred = int(round(m.predict(len(it["shown"]))))
            if best is None or sc < best[0]:
                best = (sc, pred)
        ok += int(best[1] == it["answer"])
    return ok / len(items)


def main():
    space = library()
    res = Results("exp7")
    grid = {}
    for w_stab, w_sens in itertools.product((0.0, 0.1, 0.5, 1.0), repeat=2):
        grid[f"stab{w_stab}_sens{w_sens}"] = f(evaluate(space, w_stab, w_sens))
    res.add("weight_sweep_shift_acc", grid)
    # multi-seed for the two anchor configurations
    agg = {"plain_backtest(w=0,0)": [], "published_v2(0.5,0.5)": []}
    for s in range(4):
        agg["plain_backtest(w=0,0)"].append(evaluate(space, 0.0, 0.0, seed=80 + s))
        agg["published_v2(0.5,0.5)"].append(evaluate(space, 0.5, 0.5, seed=80 + s))
    res.add("multi_seed", {k: {"mean": f(statistics.mean(v)), "sd": f(statistics.pstdev(v))}
                           for k, v in agg.items()})
    os.makedirs("spike/runs", exist_ok=True)
    res.save("spike/runs/exp7.json")

    # per-family diagnosis: which families does the sensitivity term suppress?
    rng = random.Random(99)
    from .tasks import SEQ_DEV
    rows = {}
    for rule in SEQ_DEV + SEQ_SHIFT:
        items = [make_seq_item(rule, rng) for _ in range(40)]
        for tag, (ws, wn) in (("plain", (0.0, 0.0)), ("v2", (0.5, 0.5))):
            ok = 0
            for it in items:
                best = None
                for proto in space:
                    sc = probe_score(proto, it["shown"], w_stab=ws, w_sens=wn)
                    m = proto.fresh().fit(it["shown"])
                    if m is None:
                        continue
                    pred = int(round(m.predict(len(it["shown"]))))
                    if best is None or sc < best[0]:
                        best = (sc, pred)
                ok += int(best[1] == it["answer"])
            rows.setdefault(rule, {})[tag] = f(ok / len(items))
    res.add("per_family", rows)
    res.save("spike/runs/exp7.json")


if __name__ == "__main__":
    main()
