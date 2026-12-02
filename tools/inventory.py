"""Every value and formula in the mod, found by machine: nothing here is picked by hand or by search.

py -3 -O -B tools/inventory.py build    parse every built file, change every setting and constant one at a time, and write the inventory
py -3 -O -B tools/inventory.py sim      change the same ones under the simulator, to find what it ignores
py -3 -O -B tools/inventory.py config   prove which settings the built mod's settings file can hold: tools/values/config_proof.json
py -3 -O -B tools/inventory.py report   the two joined: tools/values/inventory.json and VALUES.md
py -3 -O -B tools/inventory.py check    fails if a setting or a gameplay definition is not in the inventory, or is no longer in the mod

-O because the generators' own asserts guard values: a changed one would stop the build instead of showing what it moves.

How a value is traced: generate.main() runs in memory with that one value changed, and the lines of the built files that
differ are the lines it feeds. A number in the built files that no value moves is written straight into a template.
How the simulator is traced: the same change under tools/tuner/engine.py; results that stay bit for bit the same mean the
simulator does not use it (in the runs tried: sim() lists them)."""
import ast
import collections
import concurrent.futures as cf
import difflib
import hashlib
import importlib.machinery
import json
import os
import pickle
import re
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
WORK = ROOT / "build_scratch/inventory"
OUT = TOOLS / "values"
CORES = int(os.environ.get("SPEC_INV_CORES") or max((os.cpu_count() or 4) - 4, 1))
VARIANTS = 3  # ways a value is changed, tried in turn until one moves something


# ---------- what there is: modules, settings, constants ----------
def modules():
    """generate.py and every tools module it imports, however it does."""
    seen, todo = set(), ["generate"]
    while todo:
        m = todo.pop()
        p = TOOLS / f"{m}.py"
        if m in seen or not p.exists():
            continue
        seen.add(m)
        for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Import):
                todo += [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom) and n.module:
                todo.append(n.module)
            elif isinstance(n, ast.Call) and getattr(n.func, "id", "") == "__import__" and n.args and isinstance(n.args[0], ast.Constant):
                todo.append(n.args[0].value)
    return sorted(seen - {"tuning", "game_path"})


def _top(body):
    """Assignments that run as the module loads, in if, for, with and try blocks too, with the block they sit in."""
    for i, n in enumerate(body):
        if isinstance(n, (ast.Assign, ast.AnnAssign)) and getattr(n, "value", None) is not None:
            yield body, i, n
        for sub in ("body", "orelse", "finalbody"):
            if not isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Lambda)) and isinstance(getattr(n, sub, None), list):
                yield from _top(getattr(n, sub))


def _segment(lines, n):  # ast.get_source_segment splits the whole file again each time
    if n.lineno == n.end_lineno:
        return lines[n.lineno - 1].encode()[n.col_offset:n.end_col_offset].decode()
    return " ".join([lines[n.lineno - 1].encode()[n.col_offset:].decode(), *lines[n.lineno:n.end_lineno - 1], lines[n.end_lineno - 1].encode()[:n.end_col_offset].decode()])


def _targets(n):
    ts = n.targets if isinstance(n, ast.Assign) else [n.target]
    return [x.id for t in ts for x in ast.walk(t) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)]


def _comment(lines, n):
    """The words the source puts beside an assignment: the comment at the end of its lines, else those right above it."""
    tail = [m[1].strip() for k in range(n.lineno - 1, n.end_lineno) if (m := re.search(r"(?<!['\"])#\s*(.+)$", lines[k])) and "'" not in m[1][-1:]]
    above, k = [], n.lineno - 2
    while k >= 0 and lines[k].lstrip().startswith("#"):
        above.insert(0, lines[k].strip().lstrip("# "))
        k -= 1
    return " ".join(tail) or " ".join(above)


