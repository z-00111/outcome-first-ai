"""EXP-2: does label-free self-diagnosis + library expansion produce real capability?

Subjects (all deterministic, no LLM):
  poly2          : the defined default method
  lib_fit        : expand library, select by *fit error only* (no held-out check)
  lib_selfval    : expand library, select by internal backtest + MDL  (label-free)
  lib_selfval_ab : lib_selfval + abstain when no family explains observed terms
  lib_oracle_dev : select the family with best accuracy on a labelled DEV sample
                   (the human-supervised baseline; uses labels the system would not have)

Measurements: accuracy / coverage / accuracy-on-answered per rule family, AUC of the
internal backtest signal at predicting "answer is wrong", and the chosen-family
distribution. Everything is computed on freshly generated instances.
"""
import argparse
import json
import os
import random
import statistics
from collections import Counter, defaultdict

from .harness import Results, auc, boot_ci, f
from .methods import (Affine, Geometric, InterleavedAffine, Method, ModularAffine,
                      PiecewiseAffine, Poly2, Recurrence2, backtest, library, select)
from .tasks import SEQ_DEV, SEQ_SHIFT, make_seq_item

ALL_RULES = SEQ_DEV + SEQ_SHIFT
UNCOVERED = {"digitsum"}


def fit_only_select(terms):
    """Select by in-sample fit error + MDL (no held-out check): the tempting shortcut."""
    cands = []
    for proto in library():
        m = proto.fit(terms)
        if m is None:
            continue
        sse = 0.0
        for i, t in enumerate(terms):
            p = m.predict(i)
            if p is None:
                sse = float("inf")
                break
            sse += (p - t) ** 2
        pred = m.predict(len(terms))
        if pred is None:
            continue
        scale = max(1.0, max(abs(t) for t in terms))
        score = (sse / len(terms)) ** 0.5 / scale + 0.004 * m.n_params
        cands.append((score, m.name, pred))
    cands.sort(key=lambda x: x[0])
    return {"pred": int(round(cands[0][2])), "chosen": cands[0][1], "backtest": float("nan")}


def run(n_per_rule=80, seed=7):
    rng = random.Random(seed)
    data = defaultdict(list)
    for rule in ALL_RULES:
        for _ in range(n_per_rule):
            it = make_seq_item(rule, rng)
            terms = it["shown"]
            row = {"rule": rule, "answer": it["answer"], "poly": it["naive_value"],
                   "poly_ok": it["naive_value"] == it["answer"],
                   "backtest": backtest(Poly2(), terms)}
            s = select(terms)
            row["selfval_pred"] = s["raw_pred"] if s["pred"] is not None else None
            row["selfval_ok"] = (s["pred"] is not None and int(round(s["raw_pred"])) == it["answer"])
            row["selfval_abstain"] = s["abstain"]
            row["selfval_chosen"] = s["chosen"]
            row["selfval_bt"] = s["backtest"]
            fo = fit_only_select(terms)
            row["fitonly_ok"] = fo["pred"] == it["answer"]
            row["fitonly_chosen"] = fo["chosen"]
            data[rule].append(row)
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=80)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default="spike/runs/exp2.json")
    args = ap.parse_args()
    data = run(args.n, args.seed)
    res = Results("exp2")

    print(f"{'rule':12s} {'grp':6s} {'poly':>5s} {'fitonly':>7s} {'selfval':>7s} "
          f"{'abstain':>7s} {'acc|ans':>7s}  chosen")
    per_rule = {}
    for rule in ALL_RULES:
        rows = data[rule]
        grp = "dev" if rule in SEQ_DEV else "shift"
        answered = [r for r in rows if not r["selfval_abstain"]]
        acc_ans = (sum(r["selfval_ok"] for r in answered) / len(answered)) if answered else float("nan")
        ch = Counter(r["selfval_chosen"] for r in rows).most_common(2)
        per_rule[rule] = {
            "group": grp,
            "n": len(rows),
            "poly_acc": f(sum(r["poly_ok"] for r in rows) / len(rows)),
            "fitonly_acc": f(sum(r["fitonly_ok"] for r in rows) / len(rows)),
            "selfval_acc": f(sum(r["selfval_ok"] for r in rows) / len(rows)),
            "coverage": f(len(answered) / len(rows)),
            "acc_on_answered": f(acc_ans),
            "chosen": ch,
            "backtest_auc_error": f(auc([r["selfval_bt"] for r in rows if not r["selfval_ok"]],
                                        [r["selfval_bt"] for r in rows if r["selfval_ok"]])),
        }
        print(f"{rule:12s} {grp:6s} {per_rule[rule]['poly_acc']:5.2f} {per_rule[rule]['fitonly_acc']:7.2f} "
              f"{per_rule[rule]['selfval_acc']:7.2f} {per_rule[rule]['coverage']:7.2f} "
              f"{per_rule[rule]['acc_on_answered']:7.2f}  {ch}")
    res.add("per_rule", per_rule)

    # pooled dev vs shift
    dev_rows = [r for rule in SEQ_DEV for r in data[rule]]
    sh_rows = [r for rule in SEQ_SHIFT if rule not in UNCOVERED for r in data[rule]]
    unc_rows = [r for rule in UNCOVERED for r in data[rule]]
    pooled = {
        "dev_poly": f(sum(r["poly_ok"] for r in dev_rows) / len(dev_rows)),
        "dev_selfval": f(sum(r["selfval_ok"] for r in dev_rows) / len(dev_rows)),
        "shift_covered_poly": f(sum(r["poly_ok"] for r in sh_rows) / len(sh_rows)),
        "shift_covered_fitonly": f(sum(r["fitonly_ok"] for r in sh_rows) / len(sh_rows)),
        "shift_covered_selfval": f(sum(r["selfval_ok"] for r in sh_rows) / len(sh_rows)),
        "shift_covered_selfval_answered": f(
            sum(r["selfval_ok"] for r in sh_rows if not r["selfval_abstain"]) /
            max(1, sum(1 for r in sh_rows if not r["selfval_abstain"]))),
        "shift_covered_coverage": f(sum(1 for r in sh_rows if not r["selfval_abstain"]) / len(sh_rows)),
        "uncovered_poly": f(sum(r["poly_ok"] for r in unc_rows) / len(unc_rows)),
        "uncovered_selfval_abstain_rate": f(sum(r["selfval_abstain"] for r in unc_rows) / len(unc_rows)),
        "detector_auc_selfval_bt_error": f(
            auc([r["selfval_bt"] for r in sh_rows + dev_rows if not r["selfval_ok"]],
                [r["selfval_bt"] for r in sh_rows + dev_rows if r["selfval_ok"]])),
        "detector_auc_poly_bt_error": f(
            auc([r["backtest"] for r in sh_rows + dev_rows if not r["poly_ok"]],
                [r["backtest"] for r in sh_rows + dev_rows if r["poly_ok"]])),
    }
    res.add("pooled", pooled)
    os.makedirs("spike/runs", exist_ok=True)
    res.save(args.out)


if __name__ == "__main__":
    main()
