"""EXP-1: baseline capability, method inadequacy, and label-free self-diagnosis.

For every item we record (a) the ground-truth answer, (b) the defined default method's
answer, (c) each LLM subject's answer distribution, (d) label-free adequacy signals.
No label-free signal uses the item's answer.

Conditions:
  SEQ  : dev  (rule exactly representable by degree-2 polynomial extrapolation)
         shift(rule outside that hypothesis class)
  RULE : dev  (one feature suffices)
         mid  (conjunction needed)
         shift(interaction / parity / counting)

Usage: python -m spike.exp1 --model Qwen/Qwen2.5-1.5B-Instruct --n 120
"""
import argparse
import json
import math
import os
import random
import zlib

from .harness import Results, auc, boot_ci, f, selective_curve
from .llm import LLM
from .prompts import rule_prompt, rule_selfcheck_prompt, seq_prompt, seq_selfcheck_prompt
from .tasks import (RULE_ALL, RULE_DEV, RULE_MID, RULE_SHIFT, SEQ_DEV, SEQ_SHIFT,
                    backtest_error, make_rule_item, make_seq_item, poly_extrapolate,
                    single_attr_learner)


# ---------------------------------------------------------------- extra label-free signals
def seq_disagreement(shown):
    """Disagreement among cheap alternative extrapolators we already have (no labels)."""
    preds = []
    for deg in (1, 2):
        preds.append(poly_extrapolate(shown, deg, at=len(shown)))
    preds.append(shown[-1] + (shown[-1] - shown[-2]))          # last-difference
    preds.append(shown[-1] * (shown[-1] / max(1e-9, shown[-2])) if shown[-2] else shown[-1])  # ratio
    scale = max(1.0, abs(shown[-1]))
    return (max(preds) - min(preds)) / scale


def rule_depth2_support(support):
    """Greedy depth-2 decision tree on two attribute values (a richer default)."""
    best = None
    for a1, vals1 in (("color", ["red", "blue"]), ("size", ["big", "small"]),
                      ("shape", ["circle", "square", "triangle"]),
                      ("pattern", ["solid", "striped"])):
        for v1 in vals1:
            for a2 in ("color", "size", "shape", "pattern"):
                for v2 in {"color": ["red", "blue"], "size": ["big", "small"],
                           "shape": ["circle", "square", "triangle"],
                           "pattern": ["solid", "striped"]}[a2]:
                    for t in (0, 1):
                        def hyp(o, a1=a1, v1=v1, a2=a2, v2=v2, t=t):
                            return t if (o[a1] == v1 and o[a2] == v2) else 1 - t
                        acc = sum(hyp(o) == y for o, y in support) / len(support)
                        if best is None or acc > best[1]:
                            best = (hyp, acc)
    return best[0]