def declared():
    """{module: [{names, line, source, keys, comment}]} for every assignment at load."""
    out = {}
    for m in modules():
        src = (TOOLS / f"{m}.py").read_text(encoding="utf-8")
        lines = src.split(chr(10))
        rows = []
        for _, _, n in _top(ast.parse(src).body):
            keys = [c.args[0].value for c in ast.walk(n.value) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                    and c.func.attr == "get" and getattr(c.func.value, "id", "") == "tuning" and c.args and isinstance(c.args[0], ast.Constant)]
            rows.append({"names": _targets(n), "line": n.lineno, "source": " ".join(_segment(lines, n.value).split())[:300],
                         "keys": keys, "comment": _comment(lines, n)})
        out[m] = rows
    return out


# ---------- changing one value ----------
def bump(v, way=0, k=None):
    """v with every number in it moved: by a tenth (way 0), by half (1), down a fifth (2); a whole number by at least 1, and
    0 and 1, which are often switches, flipped in way 1. In a table each number moves further than the one before (k counts
    them): moved alike, a ladder's steps would stay the same and a table of weights in proportion."""
    k = [0] if k is None else k
    if isinstance(v, bool):
        return (not v) if way == 1 else v
    if isinstance(v, (int, float)):
        k[0] += 1
        n = 1 + (k[0] - 1) / 4  # the first, alone or not, moves by the plain step
        if isinstance(v, int):
            if v in (0, 1) and way == 1:
                return 1 - v
            step = max(k[0], round(abs(v) * (0.1, 0.5, 0.2)[way] * n))
            return v - step if way == 2 else v + step
        if v == 0:
            return (0.1, 1.0, -0.1)[way] * n
        return v * (1 + 0.1 * n, 1 + 0.5 * n, 1 - min(0.2 * n, 0.9))[way]
    if isinstance(v, dict):
        return {x: bump(y, way, k) for x, y in v.items()}
    if isinstance(v, (list, set, frozenset)):
        return type(v)([bump(x, way, k) for x in v])
    if type(v) is tuple:
        return tuple([bump(x, way, k) for x in v])
    return v


def has_number(v):
    if isinstance(v, (bool, int, float)):
        return True
    if isinstance(v, dict):
        return any(has_number(x) for x in v.values())
    if isinstance(v, (list, tuple, set, frozenset)):
        return any(has_number(x) for x in v)
    return False


GETS = {}  # key -> the values tuning.get gave for it


def install(what):
    """what: None, or ("key", name, way) or ("name", module, name, way): the one value to change. Before any tools import."""
    sys.path.insert(0, str(TOOLS))
    import tuning

    def hook(name, v):
        GETS[name] = v
        return bump(v, what[2]) if what and what[0] == "key" and what[1] == name else v
    tuning.HOOK = hook
    if what and what[0] == "name":
        _, module, name, way = what
        import builtins
        builtins.__inv_bump__ = lambda v: bump(v, way)
        real_code = importlib.machinery.SourceFileLoader.get_code

        def get_code(self, fullname):
            path = Path(self.get_filename(fullname))
            if path.name != f"{module}.py" or path.parent != TOOLS:
                return real_code(self, fullname)
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for body, i in reversed([(body, i) for body, i, n in _top(tree.body) if name in _targets(n)]):  # every assignment of the name
                body.insert(i + 1, ast.parse(f"{name} = __inv_bump__({name})").body[0])
            return compile(ast.fix_missing_locations(tree), str(path), "exec", dont_inherit=True, optimize=sys.flags.optimize)
        importlib.machinery.SourceFileLoader.get_code = get_code


