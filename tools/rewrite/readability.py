# Reading-level scores for the mod text before and after the rewrite, beside vanilla's own text.
# Text is scored as the player reads it (player_view.render). Writes runs/rewrite/readability/ with
# scores.json and the plain-text samples (old/new/vanilla) used for the online cross-check.
#   readability.py [OLD_REF]   OLD_REF = git ref holding the old text/english.yml (default b031233~1)
import json, random, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from player_view import ROOT, render, shape
from game_path import GAME
LINE = re.compile(r'^\s*([\w.\-]+):\d*\s*"(.*)"\s*$', re.M)
OUT = ROOT / "runs/rewrite/readability"


def lines(s): return {m[1]: m[2] for m in LINE.finditer(s)}


def syl(w):  # ponytail: vowel-group heuristic, same idea as textstat; online tools are the cross-check
    w = w.lower()
    n = len(re.findall(r"[aeiouy]+", w)) - (w.endswith("e") and not w.endswith(("le", "ee")))
    return max(1, n)


def score(texts):
    sents = [s for t in texts for s in re.split(r"[.!?]+\s|\n+|[.!?]+$", t) if re.search(r"[A-Za-z]", s)]
    words = [w for s in sents for w in re.findall(r"[A-Za-z][A-Za-z']*", s)]
    S, W, Y = len(sents), len(words), sum(map(syl, words))
    return {"strings": len(texts), "sentences": S, "words": W,
            "words_per_sentence": round(W / S, 1), "syllables_per_word": round(Y / W, 2),
            "hard_words_pct": round(100 * sum(syl(w) >= 3 for w in words) / W, 1),
            "flesch_reading_ease": round(206.835 - 1.015 * W / S - 84.6 * Y / W, 1),
            "fk_grade": round(0.39 * W / S + 11.8 * Y / W - 15.59, 1)}


def prose(t): return len(re.findall(r"[A-Za-z]+", t)) >= 6  # same filter on every set: skip names and labels


van = {}
for f in (GAME / "localization/english").rglob("*.yml"):
    for k, v in lines(f.read_text(encoding="utf-8-sig", errors="replace")).items(): van.setdefault(k, v)
old = lines(subprocess.run(["git", "show", f"{sys.argv[1] if len(sys.argv) > 1 else 'b031233~1'}:text/english.yml"],
                           cwd=ROOT, capture_output=True, encoding="utf-8").stdout)
new = lines((ROOT / "text/english.yml").read_text(encoding="utf-8-sig"))
def show(d, ks):
    loc = van if d is van else {**van, **d}  # build once per set, not per string
    return {k: render(d[k], loc).strip() for k in ks}
changed = [k for k in new if k in old and old[k] != new[k]]
sets = {"old (changed strings)": show(old, changed), "new (changed strings)": show(new, changed),
        "old (whole mod)": show(old, old), "new (whole mod)": show(new, new)}
vk = [k for k in van if not k.startswith(("spec_", "SPEC_"))]
sets["vanilla"] = show(van, vk)
raw = {"old (changed strings)": old, "old (whole mod)": old, "new (changed strings)": old, "new (whole mod)": new, "vanilla": van}


def one_per_template(d, src):  # 40 "Buildings making X ..." copies would count 40 times otherwise
    seen, out = set(), {}
    for k, t in d.items():
        if prose(t) and shape(src[k]) not in seen: seen.add(shape(src[k])); out[k] = t
    return out
sets = {n: one_per_template(d, raw[n]) for n, d in sets.items()}
both = sorted(set(sets["old (changed strings)"]) & set(sets["new (changed strings)"]))
sets["old (changed strings)"] = {k: sets["old (changed strings)"][k] for k in both}  # same keys on both sides
sets["new (changed strings)"] = {k: sets["new (changed strings)"][k] for k in both}

OUT.mkdir(parents=True, exist_ok=True)
scores = {n: score(list(d.values())) for n, d in sets.items()}
(OUT / "scores.json").write_text(json.dumps(scores, indent=1), encoding="utf-8")
rng = random.Random(7)  # fixed sample so the online tools see the same text every run
pick = sorted(rng.sample(both, 50))  # ponytail: 50 strings, about 7k chars, small enough to type into a web tool
vpick = rng.sample(sorted(sets["vanilla"]), 50)
end = lambda t: t if t[-1:] in ".!?" else t + "."  # one string never runs into the next as one sentence
for name, d, ks in [("old", sets["old (changed strings)"], pick), ("new", sets["new (changed strings)"], pick),
                    ("vanilla", sets["vanilla"], vpick)]:
    (OUT / f"sample_{name}.txt").write_text("\n\n".join(end(d[k]) for k in ks), encoding="utf-8")
scores.update({f"sample {n}": score((OUT / f"sample_{n}.txt").read_text(encoding="utf-8").split("\n\n"))
               for n in ("old", "new", "vanilla")})
(OUT / "scores.json").write_text(json.dumps(scores, indent=1), encoding="utf-8")
for n, s in scores.items(): print(f"{n:24} {s}")
