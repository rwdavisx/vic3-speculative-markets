"""The mod's settings file, common/script_values/00_spec_config.txt: every setting a player can edit in the built mod, each
with what it does. tuning.py puts the settings' names in the script; tools/inventory.py config proves which ones can be.

py -3 -O -B tools/config_file.py     config_proof.json's editable settings with their words -> tools/values/config.json"""
import json
import re
import textwrap
from pathlib import Path

import config_docs

DIR = Path(__file__).resolve().parent / "values"
HEAD = """Speculative Markets settings

Change a number here and the mod's rules follow it. Nothing else in the mod needs editing.
Each setting says what it does. "Shipped" is the number the mod ships with.
Start a new game or reload the save after a change. Test in a new game first.

- Use a number only: no formulas, no percent signs. 0.25 is 25%.
- Keep the names. Other files read them.
- Texts and tooltips in the game keep showing the shipped numbers.
- The Finance tab and topbar drawings are laid out for the shipped numbers too.
- A mod that holds a copy of this file and loads after Speculative Markets replaces these settings.
- Settings that can't be changed this way are in VALUES.md in the mod's source."""


def tail(setting, name):
    """The part of a table's value that tells it from the others: exch_rank_great_power -> great power."""
    k = re.sub(r"\W", "_", setting).lower()
    return name[len("spec_cfg_"):][len(k):].strip("_").replace("_", " ")


def home(setting, module):
    if setting.startswith("AI_"):
        return config_docs.AI_SECTION
    return next((t for t, _, mods in config_docs.SECTIONS if module in mods), "Other")


def text(used, docs):
    """used: {spec_cfg_<name>: (its leaf's name, its value)} of this build; docs: config.json."""
    rows = {}
    for name, (leaf, value) in used.items():
        key = next((k for k in sorted(docs, key=len, reverse=True) if leaf == k or leaf.startswith(k + "_")), leaf)
        rows.setdefault(key, []).append((name, value))
    out = [f"# {l}".rstrip() for l in HEAD.split("\n")]
    for title, about, _ in (*config_docs.SECTIONS, ("Other", "", ())):
        keys = [k for k in rows if docs.get(k, {}).get("section", "Other") == title]
        if not keys:
            continue
        out += ["", "", f"### {title.upper()}", *([f"# {about}"] if about else [])]
        for k in sorted(keys):
            d = docs.get(k, {})
            out += ["", *(f"# {l}" for l in textwrap.wrap(d.get("words") or k, 110))]
            for name, value in rows[k]:
                which = re.sub(r"^m(?=\d)", "-", tail(k, name))
                out.append(f"{name} = {value}  # shipped {value}" + (f", {which}" if which else ""))
    return "\n".join(out) + "\n"


def words():
    """{setting: {its section, its words}}."""
    import inventory as inv
    where = {}
    for m, rows in inv.declared().items():
        for r in rows:
            for k in r["keys"]:
                where.setdefault(k, m)
    where |= {"EXCH_RIVAL_FLIGHT": "centres"}  # read inside a function
    return {k: {"section": home(k, where.get(k, "")), "words": w} for k, w in config_docs.WORDS.items()}


if __name__ == "__main__":
    ok = json.loads((DIR / "config_proof.json").read_text(encoding="utf-8"))["editable"]
    w = words()
    bare = [k for k in ok if not w.get(k, {}).get("words")]
    if bare:
        raise SystemExit(f"no words for {bare}: add them to config_docs.py")
    (DIR / "config.json").write_text(json.dumps({k: w[k] for k in ok}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(ok)} settings in config.json")
