# Builds the before/after page: runs/rewrite/report/index.html + data.json from every batch's orig.json and final.json
# (plus runs/rewrite/pilot). Strings filled in from one template collapse into one entry with a count.
# Usage: py -3 -B tools/rewrite/report.py
import json, re, shutil, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; RW = ROOT / "runs/rewrite"; OUT = RW / "report"
shape = lambda v: re.sub(r"\[[^\]]*\]", "[X]", re.sub(r"\d+", "N", re.sub(r"\$[a-z_]+\$", "$G$", v)))
import sys; sys.path.insert(0, str(Path(__file__).parent)); from player_view import load_loc, render
loc = load_loc()
ctx_all = {r[0]: (r[3], r[4]) for r in json.loads((ROOT / "runs/text_editor/strings.json").read_text(encoding="utf-8"))}

dirs = [d for d in [RW / "pilot", *sorted((RW / "batches").iterdir())] if (d / "final.json").exists()]
parts = collections.defaultdict(lambda: [0, 0])  # part -> [reviewed, changed]
groups = {}
for d in dirs:
    o = json.loads((d / "orig.json").read_text(encoding="utf-8")); f = json.loads((d / "final.json").read_text(encoding="utf-8"))
    for k, before in o.items():
        where, part = ctx_all.get(k, ("", "Other"))
        parts[part][0] += 1
        after = f.get(k, before)
        if after == before: continue
        parts[part][1] += 1
        g = groups.setdefault((shape(before), shape(after)), {"k": k, "p": part, "w": where, "b": before, "a": after,
                                                                   "pb": render(before, loc).strip(), "pa": render(after, loc).strip(), "n": 0, "keys": []})
        g["n"] += 1; g["keys"].append(k)
items = sorted(groups.values(), key=lambda g: (g["p"], g["k"]))
for g in items:
    if g["n"] == 1: del g["keys"]
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "data.json").write_text(json.dumps({"parts": parts, "items": items}, ensure_ascii=False), encoding="utf-8")
shutil.copy(Path(__file__).with_name("report.html"), OUT / "index.html")
print(len(dirs), "batches,", sum(p[0] for p in parts.values()), "strings reviewed,", sum(p[1] for p in parts.values()), "changed,", len(items), "entries")
