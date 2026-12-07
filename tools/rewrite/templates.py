# Groups strings that are one template filled in per goods, company or number, so a template is rewritten once
# and applied the same way everywhere.  Usage: templates.py [MIN_GROUP]
import json, re, sys, collections
from pathlib import Path
B = Path(__file__).resolve().parents[2] / "runs/rewrite/batches"
shape = lambda v: re.sub(r"\[[^\]]*\]", "[X]", re.sub(r"\d+", "N", re.sub(r"\$[a-z_]+\$", "$G$", v)))
groups = collections.defaultdict(list)
for d in sorted(B.iterdir()):
    for k, v in json.loads((d / "orig.json").read_text(encoding="utf-8")).items():
        groups[shape(v)].append((d.name, k))
n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
big = sorted(((len(v), t, sorted({b for b, _ in v})) for t, v in groups.items() if len(v) >= n), reverse=True)
print(len(big), "templates cover", sum(c for c, _, _ in big), "of", sum(len(v) for v in groups.values()), "strings")
for c, t, bs in big[:20]: print(f"{c:4} batches {','.join(bs)}  {t[:100]}")
