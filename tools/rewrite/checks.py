# Objective checks on a rewrite batch: words the game rarely uses, names that are not real labels,
# and text longer than the game's own text in the same slot.  Usage: checks.py ORIG.json NEW.json
import json, re, sys, collections, statistics
from pathlib import Path
TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS)); from game_path import GAME
LINE = re.compile(r'^\s*([\w.\-]+):\d*\s*"(.*)"\s*$')
CAPS = re.compile(r"\b[A-Z][a-z']+(?: (?:of |in |the )?[A-Z][a-z']+)+\b")

def plain(s, concepts=True):  # what the player reads, roughly
    s = re.sub(r"\[concept_(?:spec_)?(\w+)\]", lambda m: m.group(1).replace('_', ' ').title() if concepts else "xx", s)
    s = re.sub(r"\[[^\]]*\]|\$[^$\s]+\$", "Xxxxxxxx", s)
    return re.sub(r"#\w+[ ;]?|#!|@\w+!|\\n", " ", s).strip()

def read(paths):
    d = {}
    for f in paths:
        for line in f.read_text(encoding='utf-8-sig', errors='ignore').splitlines():
            m = LINE.match(line)
            if m: d[m.group(1)] = m.group(2)
    return d

van = read((GAME / "localization/english").rglob("*.yml"))
ours = read([TOOLS.parent / "text/english.yml"])
toks = lambda v: re.findall(r"[a-z']+", plain(v).lower())
words = collections.Counter(w for v in van.values() for w in toks(v))
def bigrams(v):  # word pairs inside one clause, never across a game term or value
    out = []
    for c in re.split(r"[.,;:!?()0-9%]|\bxx\b|xxxxxxxx", plain(v, False).lower()):
        t = re.findall(r"[a-z']+", c); out += zip(t, t[1:])
    return out
STOP = set("a an the of to in on at by for from with as is are was were be been has have had will would could can must may it its they their them we our us this that these those and or but if when while what which who all any some no not more most much less so than then there here".split())
pairs = collections.Counter(p for v in van.values() for p in bigrams(v))
names = collections.Counter(n for v in list(van.values()) + list(ours.values()) for n in CAPS.findall(plain(v)))

def slot(k):
    end = k.rsplit('_', 1)[-1]
    return ('notification' in k, end if end in ('name', 'desc', 'tt', 'title', 'tooltip') else 'other')
lens = collections.defaultdict(list)
for k, v in van.items(): lens[slot(k)].append(len(plain(v)))
limit = {s: sorted(l)[int(len(l) * .95)] for s, l in lens.items() if len(l) >= 20}

orig = json.load(open(sys.argv[1], encoding='utf-8')); new = json.load(open(sys.argv[2], encoding='utf-8'))
bad = 0
for k, t in new.items():
    o, flags = orig[k], []
    ow = set(re.findall(r"[a-z']+", plain(o).lower()))
    rare = sorted({w for w in re.findall(r"[a-z']+", plain(t).lower()) if words[w] < 5 and w not in ow})
    ot = set(bigrams(o))
    odd = [" ".join(p) for p in bigrams(t) if pairs[p] < 2 and p not in ot and all(words[w] >= 5 and w not in STOP for w in p)]
    if odd: flags.append("phrase rare in game: " + ", ".join(odd))
    if rare: flags.append("rare in game: " + ", ".join(f"{w}({words[w]})" for w in rare))
    if re.search(r"\b[a-z]{3,}", plain(t)):  # skip all-title-case titles
        fake = [n for n in CAPS.findall(plain(t, False)) if names[n] < 3 and n not in plain(o)
                and not (len(n.split()) == 2 and names[n.split(' ', 1)[1]] >= 3)]  # sentence-start word + real name
        if fake: flags.append("not a real name: " + ", ".join(fake))
    lim = limit.get(slot(k))
    if lim and len(plain(t)) > max(lim, len(plain(o))):
        flags.append(f"too long: {len(plain(t))} chars, game's limit {lim}, was {len(plain(o))}")
    if flags:
        bad += 1; print(k, "\n  " + "\n  ".join(flags))
print(f"{bad} of {len(new)} flagged; length limits", {("toast " if a else "") + b: v for (a, b), v in limit.items()})
