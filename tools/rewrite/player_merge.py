# Folds the judged player-read fixes (runs/rewrite/player/*/final.json) back into the batch final.json files, copies a fixed
# template string onto every copy of that template, and writes player_ops_K.json for the text editor.
import json, re
from pathlib import Path
RW = Path(__file__).resolve().parents[2] / "runs/rewrite"
DIRS = [RW / "pilot", *sorted((RW / "batches").iterdir())]
VAR = re.compile(r"\[[^\]]*\]|\$[a-z_]+\$|\d+")
skel = lambda t: VAR.sub("\0", t)
load = lambda p: json.loads(p.read_text(encoding="utf-8"))

finals = {d: load(d / "final.json") for d in DIRS}
origs = {d: load(d / "orig.json") for d in DIRS}
home = {k: d for d in DIRS for k in finals[d]}
changed, skipped = {}, []

for pd in sorted((RW / "player").iterdir()):
    if not (pd / "final.json").exists(): continue
    before, after = load(pd / "orig.json"), load(pd / "final.json")
    for rep, new in after.items():
        if new == before[rep]: continue
        changed[rep] = new
        for d in DIRS:  # copies of the same template: same skeleton, other goods, numbers or names
            for k, cur in finals[d].items():
                if k == rep or skel(cur) != skel(before[rep]): continue
                pairs, ok = {}, True
                for a, b in zip(VAR.findall(before[rep]), VAR.findall(cur)):
                    ok &= pairs.setdefault(a, b) == b
                if ok: changed[k] = VAR.sub(lambda m: pairs.get(m[0], m[0]), new)
                else: skipped.append(k)

ops = []
for k, t in changed.items():
    d = home[k]
    bk = d / "final_pre_player.json"
    if not bk.exists(): bk.write_text((d / "final.json").read_text(encoding="utf-8"), encoding="utf-8")
    finals[d][k] = t
    ops.append({"op": "set", "path": f"edits/{k}", "data": {"text": t, "kept": t == origs[d][k], "at": 1796700000000}})
for d in {home[k] for k in changed}:
    (d / "final.json").write_text(json.dumps(finals[d], ensure_ascii=False, indent=1), encoding="utf-8")
for f in RW.glob("player_ops_*.json"): f.unlink()
for i in range(0, len(ops), 50):
    (RW / f"player_ops_{i // 50 + 1}.json").write_text(json.dumps(ops[i:i + 50], ensure_ascii=False), encoding="utf-8")
print(len(ops), "strings changed (with template copies),", len(skipped), "copies skipped:", skipped[:10])
