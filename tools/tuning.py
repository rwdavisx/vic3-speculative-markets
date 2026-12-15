"""Balance overrides from tools/tuning.json, written by the tuner (tools/tuner.py). Missing or empty file: defaults.

Constants read through get(name, default); the tuner finds them by that call and takes the default from the source."""
import json
import math
import os
import re
import sys
from pathlib import Path

PATH = Path(os.environ.get("SPEC_TUNING") or Path(__file__).resolve().parent / "tuning.json")  # SPEC_TUNING: a sweep's own values
try:
    _VALUES = json.loads(PATH.read_text(encoding="utf-8") or "{}")
except FileNotFoundError:
    if os.environ.get("SPEC_TUNING"):
        raise  # An explicit release or experiment must use its intended settings.
    _VALUES = {}


HOOK = None  # tools/inventory.py: called with each setting's name and value as it is read, for the value to use


def get(name, default):
    v = _VALUES.get(name, default)
    if isinstance(default, dict) and isinstance(v, dict):  # JSON keys are strings: map back onto the default's keys
        v = {k: v.get(str(k), d) for k, d in default.items()}
    if HOOK:
        v = HOOK(name, v)
    return named(name, v) if CONFIG == "all" or name in EXPOSED else v


# ---------- settings a player can edit in the built mod ----------
# A setting in values/config.json keeps its name wherever a generator prints it as it is, and write() puts spec_cfg_<name>
# there instead of the number; common/script_values/00_spec_config.txt then gives it its value. tools/inventory.py config
# proves which settings can be: changing one may move its own line of that file and nothing else in the game's script.
# SPEC_CONFIG: 0 the numbers as they are, 1 (generate.py's) the settings in config.json, all: every one (the proof)
CONFIG = os.environ.get("SPEC_CONFIG") or ("1" if Path(sys.argv[0]).name == "generate.py" else "0")
CONFIG_FILE = "common/script_values/00_spec_config.txt"
DOCS = Path(__file__).resolve().parent / "values/config.json"
EXPOSED = json.loads(DOCS.read_text(encoding="utf-8")) if CONFIG == "1" and DOCS.exists() else {}
USED = {}  # spec_cfg_<name> -> (its setting, its value as printed), as written in the last build
OPEN, MID, CLOSE = "", "", ""
_MARK = re.compile(f"{OPEN}([^{MID}]+){MID}([^{CLOSE}]+){CLOSE}")


class _Named:
    def __format__(self, spec):
        text = self._plain().__format__(spec)
        return f"{OPEN}{self.name}{MID}{text}{CLOSE}" if spec in ("", "g") else text

    def __str__(self):
        return self.__format__("")


class NamedInt(_Named, int):
    def _plain(self):
        return int(self)


class NamedFloat(_Named, float):
    def _plain(self):
        return float(self)


def named(name, v):
    """v with its setting's name on it; a table's numbers each take the name and their key or place."""
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        x = (NamedInt if isinstance(v, int) else NamedFloat)(v)
        x.name = name
        return x
    if type(v) is dict:
        return {k: named(f"{name}_{str(k).replace('-', 'm')}", x) for k, x in v.items()}
    if type(v) in (list, tuple):
        return type(v)(named(f"{name}_{i}", x) for i, x in enumerate(v, 1))
    return v


def plain(text):
    """Text with every named number back to its digits."""
    return _MARK.sub(lambda m: m[2], text) if OPEN in text else text


_TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|#[^\n]*|[{}]|[<>!?]?=|[<>]|[^\s{}=<>!?"#]+')
_FILES = ("common/script_values/", "common/scripted_effects/", "common/scripted_triggers/", "common/on_actions/", "common/scripted_buttons/",
          "common/scripted_guis/", "common/diplomatic_actions/", "common/buildings/", "events/")
# where vanilla's own script puts a script value's name for a number (1.15.2)
_MATH = {"value", "add", "subtract", "multiply", "divide", "min", "max"}
_IN = {"days": {"add_modifier", "set_variable", "set_global_variable", "trigger_event", "cooldown"}, "months": {"add_modifier", "set_variable"},
       "years": {"set_variable"}, "multiplier": {"add_modifier"}, "chance": {"random"}, "add_treasury": None}


def _takes(key, op, parent):
    if op in ("<", ">", "<=", ">=", "!="):
        return True
    if key in _MATH:  # not an iterator's own min and max, nor a weight's modifier
        return parent != "modifier" and not parent.startswith(("ordered_", "every_", "random_", "any_"))
    return key in _IN and (_IN[key] is None or parent in _IN[key])


def resolve(rel, text):
    """A built file's text with each named number as its name where the game reads one there, else as its digits."""
    if OPEN not in text:
        return text
    if not rel.startswith(_FILES):
        return plain(text)
    out, at, stack, key, op, word = [], 0, [], "", "", ""
    for m in _TOKEN.finditer(text):
        t = m[0]
        if t == "{":
            stack.append(key)
            key = op = word = ""
        elif t == "}":
            if stack:
                stack.pop()
            key = op = word = ""
        elif t in ("=", "<", ">", "<=", ">=", "!=", "?="):
            key, op = plain(word), t
        elif t[0] != "#":
            if (k := _MARK.fullmatch(t)) and _takes(key, op, stack[-1] if stack else ""):
                name = "spec_cfg_" + re.sub(r"\W", "_", k[1]).lower()
                if USED.setdefault(name, (k[1], k[2])) != (k[1], k[2]):
                    raise SystemExit(f"{name}: two values, {USED[name]} and {k[2]}")
                out += [plain(text[at:m.start()]), name]
                at = m.end()
            word = t
            if op:
                key = op = ""
    return "".join(out) + plain(text[at:])


def config_text():
    """common/script_values/00_spec_config.txt."""
    import config_file
    return config_file.text(USED, EXPOSED)


def snap(x, whole=False):
    """x on the round grid: steps of 5, 0.5, 0.05 ... by its own size, whole numbers at least 1 apart (the tuner's lab.snap)."""
    if x == 0:
        return x
    step = 5 * 10 ** (math.floor(math.log10(abs(x))) - 1)
    step = max(round(step), 1) if whole else step
    v = round(x / step) * step
    return int(round(v)) if step >= 1 else float(f"{v:.6g}")


def scaled(d, scale, whole=False):
    """A per-temperament table moved as one: each value times scale, back on the grid (whole numbers if whole: weights
    and percents). Scale 1 leaves it as it is."""
    if scale == 1:
        return dict(d)
    return {k: snap(v * scale, whole) for k, v in d.items()}


if __name__ == "__main__":
    _VALUES.update({"A": 2, "B": {"1": -3}})
    assert get("A", 1) == 2 and get("C", 5) == 5 and get("B", {1: 0, 2: 7}) == {1: -3, 2: 7}
    assert scaled({-1: 15, 0: 30, 1: 50}, 1.2, True) == {-1: 20, 0: 35, 1: 60} and scaled({0: 15}, 0.5, True) == {0: 8}
    assert scaled({"0": 8, "1": 9.5}, 1.1) == {"0": 9, "1": 10} and scaled({"0": 8}, 1.2) == {"0": 9.5}
    print("ok")
