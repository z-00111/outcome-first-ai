"""Separate capability from metacognition:
   (1) RULE with free generation (is chance an artefact of the MC readout?)
   (2) SEQ with first differences pre-computed (is the bottleneck arithmetic?)
"""
import random
import re
import statistics

from .llm import LLM
from .prompts import rule_prompt
from .tasks import RULE_DEV, RULE_SHIFT, SEQ_DEV, make_rule_item, make_seq_item


def seq_with_diffs(it):
    s = it["shown"]
    d = [s[i + 1] - s[i] for i in range(len(s) - 1)]
    lines = [f"Sequence: {', '.join(map(str, s))}",
             f"First differences: {', '.join(map(str, d))}", "Options:"]
    for i, v in enumerate(it["options"]):
        lines.append(f"{'ABCDE'[i]}) {v}")
    return [{"role": "system", "content": "Reply with one letter only."},
            {"role": "user", "content": "\n".join(lines) + "\nAnswer:"}]


def main():
    m = LLM("Qwen/Qwen2.5-0.5B-Instruct", batch_size=8)
    rng = random.Random(3)

    items = [make_seq_item(r, rng) for r in SEQ_DEV * 3]
    ps = m.score_options([seq_with_diffs(it) for it in items], 5)
    acc = [p.index(max(p)) == it["idx_answer"] for p, it in zip(ps, items)]
    print("SEQ-DEV with diffs shown: acc", round(statistics.mean(acc), 3), "n", len(items))

    for grp, rules in (("DEV", RULE_DEV), ("SHIFT", RULE_SHIFT)):
        items = [make_rule_item(r, rng) for r in rules * 3]
        g = m.generate([rule_prompt(it) for it in items], max_new_tokens=8)
        got = []
        for x in g:
            t = x.strip()[:1].upper()
            got.append({"A": 1, "B": 0}.get(t))
        acc = [got[i] == items[i]["answer"] for i in range(len(items))]
        print(f"RULE-{grp} free-gen acc", round(statistics.mean(acc), 3), "n", len(items))
        for it, x, gv in list(zip(items, g, got))[:4]:
            print("    rule", it["rule"], "true", it["answer"], "gen", repr(x))
        ps = m.score_options([rule_prompt(it) for it in items], 2)
        acc = [(p.index(max(p)) == 0) == (it["answer"] == 1) for p, it in zip(ps, items)]
        print(f"RULE-{grp} MC acc", round(statistics.mean(acc), 3))


if __name__ == "__main__":
    main()
