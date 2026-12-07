# Splits the mod's prose strings into rewrite batches under runs/rewrite/batches/NN/ (orig.json + ctx.json),
# and writes runs/rewrite/vanilla_reference.md, samples of the game's own English.
# Usage: py -3 -B tools/rewrite/plan.py [SKIP_KEYS.json]   (keys already in the text editor's database)
# Pipeline per batch: rewrite.json -> validate.py + checks.py -> blind.py make -> two blind judges -> blind.py tally -> final.json
import json, re, sys, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools")); from game_path import GAME
OUT = ROOT / "runs/rewrite"
LINE = re.compile(r'^\s+([\w.\-]+):\d*\s+"(.*)"\s*$')
tok = re.compile(r"\[[^\]]*\]|\$[^$\s]+\$|#[a-zA-Z_]+[ ;]?|#!|@[a-z_]+!|\\n")
prose = lambda t: len(re.findall(r"[A-Za-z]{2,}", tok.sub(" ", t)))
MAX_N, MAX_CHARS = 100, 25000

van = {}
for f in (GAME / "localization/english").rglob("*.yml"):
    for m in map(LINE.match, f.read_text(encoding="utf-8-sig", errors="replace").splitlines()):
        if m: van[m[1]] = m[2]
random.seed(7)
pick = lambda pat, k: random.sample(sorted(x for x in van if re.search(pat, x) and prose(van[x]) >= 6 and len(van[x]) < 400), k)
ref = {"toasts and notifications": pick(r"^notification_.*_(desc|name|tooltip)$", 25),
       "event descriptions": pick(r"\.\d+\.d$", 12), "event options": pick(r"\.\d+\.[abc]$", 12),
       "concept entries": pick(r"^concept_\w+_desc$", 12), "tooltips": pick(r"(_tt|_tooltip|_desc)$", 25)}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "vanilla_reference.md").write_text("\n".join(f"## {h}\n" + "\n".join(f"- {van[k]}" for k in ks) + "\n" for h, ks in ref.items()), encoding="utf-8")

skip = set(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))) if len(sys.argv) > 1 else set()
rows = json.loads((ROOT / "runs/text_editor/strings.json").read_text(encoding="utf-8"))
todo = [r for r in rows if prose(r[1]) >= 3 and r[0] not in skip]
batches, cur, part = [], [], None
for r in sorted(todo, key=lambda r: r[4]):  # stable: keeps file order inside a part
    size = sum(len(x[1]) for x in cur)
    if cur and ((r[4] != part and (len(cur) >= 40 or size >= 10000)) or len(cur) >= MAX_N or size + len(r[1]) > MAX_CHARS):
        batches.append(cur); cur = []
    cur.append(r); part = r[4]
batches.append(cur)
for i, b in enumerate(batches, 1):
    d = OUT / "batches" / f"{i:02}"; d.mkdir(parents=True, exist_ok=True)
    (d / "orig.json").write_text(json.dumps({r[0]: r[1] for r in b}, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "ctx.json").write_text(json.dumps({r[0]: f"{r[2]}, shows in {r[3]}, part of {r[4]}" for r in b}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(todo), "strings in", len(batches), "batches;", len(skip), "skipped as already in the editor")
for i, b in enumerate(batches, 1): print(f"{i:02} {len(b):3} {sum(len(r[1]) for r in b):6}  {b[0][4]}")
