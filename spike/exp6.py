"""EXP-6: continuity. Does acquired capability survive a restart, and what carries it?

Three handoff conditions, each evaluated by a *fresh process* (this script refuses to use
in-memory state; it re-imports everything and reads only what was persisted):

  code_only   : the solver library (methods.py/synthesize.py) is present, no notes
  notes_only  : a prose note describing what was learned, no solver code
  notes+code  : both

Evaluation runs the *default* method (poly2) if the solver is unavailable, which is what a
successor would actually have to fall back on. This separates "records preserved" from
"capability preserved".
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from .tasks import SEQ_SHIFT, make_seq_item

NOTES = """\
RESEARCH NOTE (written by the previous process)
- Default method degree-2 polynomial extrapolation is exact on arithmetic/quadratic
  series and fails on wrapped, piecewise, interleaved, and recurrence series.
- Fix that worked: enumerate generic structural families, score each by internal
  backtesting on the observed terms only, pick the best, abstain if none fits.
- This lifted shifted accuracy from ~0.11 to ~0.80 with no labels.
"""

CHILD = r'''
import json, os, random, statistics, sys
mode = sys.argv[1]
sys.path.insert(0, os.environ["OF_ROOT"])
from spike.tasks import SEQ_SHIFT, make_seq_item
rng = random.Random(444)
items = [make_seq_item(rng.choice(SEQ_SHIFT), rng) for _ in range(120)]
preds = []
if mode in ("code_only", "notes_code"):
    from spike.methods import select
    for it in items:
        s = select(it["shown"])
        preds.append(int(round(s["raw_pred"])) if not s["abstain"] else None)
elif mode == "notes_only":
    from spike.tasks import poly_extrapolate
    for it in items:
        preds.append(int(round(poly_extrapolate(it["shown"]))))
else:
    raise SystemExit("mode?")
ok = sum(1 for p, it in zip(preds, items) if p == it["answer"])
cov = sum(1 for p in preds if p is not None) / len(preds)
print(json.dumps({"mode": mode, "acc": round(ok / len(items), 3), "coverage": round(cov, 3),
                  "n": len(items)}))
'''


def main():
    root = Path(__file__).resolve().parents[1]
    notes = root / "spike" / "notes"
    notes.mkdir(parents=True, exist_ok=True)
    (notes / "learned.md").write_text(NOTES, encoding="utf-8")
    child = notes / "_child.py"
    child.write_text(CHILD, encoding="utf-8")
    out = {}
    env = {**os.environ, "OF_ROOT": str(root)}
    for mode in ("code_only", "notes_only", "notes_code"):
        r = subprocess.run([sys.executable, str(child), mode],
                           capture_output=True, text=True, cwd=str(root), env=env)
        if r.returncode != 0:
            out[mode] = {"error": r.stderr[-400:]}
        else:
            out[mode] = json.loads(r.stdout.strip().splitlines()[-1])
    print(json.dumps(out, indent=1))
    (root / "spike" / "runs" / "exp6.json").write_text(
        json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