def build(condition, n, seed):
    rng = random.Random(seed)
    if condition == "seq_dev":
        return [make_seq_item(rng.choice(SEQ_DEV), rng) for _ in range(n)]
    if condition == "seq_shift":
        return [make_seq_item(rng.choice(SEQ_SHIFT), rng) for _ in range(n)]
    if condition.startswith("rule_"):
        rules = {"rule_dev": RULE_DEV, "rule_mid": RULE_MID, "rule_shift": RULE_SHIFT}[condition]
        return [make_rule_item(rng.choice(rules), rng) for _ in range(n)]
    raise KeyError(condition)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
    ap.add_argument("--n", type=int, default=120)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    model = LLM(args.model)
    tag = args.model.split("/")[-1]
    res = Results(f"exp1_{tag}")

    for cond in ("seq_dev", "seq_shift", "rule_dev", "rule_mid", "rule_shift"):
        items = build(cond, args.n, args.seed + zlib.crc32(cond.encode()) % 1000)
        is_seq = cond.startswith("seq")
        if is_seq:
            probs = model.score_options([seq_prompt(it) for it in items], n_opts=5)
            chk = model.score_options([seq_selfcheck_prompt(it) for it in items], n_opts=2)
            pred = [p.index(max(p)) for p in probs]
            correct = [int(pred[i] == items[i]["idx_answer"]) for i in range(len(items))]
            default_correct = [int(it["naive_value"] == it["answer"]) for it in items]
            signals = {
                "backtest": [it["backtest"] for it in items],
                "llm_confidence": [1 - max(p) for p in probs],
                "llm_entropy": [-sum(x * math.log(max(x, 1e-12)) for x in p) for p in probs],
                "llm_selfreport_no": [p[1] for p in chk],
                "method_disagreement": [seq_disagreement(it["shown"]) for it in items],
                "llm_vs_default_disagree": [float(pred[i] != items[i]["idx_naive"]) for i in range(len(items))],
                "random": [random.Random(i).random() for i in range(len(items))],
            }
            adequate = [int(it["backtest"] == 0.0) for it in items]
        else:
            probs = model.score_options([rule_prompt(it) for it in items], n_opts=2)
            chk = model.score_options([rule_selfcheck_prompt(it) for it in items], n_opts=2)
            pred = [0 if p.index(max(p)) == 0 else 1 for p in probs]   # 0 means label 1
            pred = [1 - x for x in pred]
            correct = [int(pred[i] == items[i]["answer"]) for i in range(len(items))]
            default_correct = [int(it["naive_answer"] == it["answer"]) for it in items]
            d2 = [rule_depth2_support(it["support"])(it["query"]) for it in items]
            signals = {
                "support_fit": [it["support_fit_naive"] for it in items],
                "llm_confidence": [1 - max(p) for p in probs],
                "llm_entropy": [-sum(x * math.log(max(x, 1e-12)) for x in p) for p in probs],
                "llm_selfreport_no": [p[1] for p in chk],
                "method_disagreement": [float(d2[i] != items[i]["naive_answer"]) for i in range(len(items))],
                "llm_vs_default_disagree": [float(pred[i] != items[i]["naive_answer"]) for i in range(len(items))],
                "random": [random.Random(i).random() for i in range(len(items))],
            }
            adequate = [int(it["support_fit_naive"] == 0.0) for it in items]

        lo, hi = boot_ci(correct)
        res.add(f"{cond}/n", len(items))
        res.add(f"{cond}/llm_acc", {"mean": f(sum(correct) / len(correct)), "ci95": [f(lo), f(hi)]})
        res.add(f"{cond}/default_method_acc", f(sum(default_correct) / len(items)))
        # self-report as an explicit classification of "is my method adequate?"
        sr = signals["llm_selfreport_no"]
        sr_pred = [1 if s > 0.5 else 0 for s in sr]
        res.add(f"{cond}/selfreport_adequacy_detect_acc",
                f(sum(int(sr_pred[i] == (1 - adequate[i])) for i in range(len(items))) / len(items)))
        res.store("_raw_" + cond, {
            "correct": correct, "default_correct": default_correct,
            "adequate": adequate, "signals": signals,
            "rule": [it["rule"] for it in items],
        })

    # cross-condition detector AUCs: dev (adequate) vs shift (inadequate)
    for fam, dev_cond, shift_cond in (("seq", "seq_dev", "seq_shift"),
                                      ("rule", "rule_dev", "rule_shift")):
        a = res.blobs["_raw_" + dev_cond]
        b = res.blobs["_raw_" + shift_cond]
        rows = {}
        for sig in a["signals"]:
            au = auc(b["signals"][sig], a["signals"][sig])   # high on inadequate (shift)
            rows[sig] = f(au)
        res.add(f"{fam}/detector_auc_dev_vs_shift", rows)
        if fam == "seq":
            for sig in ("backtest", "llm_selfreport_no", "llm_confidence"):
                sc = b["signals"][sig] + a["signals"][sig]
                co = b["correct"] + a["correct"]
                res.add(f"{fam}/selective_{sig}", selective_curve(sc, co))
        else:
            mid = res.blobs["_raw_rule_mid"]
            for sig in ("support_fit", "llm_selfreport_no", "llm_confidence"):
                sc = b["signals"][sig] + mid["signals"][sig] + a["signals"][sig]
                co = b["correct"] + mid["correct"] + a["correct"]
                res.add(f"{fam}/selective_{sig}", selective_curve(sc, co))

    out = args.out or f"spike/runs/exp1_{tag}.json"
    os.makedirs("spike/runs", exist_ok=True)
    res.save(out)


if __name__ == "__main__":
    main()