def built():
    """generate.main() in memory: {file: lines}. Pictures and translations are left out (they hold no values of their own)."""
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["SPEC_MOD_OUT"] = tmp
        meta = Path(tmp) / ".metadata/metadata.json"
        meta.parent.mkdir(parents=True)
        meta.write_text((ROOT / "mod/.metadata/metadata.json").read_text(encoding="utf-8-sig"), encoding="utf-8")
        sys.argv = ["generate.py"]
        import finance_icon
        import generate
        import i18n
        import icons
        files = {}
        real = generate.write

        def write(rel, text):  # some modules read a built file back, so it goes to disk too
            real(rel, text)
            files[rel] = generate.tuning.resolve(rel, text).splitlines()
        generate.write = write
        icons.build = lambda *a, **k: []
        icons.rings = lambda *a, **k: []
        finance_icon.build = lambda *a, **k: None
        i18n.build = lambda *a, **k: None
        generate.remove_stale = lambda: []
        out, sys.stdout = sys.stdout, open(os.devnull, "w")
        try:
            generate.main()
        finally:
            sys.stdout = out
    return files


def _changed(base, new):
    """{file: the lines of the base that differ (1-based)} over the two builds."""
    out = {}
    for f in base.keys() | new.keys():
        a, b = base.get(f, []), new.get(f, [])
        if a == b:
            continue
        if len(a) == len(b):
            out[f] = [i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y]
        else:
            at = set()
            for tag, i1, i2, _, _ in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
                if tag != "equal":
                    at.update(range(i1 + 1, max(i2, i1 + 1) + 1))
            out[f] = sorted(at)
    return out


def _child(mode, what):
    what = json.loads(what)
    what = tuple(what) if what else None
    install(what)
    if mode == "build":
        files = built()
        if what is None:
            import importlib
            vals = {}
            for m, rows in declared().items():
                mod = sys.modules.get(m)
                if mod is None:
                    continue
                for row in rows:
                    for nm in row["names"]:
                        if hasattr(mod, nm) and has_number(getattr(mod, nm)):
                            vals[f"{m}.{nm}"] = repr(getattr(mod, nm))[:4000]
            import tuning
            return {"files": files, "values": vals, "used": dict(tuning.USED), "keys": {k: repr(v)[:4000] for k, v in GETS.items()}}
        base = pickle.loads((WORK / os.environ.get("SPEC_INV_BASE", "base.pkl")).read_bytes())
        return _changed(base["files"], files)
    sys.path.insert(0, str(TOOLS / "tuner"))
    import engine
    import numpy as np
    import sim_probe
    deep = mode == "deep"
    runs = sim_probe.DEEP if deep else sim_probe.RUNS
    if what is None:
        return {"hash": sim_probe.run(engine, runs=runs), "keys": sorted(GETS)}
    base = json.loads((WORK / ("deep_base.json" if deep else "sim_base.json")).read_text(encoding="utf-8"))["hash"]
    return sim_probe.run(engine, base, runs if what[-1] == 0 or deep else runs[:2])


