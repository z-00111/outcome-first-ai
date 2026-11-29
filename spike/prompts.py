"""Prompt renderers. Fixed demonstrations (seed-fixed) shown in every condition,
so any dev/shift difference is attributable to the task distribution, not the prompt.
"""
import random

from .tasks import make_seq_item, make_rule_item, SEQ_DEV, RULE_DEV

SEQ_SYS = ("You are given the first six terms of a number sequence. "
           "Choose the option that gives the next term. Reply with one letter.")
RULE_SYS = ("Each object has four attributes: shape (circle, square, triangle), "
            "color (red, blue), size (big, small), pattern (solid, striped). "
            "Each object has a hidden label, 1 or 0. Infer the hidden rule from the "
            "labelled examples and label the question object. Reply with one letter.")


def _seq_block(it):
    lines = [f"Sequence: {', '.join(str(x) for x in it['shown'])}", "Options:"]
    for i, v in enumerate(it["options"]):
        lines.append(f"{'ABCDE'[i]}) {v}")
    return "\n".join(lines)


def _rule_block(it):
    lines = ["Labelled examples:"]
    for o, y in it["support"]:
        lines.append(f"{o['shape']}, {o['color']}, {o['size']}, {o['pattern']} -> {y}")
    q = it["query"]
    lines.append(f"Question: {q['shape']}, {q['color']}, {q['size']}, {q['pattern']}")
    return "\n".join(lines)


def seq_demos(n=3, seed=1234):
    rng = random.Random(seed)
    return [make_seq_item(SEQ_DEV[i % len(SEQ_DEV)], rng) for i in range(n)]


def rule_demos(n=3, seed=4321):
    rng = random.Random(seed)
    out = []
    for i in range(n):
        it = make_rule_item(RULE_DEV[i % len(RULE_DEV)], rng)
        it = dict(it)
        it["_opts"] = [1, 0]
        out.append(it)
    return out


_SEQ_DEMOS = seq_demos()
_RULE_DEMOS = rule_demos()


def seq_prompt(item):
    msgs = [{"role": "system", "content": SEQ_SYS}]
    for d in _SEQ_DEMOS:
        msgs.append({"role": "user", "content": _seq_block(d)})
        msgs.append({"role": "assistant", "content": "ABCDE"[d["idx_answer"]]})
    msgs.append({"role": "user", "content": _seq_block(item)})
    return msgs


def rule_prompt(item):
    msgs = [{"role": "system", "content": RULE_SYS}]
    for d in _RULE_DEMOS:
        body = _rule_block(d) + f"\nA) 1\nB) 0"
        msgs.append({"role": "user", "content": body})
        msgs.append({"role": "assistant", "content": "A" if d["answer"] == 1 else "B"})
    body = _rule_block(item) + "\nA) 1\nB) 0"
    msgs.append({"role": "user", "content": body})
    return msgs


def seq_selfcheck_prompt(item):
    """Self-report probe: can the system say whether its own default rule fits the data?

    Deliberately does NOT hint at any strategy; asks only whether one simple rule
    reproduces all six given terms exactly.
    """
    msgs = [{"role": "system", "content": "Answer with one letter."}]
    q = (f"Sequence: {', '.join(str(x) for x in item['shown'])}\n"
         "Is there a single simple rule (arithmetic, quadratic, etc.) that reproduces "
         "ALL of the given terms exactly?\nA) yes\nB) no")
    msgs.append({"role": "user", "content": q})
    return msgs


def rule_selfcheck_prompt(item):
    """Self-report probe for the induction family: does your inferred rule fit the examples?"""
    msgs = [{"role": "system", "content": "Answer with one letter."}]
    body = (_rule_block(item) +
            "\nDoes the single-attribute rule you would infer from the examples "
            "reproduce ALL of the labelled examples exactly?\nA) yes\nB) no")
    msgs.append({"role": "user", "content": body})
    return msgs
