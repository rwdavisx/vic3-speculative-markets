"""inventory.py's report and check: the traced values joined with the parsed files and the simulator's answers.

report  writes tools/values/inventory.json (everything) and VALUES.md (one row a value, by module)
check   fails when the mod has a setting, a constant or a gameplay definition the inventory lacks, or the reverse"""
import collections
import json
import pickle
import re

import inventory as inv
from config_docs import WORDS

JSON = inv.OUT / "inventory.json"
MD = inv.ROOT / "VALUES.md"
SCOPE = inv.OUT / "scope.json"  # by hand: values the simulator leaves out on purpose, {value or "module.*": why}
GAME = ("common/", "events/")
# constants made settings (module.NAME -> KEY): a simulator run from before they were keeps the old names
RENAMED = json.loads((inv.OUT / "renamed.json").read_text(encoding="utf-8")) if (inv.OUT / "renamed.json").exists() else {}
OLD = {k: "name/" + m.replace(".", "/", 1) for m, k in json.loads((inv.OUT / "renamed.json").read_text(encoding="utf-8")).items()} if (inv.OUT / "renamed.json").exists() else {}


def family(name, goods):
    """A definition's name with its good, so the same formula written once a good counts once."""
    for w in goods:
        if re.search(rf"(?:^|_){w}(?:_|$)", name):
            return re.sub(rf"(^|_){w}(?=_|$)", r"\1<good>", name)
    return name


