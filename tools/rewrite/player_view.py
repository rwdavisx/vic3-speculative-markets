# Shows a string the way a player reads it in game: game terms by name, included strings filled in, sample numbers.
#   player_view.py DIR        batch folder -> runs/rewrite/player/<name>/ with orig.json (current text, one copy per template), ctx.json, view.md
#   player_view.py show FILE  print every string of a key -> text JSON file as the player sees it
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
RW = ROOT / "runs/rewrite"
DIRS = lambda: [RW / "pilot", *sorted((RW / "batches").iterdir())]
shape = lambda v: re.sub(r"\[[^\]]*\]", "[X]", re.sub(r"\d+", "N", re.sub(r"\$[a-z_]+\$", "$G$", v)))


def load_loc():
    from game_path import GAME
    loc = {}
    for f in (GAME / "localization/english").rglob("*.yml"):
        for m in re.finditer(r'^\s+([\w.\-]+):\d*\s+"(.*)"\s*$', f.read_text(encoding="utf-8-sig", errors="replace"), re.M):
            loc.setdefault(m[1], m[2])
    for m in re.finditer(r'^ ([\w.\-]+):\d* "(.*)"\s*$', (ROOT / "text/english.yml").read_text(encoding="utf-8"), re.M):
        loc[m[1]] = m[2]
    for d in DIRS():  # text as rewritten so far
        if (d / "final.json").exists(): loc.update(json.loads((d / "final.json").read_text(encoding="utf-8")))
    return loc


NAMES = [("Goods", "Steel"), ("Building", "Steel Mills"), ("Company", "Krupp"), ("Character", "Otto Lindt"),
         ("State", "Silesia"), ("Market", "German market"), ("Country", "Prussia"), ("Bloc", "the Zollverein")]


def data(expr):
    fmt = expr.rsplit("|", 1)[1] if "|" in expr else ""
    if re.search(r"Name|GetAdjective|GetLabel", expr) and not re.search(r"Value|Multiply|Add_|Script", expr):
        return next((n for k, n in NAMES if k in expr), "Prussia")
    if "%" in fmt: return "12%"
    return {"1": "1.5", "2": "0.08", "3": "0.008"}.get(re.sub(r"\D", "", fmt)[:1], "3")


def render(t, loc, depth=0):
    t = t.replace("\\n", "\n")
    t = re.sub(r"#tooltip:\S+", "", t)
    t = re.sub(r"\$TOOLTIP_DELIMITER\$", "────", t)

    def sub_key(m):
        v = loc.get(m[1])
        return render(v, loc, depth + 1) if v is not None and depth < 4 else m[1].replace("_", " ")
    t = re.sub(r"\$([\w.\-]+)(?:\|[\w%+=*]*)?\$", sub_key, t)

    def sub_br(m):
        e = m[1]
        if re.fullmatch(r"concept_\w+", e): return render(loc.get(e, e), loc, depth + 1)
        c = re.match(r"Concept\('(\w+)',\s*'(.*)'\)$", e)
        if c: return render(c[2], loc, depth + 1)
        g = re.match(r"GetConcept\('(\w+)'\)", e)
        if g: return render(loc.get(g[1], g[1]), loc, depth + 1)
        return data(e)
    for _ in range(3):  # nested brackets resolve inside out
        t = re.sub(r"\[([^\[\]]*)\]", sub_br, t)
    t = re.sub(r"#indent_newline:\d+", "\n", t)
    t = re.sub(r"#[A-Za-z_]+(?::\S*)? ?", "", t).replace("#!", "")
    t = re.sub(r"@(\w+)!", r"(\1 icon)", t)
    return re.sub(r"[ \t]+\n", "\n", t)


if __name__ == "__main__":
    loc = load_loc()
    if sys.argv[1] == "show":
        for k, v in json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")).items(): print(f"## {k}\n{render(v, loc)}\n")
        sys.exit()
    d = Path(sys.argv[1]); out = RW / "player" / d.name
    final = json.loads((d / "final.json").read_text(encoding="utf-8"))
    ctx = json.loads((d / "ctx.json").read_text(encoding="utf-8")) if (d / "ctx.json").exists() else {}
    first = {}  # template shape -> first key anywhere, so each template is read once
    for bd in DIRS():
        for k, v in json.loads((bd / "orig.json").read_text(encoding="utf-8")).items(): first.setdefault(shape(v), k)
    orig = json.loads((d / "orig.json").read_text(encoding="utf-8"))
    keep = {k: v for k, v in final.items() if first[shape(orig[k])] == k}
    if not keep: print(0, "strings to read"); sys.exit()
    out.mkdir(parents=True, exist_ok=True)
    (out / "orig.json").write_text(json.dumps(keep, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "ctx.json").write_text(json.dumps({k: ctx.get(k, "") for k in keep}, ensure_ascii=False, indent=1), encoding="utf-8")
    md = [f"## {k}\n({ctx.get(k, '')})\nPLAYER SEES:\n{render(v, loc)}\n\nRAW:\n{v}\n" for k, v in keep.items()]
    (out / "view.md").write_text("\n".join(md), encoding="utf-8")
    print(len(keep), "strings to read,", len(final) - len(keep), "template copies left out")