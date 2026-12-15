"""The English text, written by hand: text/english.yml wins over the generators for every key it holds.

The first build copies every generated string into it. Later builds append new keys at the end, and when a generator
changes a key's text (a balance number, say), its new wording goes once in a `# generator now says` line above that
key, for you to fold in and delete. Nothing written by hand is overwritten.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE, BASE = ROOT / "text/english.yml", ROOT / "text/english_base.json"  # BASE: generated text each key was written over
LINE = re.compile(r'^ ([A-Za-z0-9_.\-]+):(\d*) "(.*)"\s*$')
NOTE = "# generator now says: "


def apply(english, log=print, *, record=True):
    """Keep editorial changes. A tuning variant must leave the shared sources alone.

    With record=False, an unedited key follows the variant's generated text
    (including tooltips and formulas), even when the ordinary build differs.
    """
    gen = {m[1]: m[3] for m in map(LINE.match, english.splitlines()) if m}
    if not FILE.exists():
        if not record:
            return english
        FILE.parent.mkdir(exist_ok=True)
        FILE.write_text(english, encoding="utf-8")
        BASE.write_text(json.dumps(gen, ensure_ascii=False, indent=0), encoding="utf-8")
        return english
    base = json.loads(BASE.read_text(encoding="utf-8"))
    out, hand, changed = [], {}, 0
    for line in FILE.read_text(encoding="utf-8").splitlines():
        m = LINE.match(line)
        if m:
            if record or m[3] != base.get(m[1]):
                hand[m[1]] = m[3]
            if m[1] in gen and gen[m[1]] != base.get(m[1]):  # noted once; delete the note when the text is updated
                out.append(NOTE + gen[m[1]])
                base[m[1]] = gen[m[1]]
                changed += 1
        out.append(line)
    if not record:
        return _render(english, hand)
    new = [k for k in gen if k not in hand]
    out += [f' {k}: "{gen[k]}"' for k in new]
    for k in new:
        base[k] = gen[k]
    FILE.write_text("\n".join(out) + "\n", encoding="utf-8")
    BASE.write_text(json.dumps(base, ensure_ascii=False, indent=0), encoding="utf-8")
    gone = [k for k in hand if k not in gen]
    log(f"text/english.yml: {len(hand)} strings, {len(new)} new, {changed} the generator has since changed, {len(gone)} no longer used")
    return _render(english, hand)


def _render(english, hand):
    return "\n".join(f' {m[1]}:{m[2]} "{hand[m[1]]}"' if (m := LINE.match(l)) and m[1] in hand else l
                     for l in english.splitlines()) + "\n"