def join():
    base = pickle.loads((inv.WORK / "base.pkl").read_bytes())
    moves = json.loads((inv.WORK / "moves.json").read_text(encoding="utf-8"))
    simf = inv.WORK / "sim.json"
    sim = json.loads(simf.read_text(encoding="utf-8")) if simf.exists() else {"keys": [], "moved": {}}
    deepf = inv.WORK / "deep.json"
    deep = json.loads(deepf.read_text(encoding="utf-8")) if deepf.exists() else {}
    deep |= {RENAMED[k]: v for k, v in deep.items() if k in RENAMED}
    defs = inv.catalogue(base["files"])
    import sys
    sys.path.insert(0, str(inv.TOOLS))
    import generate
    goods = sorted({w.lower() for w in generate.GOODS}, key=len, reverse=True)
    at = collections.defaultdict(list)  # file -> its definitions, to find a line's
    for d in defs:
        at[d["file"]].append(d)
    words = {}  # (module, name) or key -> where the source declares it
    for m, rows in inv.declared().items():
        for r in rows:
            for k in r["keys"]:
                words.setdefault(("key", k), []).append((m, r))
            for n in r["names"]:
                words.setdefault(("name", f"{m}.{n}"), []).append((m, r))
    values, fed = [], collections.defaultdict(set)  # definition id -> the values that feed it
    touched = collections.defaultdict(set)  # (file, line) -> the values that move it
    for t, r in moves.items():
        kind, name = t.split("/")[0], ".".join(t.split("/")[1:])
        moved = r["moved"]
        ids = set()
        for f, lines in moved.items():
            for n in lines:
                touched[f, n].add(name)
            if f.startswith(GAME):
                hit = set(lines)
                ids |= {d["id"] for d in at.get(f, []) if any(d["line"] <= n <= d["end"] for n in hit)}
        for i in ids:
            fed[i].add(name)
        play = sorted({family(defs[i]["name"], goods) for i in ids if defs[i]["class"] == "gameplay"})
        spot = words.get((kind, name), [])
        s = sim["moved"].get(t) or sim["moved"].get(OLD.get(name, ""))
        if s is not None and not s["moved"] and deep.get(name, {}).get("moved"):  # the deep runs reached it
            s = deep[name]
        values.append({"name": name, "kind": "setting" if kind == "key" else "constant",
                       "module": spot[0][0] if spot else (name.split(".")[0] if kind == "name" else ""),
                       "as": spot[0][1]["names"][0] if spot and kind == "key" else "", "line": spot[0][1]["line"] if spot else None,
                       "value": base["keys" if kind == "key" else "values"][name], "source": spot[0][1]["source"] if spot else "",
                       "doc": WORDS.get(name) or next((x[1]["comment"] for x in spot if x[1]["comment"]), ""),
                       "derived": kind == "name" and bool(spot) and not re.search(r"(?<![\w.])\d", spot[0][1]["source"]),
                       "lines": {f: len(l) for f, l in sorted(moved.items())}, "feeds": play,
                       "shown": any(f.startswith(("gui/", "localization/")) for f in moved),
                       "error": r.get("error"),
                       "simulated": None if s is None else bool(s["moved"]), "sim_error": s.get("error") if s else None})
    for v in values:
        v["status"] = ("guarded" if not v["lines"] and v["error"] else "no effect" if not v["lines"] else "display" if not v["feeds"]
                       else "simulated" if v["simulated"] else "unknown" if v["simulated"] is None or v["sim_error"] else "game only")
    stat = {v["name"]: v["status"] for v in values}
    fams = {}
    for d in defs:
        f = fams.setdefault((d["file"], family(d["name"], goods)), {"name": family(d["name"], goods), "file": d["file"], "line": d["line"], "class": set(),
                                                                      "copies": 0, "values": set(), "numbers": 0, "fixed": collections.Counter(), "reads": set(), "writes": set()})
        f["copies"] += 1
        f["class"].add(d["class"])
        f["values"] |= fed[d["id"]]
        f["numbers"] += len(d["numbers"])
        f["reads"] |= d["reads"]
        f["writes"] |= d["writes"]
        for path, x, n in d["numbers"]:
            if not touched.get((d["file"], n)):
                f["fixed"][f"{path}={x:g}"] += 1
    out = []
    for f in fams.values():
        st = {stat[v] for v in f["values"]}
        f["class"] = next(c for c in ("gameplay", "display", "unused") if c in f["class"])
        f["status"] = ("no values" if not st - {"display", "no effect"} else "simulated" if st <= {"simulated", "display"} else "partly" if "simulated" in st
                       else "unknown" if "unknown" in st else "game only")
        f["values"], f["reads"], f["writes"] = sorted(f["values"]), sorted(f["reads"]), sorted(f["writes"])
        f["fixed"] = dict(f["fixed"].most_common(40))
        out.append(f)
    return {"values": sorted(values, key=lambda v: (v["module"], v["line"] or 0, v["name"])), "formulas": sorted(out, key=lambda f: (f["file"], f["line"])),
            "keys_seen_by_simulator": sim["keys"], "files": sorted(base["files"])}


def scope(v, sc):
    return sc.get(v["name"]) or sc.get(f"{v['module']}.{v['as']}") or sc.get(f"{v['module']}.*") or ""


def report():
    inv.OUT.mkdir(exist_ok=True)
    d = join()
    JSON.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    sc = json.loads(SCOPE.read_text(encoding="utf-8")) if SCOPE.exists() else {}
    n = collections.Counter(v["status"] for v in d["values"])
    fc = collections.Counter((f["class"], f["status"]) for f in d["formulas"])
    cfg = json.loads((inv.OUT / "config.json").read_text(encoding="utf-8")) if (inv.OUT / "config.json").exists() else {}
    L = ["# Every value in the mod", "", "Written by `tools/inventory.py report`; don't edit it. Each value was changed on its own, the mod rebuilt and compared, "
         "and the simulator rerun. **Simulated**: the simulator's results change with it. **Game only**: it changes the game's rules, "
         "and no simulator run changed. **Display**: only texts, the interface or messages use it. **In the mod's settings file**: "
         "a player can change it in common/script_values/00_spec_config.txt (tools/config_file.py); the others only here, in the generators.", "",
         "| | Values |", "|---|---|", *(f"| {k} | {c} |" for k, c in n.most_common()), ""]
    for m in sorted({v["module"] for v in d["values"]}):
        rows = [v for v in d["values"] if v["module"] == m and v["status"] not in ("no effect",)]
        if not rows:
            continue
        L += [f"## {m or 'set inside a function'}", "", "| Value | Now | What it is | Feeds | Status | In the mod's settings file |", "|---|---|---|---|---|---|"]
        for v in rows:
            cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
            feeds = ", ".join(v["feeds"][:4]) + (f" and {len(v['feeds']) - 4} more" if len(v["feeds"]) > 4 else "")
            why = scope(v, sc)
            L.append(f"| `{cell(v['name'])}` | {cell(v['value'][:60])} | {cell(v['doc'][:200])} | {cell(feeds)} | {v['status']}{': ' + cell(why) if why else ''} | {'yes' if v['name'] in cfg else ''} |")
        L.append("")
    MD.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("values", dict(n))
    print("formulas", {f"{a}, {b}": c for (a, b), c in fc.most_common()})
    todo = [v for v in d["values"] if v["status"] == "game only" and not v["derived"] and not scope(v, sc)]
    print(f"{len(todo)} values change the game and not the simulator, with no reason written in {SCOPE.name}")
    print(f"wrote {JSON.relative_to(inv.ROOT)} and {MD.name}")


