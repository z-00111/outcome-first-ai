"""EXP-3: how much of the gain survives when the method library is NOT human-supplied?

Three levels, identical selection rule (label-free internal backtest + MDL) at every level:
  L0      : {affine, poly2}                      -- no expansion possible
  L_self  : L0 + families synthesised from the observed failure signature
  L_human : full generic library (written knowing which SHIFT families exist)

Also measures the *diagnosis* step directly: does the top synthesised family match the
generator's family? (This is "determine why it is failing", scored against ground truth.)
"""
import argparse
import json
import os
import random
import statistics
from collections import Counter, defaultdict

from .harness import Results, auc, boot_ci, f
from .methods import backtest, library, select
from .synthesize import solve, signature
from .tasks import SEQ_DEV, SEQ_SHIFT, make_seq_item

TRUE_FAMILY = {"arith": "affine", "square": "poly2", "arith_neg": "affine",
               "affine_sq": "poly2", "mod": "modular_affine", "piecewise": "piecewise_affine",
               "digitsum": None, "parity": "affine", "interleaved": "interleaved_affine(p2)",
               "rec2": "recurrence2"}


def compatible(true_fam, chosen):
    if true_fam is None:
        return None
    if true_fam == chosen:
        return True
    # a family that exactly reproduces the series is a valid diagnosis
    return False


def level(terms, which):
    if which == "L0":
        cands = [p for p in library() if p.name in ("affine", "poly2")]
        best = None
        for proto in cands:
            m = proto.fit(terms)
            if m is None:
                continue
            err = backtest(proto, terms)
            pred = m.predict(len(terms))
            score = err + 0.004 * m.n_params
            if best is None or score < best[0]:
                best = (score, err, m.name, pred)
        return {"pred": int(round(best[3])), "chosen": best[2], "backtest": best[1],
                "abstain": best[1] > 0.02, "proposed": ["affine", "poly2"]}
    if which == "L_self":
        s = solve(terms)
        return {"pred": s["pred"], "chosen": s["chosen"], "backtest": s["backtest"],
                "abstain": s["abstain"], "proposed": s["proposed"]}
    if which == "L_human":
        s = select(terms)
        return {"pred": int(round(s["raw_pred"])) if not s["abstain"] else None,
                "chosen": s["chosen"], "backtest": s["backtest"], "abstain": s["abstain"],
                "proposed": [c[0] for c in s["candidates"]]}
    raise KeyError(which)


def run(n_per_rule, seed):
    rng = random.Random(seed)
    rows = []
    for rule in SEQ_DEV + SEQ_SHIFT:
        for _ in range(n_per_rule):
            it = make_seq_item(rule, rng)
            terms = it["shown"]
            r = {"rule": rule, "group": "dev" if rule in SEQ_DEV else "shift",
                 "answer": it["answer"], "poly_ok": it["naive_value"] == it["answer"]}
            for lv in ("L0", "L_self", "L_human"):
                o = level(terms, lv)
                r[lv + "_ok"] = (o["pred"] is not None and o["pred"] == it["answer"])
                r[lv + "_abstain"] = o["abstain"]
                r[lv + "_chosen"] = o["chosen"]
            r["proposed"] = level(terms, "L_self")["proposed"]
            r["diag_hit"] = compatible(TRUE_FAMILY[rule], r["L_self_chosen"])
            rows.append(r)
    return rows


def summarize(rows):
    out = {}
    for grp in ("dev", "shift"):
        sub = [r for r in rows if r["group"] == grp]
        d = {}
        for lv in ("L0", "L_self", "L_human"):
            answered = [r for r in sub if not r[lv + "_abstain"]]
            d[lv] = {
                "acc": f(sum(r[lv + "_ok"] for r in sub) / len(sub)),
                "ci95": [f(x) for x in boot_ci([int(r[lv + "_ok"]) for r in sub])],
                "coverage": f(len(answered) / len(sub)),
                "acc_on_answered": f(sum(r[lv + "_ok"] for r in answered) / len(answered)) if answered else None,
            }
        d["poly"] = {"acc": f(sum(r["poly_ok"] for r in sub) / len(sub))}
        out[grp] = d
    diag = [r["diag_hit"] for r in rows if r["diag_hit"] is not None]
    out["diagnosis_accuracy_all"] = f(sum(diag) / len(diag))
    per_rule = {}
    for rule in SEQ_DEV + SEQ_SHIFT:
        sub = [r for r in rows if r["rule"] == rule]
        answered = [r for r in sub if not r["L_self_abstain"]]
        per_rule[rule] = {
            "poly": f(sum(r["poly_ok"] for r in sub) / len(sub)),
            "L0": f(sum(r["L0_ok"] for r in sub) / len(sub)),
            "L_self": f(sum(r["L_self_ok"] for r in sub) / len(sub)),
            "L_self_cov": f(len(answered) / len(sub)),
            "L_self_acc_ans": f(sum(r["L_self_ok"] for r in answered) / len(answered)) if answered else None,
            "L_human": f(sum(r["L_human_ok"] for r in sub) / len(sub)),
            "chosen": Counter(r["L_self_chosen"] for r in sub).most_common(2),
            "proposed": Counter(tuple(r["proposed"][:2]) for r in sub).most_common(1),
        }
    out["per_rule"] = per_rule
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--seeds", type=int, nargs="+", default=[11, 12, 13, 14, 15])
    ap.add_argument("--out", default="spike/runs/exp3.json")
    args = ap.parse_args()
    res = Results("exp3")
    per_seed = []
    for s in args.seeds:
        rows = run(args.n, s)
        summ = summarize(rows)
        per_seed.append(summ["shift"])
        res.add(f"seed{s}/shift", {k: (v["acc"] if isinstance(v, dict) else v) for k, v in summ["shift"].items()})
    agg = defaultdict(list)
    for d in per_seed:
        for k, v in d.items():
            agg[k].append(v["acc"] if isinstance(v, dict) else v)
    res.add("shift_acc_across_seeds", {k: {"mean": f(statistics.mean(v)), "sd": f(statistics.pstdev(v)),
                                           "vals": [f(x) for x in v]} for k, v in agg.items()})
    rows = run(args.n, 11)
    res.add("detailed_seed11", summarize(rows))
    os.makedirs("spike/runs", exist_ok=True)
    res.save(args.out)


if __name__ == "__main__":
    main()