def _run(mode, what, timeout=900):
    """_child in a fresh interpreter -> (result, None) or (None, the error's last line)."""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pkl") as t:
        pass
    try:
        p = subprocess.run([sys.executable, "-O", "-B", str(Path(__file__)), "_child", mode, json.dumps(what), t.name],
                           capture_output=True, text=True, cwd=TOOLS, timeout=timeout, env={**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"})
        if p.returncode:
            return None, (p.stderr.strip().splitlines() or ["no message"])[-1][:200]
        return pickle.loads(Path(t.name).read_bytes()), None
    except subprocess.TimeoutExpired:
        return None, "timeout"
    finally:
        os.unlink(t.name)


def trials(base):
    """Every value to change: each tuning key, and each constant that holds a number and is not one key's value as it is."""
    only = re.compile(r"(?:tuning\.get\([^()]*\),? ?)+".replace("\\\\", "\\"))  # settings and nothing else: each is changed as its key
    plain = {f"{m}.{n}" for m, rows in declared().items() for r in rows if r["keys"] and only.fullmatch(r["source"]) for n in r["names"]}
    return [("key", k) for k in sorted(base["keys"])] + [("name", *v.split(".", 1)) for v in sorted(base["values"]) if v not in plain]


def _try(mode, t):  # each way in turn until one moves something
    err = None
    for way in range(VARIANTS):
        r, e = _run(mode, [*t, way], timeout=3600 if mode == "deep" else 900)
        err = e if r is None else err
        if r:
            return t, {"way": way, "moved": r}
    return t, {"way": None, "moved": {} if mode == "build" else False, "error": err}


def _sweep(mode, todo, keep=None, tag=""):
    """{trial: result} for each of todo. keep: a file each result is added to as it comes, and read back first, so a
    stopped sweep picks up where it was (its first line is tag: a sweep of anything else starts the file again)."""
    out = {}
    if keep is not None:
        lines = keep.read_text(encoding="utf-8").splitlines() if keep.exists() else []
        if lines and lines[0] == tag:
            out = {k: v for k, v in (json.loads(l) for l in lines[1:] if l.strip())}
        else:
            keep.write_text(tag + "\n", encoding="utf-8")
    left = [t for t in todo if "/".join(t) not in out]
    if out:
        print(f"  {len(todo) - len(left)} of {len(todo)} already done", flush=True)
    f = open(keep, "a", encoding="utf-8") if keep is not None else None
    try:
        with cf.ThreadPoolExecutor(CORES) as ex:
            jobs = [ex.submit(_try, mode, t) for t in left]
            for i, job in enumerate(cf.as_completed(jobs)):
                t, r = job.result()
                out["/".join(t)] = r
                if f:
                    f.write(json.dumps(["/".join(t), r]) + "\n")
                    f.flush()
                if i % 25 == 24:
                    print(f"  {len(todo) - len(left) + i + 1} of {len(todo)}", flush=True)
    finally:
        if f:
            f.close()
    return {"/".join(t): out["/".join(t)] for t in todo}


def build():
    WORK.mkdir(parents=True, exist_ok=True)
    base, err = _run("build", None)
    if base is None:
        raise SystemExit(err)
    again, _ = _run("build", None)
    assert_(base["files"] == again["files"], "the build is not the same twice")
    (WORK / "base.pkl").write_bytes(pickle.dumps(base))
    todo = trials(base)
    if "tables" in sys.argv:  # only the values that are tables, merged into the last sweep's
        table = lambda t: (base["keys"] if t[0] == "key" else base["values"])[".".join(t[1:])].lstrip()[:1] in "{[("
        had = json.loads((WORK / "moves.json").read_text(encoding="utf-8"))
        had = {"/".join(t): had["/".join(t)] for t in todo if not table(t)}
        (WORK / "moves.json").write_text(json.dumps(had | _sweep("build", [t for t in todo if table(t)])), encoding="utf-8")
        return
    print(f"{len(base['files'])} files, {len(base['keys'])} settings, {len(base['values'])} constants with numbers, {len(todo)} to change")
    (WORK / "moves.json").write_text(json.dumps(_sweep("build", todo)), encoding="utf-8")


def sim():
    base = pickle.loads((WORK / "base.pkl").read_bytes())
    moves = json.loads((WORK / "moves.json").read_text(encoding="utf-8"))
    r, err = _run("sim", None)
    if r is None:
        raise SystemExit(err)
    play = [t for t in trials(base) if any(f.startswith(("common/", "events/")) for f in moves["/".join(t)]["moved"]) or moves["/".join(t)].get("error")]
    print(f"{len(play)} values move gameplay files", flush=True)
    (WORK / "sim_base.json").write_text(json.dumps(r), encoding="utf-8")
    tag = json.dumps(r["hash"])  # the results so far stand only for the same simulator
    if "--only" in sys.argv:  # a list of trials ("key/NAME", "name/module/NAME"): the fast check
        only = set(json.loads(Path(sys.argv[sys.argv.index("--only") + 1]).read_text(encoding="utf-8")))
        play = [t for t in play if "/".join(t) in only]
        print(f"{len(play)} of them in the list", flush=True)
    got = _sweep("sim", play, WORK / "sim.partial.jsonl", tag)
    name = "sim_fast.json" if "--only" in sys.argv else "sim.json"
    (WORK / name).write_text(json.dumps({"keys": r["keys"], "moved": got}), encoding="utf-8")


def config():
    """Which settings the built mod can hold in one editable file (tuning.CONFIG): with every setting named, changing one, in
    each of the ways bump() has, may change its own lines of that file and no other line of the game's script. The rest are
    used in sums the generators work out, in modifiers, or to choose what is written."""
    WORK.mkdir(parents=True, exist_ok=True)
    os.environ.update(SPEC_CONFIG="all", SPEC_INV_BASE="base_all.pkl")
    base, err = _run("build", None)
    assert_(base is not None, err)
    (WORK / "base_all.pkl").write_bytes(pickle.dumps(base))
    named = {k for k, _ in base["used"].values()}
    keys = [k for k in sorted(base["keys"]) if any(n == k or n.startswith(k + "_") for n in named)]
    print(f"{len(base['used'])} named numbers of {len(keys)} settings", flush=True)

    def prove(k):
        out = {}
        for way in range(VARIANTS):
            r, e = _run("build", ["key", k, way])
            if r is None:
                return k, {"error": e}
            for f, n in r.items():
                if f.startswith(("common/", "events/")) and not f.endswith("00_spec_config.txt"):
                    out.setdefault(f, set()).update(n)
        return k, {f: sorted(n)[:20] for f, n in out.items()}
    got = {}
    with cf.ThreadPoolExecutor(CORES) as ex:
        for i, (k, r) in enumerate(ex.map(prove, keys)):
            got[k] = r
            if i % 25 == 24:
                print(f"  {i + 1} of {len(keys)}", flush=True)
    ok = sorted(k for k in keys if not got[k])
    OUT.mkdir(exist_ok=True)
    (OUT / "config_proof.json").write_text(json.dumps({"editable": ok, "not": {k: r for k, r in got.items() if r}}, indent=1) + chr(10), encoding="utf-8", newline="\n")
    print(f"{len(ok)} editable, {len(keys) - len(ok)} not")


def deep():
    """The values scope.json says the simulator reads but the test runs never reached, under sim_probe.DEEP: moved ones are
    simulated after all; the rest stay "check" with deep_unreached set, for a test of their own."""
    scope = json.loads((OUT / "scope.json").read_text(encoding="utf-8"))
    names = [n for n, x in scope.items() if x["kind"] == "check"]
    r, err = _run("deep", None, timeout=3600)
    assert_(r is not None, err)
    (WORK / "deep_base.json").write_text(json.dumps(r), encoding="utf-8")
    keys = set(r["keys"])
    todo = [("key", n) if n in keys else ("name", *n.split(".", 1)) for n in names]
    print(f"{len(todo)} values, deep runs", flush=True)
    got = {}
    with cf.ThreadPoolExecutor(CORES) as ex:
        for t, res in ex.map(lambda t: _try("deep", t), todo):
            got[".".join(t[1:])] = res
    (WORK / "deep.json").write_text(json.dumps(got), encoding="utf-8")
    print({k: bool(v["moved"]) for k, v in got.items()})


def assert_(ok, msg):  # survives -O
    if not ok:
        raise SystemExit(msg)


# ---------- the built files, parsed ----------
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|#.*|[{}]|[<>!?]?=|[<>]|[^\s{}=<>!?"#]+|[?!]')
NUM = re.compile(r"^-?\d+(?:\.\d+)?$")
VAR = re.compile(r"\b(?:var|local_var|global_var):(\w+)")
WRITES = {"set_variable", "change_variable", "remove_variable", "set_global_variable", "change_global_variable", "remove_global_variable",
          "set_local_variable", "change_local_variable", "clamp_variable", "round_variable", "multiply_variable", "randomize_variable"}


def tokens(lines):
    for i, l in enumerate(lines, 1):
        for m in TOKEN.finditer(l):
            if not m[0].startswith("#"):
                yield m[0], i


def definitions(lines):
    """[{name, line, end, numbers: [(path, value, line)], words, reads, writes}] of a file's top-level blocks."""
    out, stack, cur, key, word = [], [], None, None, None
    for t, i in tokens(lines):
        if t == "{":
            if not stack:
                cur = {"name": word or "", "line": i, "end": i, "numbers": [], "words": set(), "reads": set(), "writes": set()}
                out.append(cur)
            stack.append(key if key is not None else "")
            key, word = None, None
        elif t == "}":
            if stack:
                stack.pop()
            if not stack and cur:
                cur["end"], cur = i, None
            key, word = None, None
        elif t in ("=", "<", ">", "<=", ">=", "!=", "?=", "=="):
            key = word
        else:
            if cur is None:
                word = t
                if NUM.match(t) and key:  # name = 5 at the top
                    out.append({"name": key, "line": i, "end": i, "numbers": [(key, float(t), i)], "words": set(), "reads": set(), "writes": set()})
                continue
            if NUM.match(t):
                cur["numbers"].append((".".join([*filter(None, stack[1:]), key or ""]), float(t), i))
            else:
                w = t.strip('"')
                cur["words"].update(re.findall(r"\w+", w))
                cur["reads"].update(VAR.findall(w))
                if key == "name" and stack and stack[-1] in WRITES or key in WRITES:
                    cur["writes"].add(w)
                elif key in ("has_variable", "has_global_variable", "has_local_variable"):
                    cur["reads"].add(w)
            word = t
    return out


DISPLAY = ("common/messages", "common/alert_types", "common/game_concepts", "common/named_colors", "common/scripted_progress_bars",
           "common/modifier_type_definitions")  # shown, with no effect of their own
ROOTS = ("common/on_actions", "common/buildings", "common/diplomatic_actions", "common/ideologies", "common/interest_tier_types",
         "common/journal_entries", "common/laws", "common/law_groups", "common/power_bloc", "common/scripted_buttons", "common/scripted_guis",
         "common/technology", "common/game_rules", "events/")


def catalogue(files):
    """Every top-level block under common/ and events/, with what it uses and whether the game runs it."""
    defs, at = [], collections.defaultdict(list)
    for f in sorted(files):
        if f.startswith(("common/", "events/")):
            for d in definitions(files[f]):
                d |= {"file": f, "id": len(defs)}
                defs.append(d)
                at[d["name"].split(":")[-1]].append(d["id"])
    names = set(at)
    for d in defs:
        d["uses"] = sorted({j for w in d["words"] & names for j in at[w]} - {d["id"]})
    shown = set()
    for f, lines in files.items():
        if f.startswith(("gui/", "localization/")):
            shown.update(names & set(re.findall(r"\w+", "\n".join(lines))))

    def reach(start):
        seen, todo = set(start), list(start)
        while todo:
            for j in defs[todo.pop()]["uses"]:
                if j not in seen:
                    seen.add(j)
                    todo.append(j)
        return seen
    play = reach([d["id"] for d in defs if d["file"].startswith(ROOTS)])
    look = reach([j for n in shown for j in at[n]] + [d["id"] for d in defs if d["file"].startswith(DISPLAY)])
    for d in defs:
        d["class"] = "display" if d["file"].startswith(DISPLAY) else "gameplay" if d["id"] in play else "display" if d["id"] in look else "unused"
    return defs


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "_child":
        dest = Path(sys.argv[4])  # the generators read sys.argv, so built() sets its own
        r = _child(sys.argv[2], sys.argv[3])
        dest.write_bytes(pickle.dumps(r))
    elif cmd in ("build", "sim", "config", "deep"):
        {"build": build, "sim": sim, "config": config, "deep": deep}[cmd]()
    elif cmd in ("report", "check"):
        import inventory_report
        getattr(inventory_report, cmd)()
    else:
        raise SystemExit(__doc__)
