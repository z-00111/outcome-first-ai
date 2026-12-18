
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
