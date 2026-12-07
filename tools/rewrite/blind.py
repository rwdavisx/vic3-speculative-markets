# Blind A/B judging for one batch folder (runs/rewrite/batches/NN).
#   blind.py make DIR   orig.json + rewrite.json (+ ctx.json) -> pairs.md for the judges, answers.json kept back
#   blind.py make DIR player   the same, but each version shown as the player sees it in game (player_view.render)
#   blind.py tally DIR  answers.json + every vote_*.json -> final.json; a rewrite stays only if the judges net-prefer it
#   blind.py ops DIR [EXISTING.json] [N]  -> ops_N.json chunks of 50 text-editor writes, skipping keys already in the editor
import json, sys, hashlib, re
from pathlib import Path
mode, d = sys.argv[1], Path(sys.argv[2])
load = lambda n: json.loads((d / n).read_text(encoding="utf-8"))
orig = load("orig.json")

def vote(p):  # judges sometimes wrap the JSON in prose or code fences
    t = p.read_text(encoding="utf-8"); return json.loads(t[t.index("{"):t.rindex("}") + 1])

if mode == "make":
    new, ctx = load("rewrite.json"), load("ctx.json") if (d / "ctx.json").exists() else {}
    ans, md = {}, ["Each pair is the same game string written two ways. Markup: [concept_x] is a highlighted game term, "
                   "[SCOPE...] or [Something.GetName] is a name the game fills in, #v 3#! is a highlighted number, "
                   "$X$ inserts another string, \\n is a line break.\n"]
    if sys.argv[3:] == ["player"]:
        sys.path.insert(0, str(Path(__file__).parent)); from player_view import load_loc, render
        loc, show = load_loc(), lambda t: "\n" + render(t, loc).strip() + "\n"
        md = ["Each pair is one game string as the player sees it in game, written two ways. Numbers are sample values.\n"]
    else: show = lambda t: t
    for k in orig:
        if new.get(k, orig[k]) == orig[k]: continue
        flip = hashlib.md5(k.encode()).digest()[0] % 2  # stable shuffle
        a, b = (new[k], orig[k]) if flip else (orig[k], new[k])
        ans[k] = "A" if flip else "B"  # which letter is the rewrite
        md.append(f"## {k}\n({ctx.get(k, '')})\nA: {show(a)}\nB: {show(b)}\n")
    (d / "pairs.md").write_text("\n".join(md), encoding="utf-8")
    (d / "answers.json").write_text(json.dumps(ans, indent=1))
    print(len(ans), "pairs")
elif mode == "tally":
    new, ans = load("rewrite.json"), load("answers.json")
    votes = [vote(p) for p in sorted(d.glob("vote_*.json"))]
    final, kept_new = dict(orig), 0
    for k, letter in ans.items():
        picks = [v.get(k, {}).get("pick", "same") for v in votes]
        score = sum(1 if p == letter else -1 if p in ("A", "B") else 0 for p in picks)
        if score > 0: final[k] = new[k]; kept_new += 1
    (d / "final.json").write_text(json.dumps(final, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(votes)} judges, {len(ans)} rewrites judged, {kept_new} kept, {len(ans) - kept_new} back to original")
else:
    final = load("final.json")
    skip = set(json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))) if len(sys.argv) > 3 else set()
    ops = [{"op": "set", "path": f"edits/{k}", "data": {"text": t, "kept": t == orig[k], "at": 1796700000000}}
           for k, t in final.items() if k not in skip]
    for i in range(0, len(ops), 50):
        (d / f"ops_{i // 50 + 1}.json").write_text(json.dumps(ops[i:i + 50], ensure_ascii=False), encoding="utf-8")
    print(len(ops), "writes in", -(-len(ops) // 50), "files;", len(final) - len(ops), "skipped as already in the editor")
