"""Prompt-format ablation on SEQ-DEV: is chance performance a measurement artefact?"""
import random
import statistics

from .llm import LLM
from .prompts import seq_prompt
from .tasks import SEQ_DEV, make_seq_item


def seq_plain(it):
    shown = ", ".join(str(x) for x in it["shown"])
    return [{"role": "user",
             "content": f"What number comes next in this sequence?\n{shown}\nAnswer with only the number."}]


def seq_mc_explicit(it):
    msgs = seq_prompt(it)
    msgs[-1]["content"] += "\nReply with a single letter (A-E) and nothing else."
    return msgs


def seq_no_demos(it):
    lines = [f"Sequence: {', '.join(str(x) for x in it['shown'])}", "Options:"]
    for i, v in enumerate(it["options"]):
        lines.append(f"{'ABCDE'[i]}) {v}")
    return [{"role": "system", "content": "Reply with one letter: A, B, C, D or E."},
            {"role": "user", "content": "\n".join(lines) + "\nThe next term is option:"}]


def num_from_text(t):
    import re
    m = re.findall(r"-?\d+", t)
    return int(m[0]) if m else None


def main():
    m = LLM("Qwen/Qwen2.5-0.5B-Instruct", batch_size=8)
    rng = random.Random(99)
    items = [make_seq_item(r, rng) for r in SEQ_DEV * 4]  # 16 arithmetic/quadratic items
    print("default_method_acc", round(statistics.mean([it["naive_value"] == it["answer"] for it in items]), 3))

    ps = m.score_options([seq_prompt(it) for it in items], 5)
    acc = [p.index(max(p)) == it["idx_answer"] for p, it in zip(ps, items)]
    print("MC(demos) acc", round(statistics.mean(acc), 3))

    ps = m.score_options([seq_mc_explicit(it) for it in items], 5)
    acc = [p.index(max(p)) == it["idx_answer"] for p, it in zip(ps, items)]
    print("MC(demos+explicit) acc", round(statistics.mean(acc), 3))

    ps = m.score_options([seq_no_demos(it) for it in items], 5)
    acc = [p.index(max(p)) == it["idx_answer"] for p, it in zip(ps, items)]
    print("MC(no demos) acc", round(statistics.mean(acc), 3))

    g = m.generate([seq_plain(it) for it in items], max_new_tokens=10)
    vals = [num_from_text(x) for x in g]
    acc = [vals[i] == items[i]["answer"] for i in range(len(items))]
    print("GEN(plain) acc", round(statistics.mean(acc), 3))
    for it, x, v in list(zip(items, g, vals))[:6]:
        print("   ", it["shown"], "-> true", it["answer"], "gen", repr(x), "parsed", v)


if __name__ == "__main__":
    main()