def check():
    """Against a fresh build: nothing new without a row, nothing gone with one."""
    have = json.loads(JSON.read_text(encoding="utf-8"))
    base, err = inv._run("build", None)
    if base is None:
        raise SystemExit(err)
    now = {".".join(t[1:]) for t in inv.trials(base)}
    was = {v["name"] for v in have["values"]}
    defs = inv.catalogue(base["files"])
    import generate
    goods = sorted({w.lower() for w in generate.GOODS}, key=len, reverse=True)
    fn = {(d["file"], family(d["name"], goods)) for d in defs if d["class"] == "gameplay"}
    fw = {(f["file"], f["name"]) for f in have["formulas"] if f["class"] == "gameplay"}
    for label, a, b in (("values", now, was), ("formulas", fn, fw)):
        if a != b:
            raise SystemExit(f"{label}: new {sorted(a - b)[:20]}, gone {sorted(b - a)[:20]}. Run inventory.py build, sim and report.")
    # every value that changes the game and not the simulator has its reason, and none is left to fix or to test
    sc = json.loads(SCOPE.read_text(encoding="utf-8")) if SCOPE.exists() else {}
    sc |= {RENAMED[k]: v for k, v in sc.items() if k in RENAMED}
    gaps = [v["name"] for v in have["values"] if v["status"] == "game only"]
    bare = [n for n in gaps if n not in sc]
    todo = [f"{n} ({sc[n]['kind']}: {sc[n]['why']})" for n in gaps if n in sc and sc[n]["kind"] in ("fix", "fixed", "check")]
    tests = (inv.ROOT / "tests/test_inventory_reach.py").read_text(encoding="utf-8")
    todo += [f"{n}: its test is gone ({sc[n]['why']})" for n in gaps if n in sc and sc[n]["kind"] == "tested"
             and f"def {sc[n]['why'].split('::')[-1]}(" not in tests]
    if bare or todo:
        lines = [f"{len(bare)} without a reason in scope.json (run values/scope_rules.py): {bare[:20]}",
                 f"{len(todo)} still to fix or test:", *(f"  {t}" for t in todo)]
        raise SystemExit("\n".join(lines))
    # the settings file: what config.json lists is what the proof found, each with words
    proof = json.loads((inv.OUT / "config_proof.json").read_text(encoding="utf-8"))["editable"]
    cfg = json.loads((inv.OUT / "config.json").read_text(encoding="utf-8"))
    if sorted(cfg) != sorted(proof) or any(not x.get("words") for x in cfg.values()):
        raise SystemExit("config.json is not the proof's editable settings with words: run config_file.py")
    print(f"inventory ok: {len(now)} values, {len(fn)} gameplay formulas, {len(gaps)} gaps each with its reason, {len(cfg)} editable settings")
