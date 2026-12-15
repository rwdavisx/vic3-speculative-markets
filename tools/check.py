import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import sys

from game_path import GAME
import i18n
import release_guard

ROOT = Path(__file__).resolve().parents[1]
MOD = Path(os.environ.get("SPEC_MOD_OUT") or ROOT / "mod").resolve()
parser = argparse.ArgumentParser(description="Check the generated build selected by SPEC_MOD_OUT, or mod/.")
mode = parser.add_mutually_exclusive_group()
mode.add_argument("--released", action="store_true", help="Verify the published stable snapshot against its release hashes")
mode.add_argument("--beta", action="store_true", help="Verify a packaged beta of the current generator version")
args = parser.parse_args()
if args.released and MOD != ROOT / "mod":
    parser.error("--released is only valid for the stable mod/ snapshot")

def braces(s):
    d = 0; i = 0
    while i < len(s):
        c = s[i]
        if c == "#": i = s.find("\n", i); i = len(s) if i < 0 else i
        elif c == '"':
            i += 1
            while i < len(s):
                if s[i] == '\\':
                    i += 2
                    continue
                if s[i] == '"':
                    break
                i += 1
            if i >= len(s):
                return -1  # fail malformed input instead of starting over forever
        elif c == "{": d += 1
        elif c == "}":
            d -= 1
            if d < 0: return d
        i += 1
    return d
bad = [p for p in list(MOD.rglob("*.txt")) + list(MOD.rglob("*.gui")) if braces(p.read_text(encoding="utf-8-sig"))]
print("files checked:", len(list(MOD.rglob("*.txt")) + list(MOD.rglob("*.gui"))), "unbalanced:", bad)
keyre = re.compile(r'^ ([A-Za-z0-9_.\-]+):\d* "(.*)"\s*$')
def keys(path):
    out = {}
    for l in path.read_text(encoding="utf-8-sig").splitlines():
        m = keyre.match(l)
        if m: out[m.group(1)] = m.group(2)
    return out
mod = keys(MOD / "localization/english/spec_markets_l_english.yml")
raw = (MOD / "localization/english/spec_markets_l_english.yml").read_text(encoding="utf-8-sig").splitlines()
badlines = [l[:60] for l in raw[1:] if l.strip() and not keyre.match(l)]
print("mod loc keys:", len(mod), "malformed lines:", badlines)
key_counts = Counter(m[1] for m in map(keyre.match, raw) if m)
dup = [k for k, count in key_counts.items() if count > 1]
print("duplicate keys:", dup)
brk = [k for k, v in mod.items() if v.count("[") != v.count("]")]
print("unbalanced [] in values:", brk)
van = {}
for p in (GAME / "localization/english").rglob("*.yml"): van.update(keys(p))
defs = set(re.findall(r"^(concept_\w+) =", "\n".join(p.read_text(encoding="utf-8-sig") for p in (GAME / "common/game_concepts").glob("*.txt")), re.M))
mdefs = set(re.findall(r"^(concept_\w+) =", (MOD / "common/game_concepts/spec_concepts.txt").read_text(encoding="utf-8-sig"), re.M))
print("mod concept definitions:", sorted(mdefs), "clash with vanilla:", mdefs & defs)
text = "\n".join(mod.values()) + "\n" + "\n".join(p.read_text(encoding="utf-8-sig") for p in MOD.rglob("*.gui"))
linked = set(re.findall(r"\[(concept_\w+)\]", text)) | set(re.findall(r"Concept\('(concept_\w+)'", text))
print("concepts linked:", len(linked), "without definition:", sorted(linked - defs - mdefs))
dollar = set(re.findall(r"\$(concept_\w+|[A-Z_]+_GC_LINK)\$", text))
print("$keys$ used:", len(dollar), "missing loc:", sorted(k for k in dollar if k not in mod and k not in van))
print("mod concepts missing name/desc loc:", [c for c in mdefs if c not in mod or c + "_desc" not in mod])
spec = set(re.findall(r"\b(SPEC_[A-Z0-9_]+|spec_[a-z0-9_.]+(?:_tt|_desc|\.[tdfab]))\b", text)) | set(re.findall(r'"(SPEC_[A-Z0-9_]+)"', text))
spec_upper = {k for k in re.findall(r"\b(SPEC_[A-Z0-9_]+)\b", text)}
print("SPEC_ keys referenced:", len(spec_upper), "missing:", sorted(k for k in spec_upper if k not in mod))
print("unused mod concepts:", sorted(mdefs - linked))
# anything in this list fails the check (exit 1), so a build script or a person cannot miss it
problems = {"unbalanced braces": bad, "malformed loc lines": badlines, "duplicate keys": dup, "unbalanced [] in values": brk,
            "concepts clashing with vanilla": sorted(mdefs & defs), "concepts without definition": sorted(linked - defs - mdefs),
            "$keys$ without loc": sorted(k for k in dollar if k not in mod and k not in van),
            "concepts missing name/desc": [c for c in mdefs if c not in mod or c + "_desc" not in mod],
            "SPEC_ keys missing": sorted(k for k in spec_upper if k not in mod)}
problems["localization output"] = i18n.output_problems(MOD)
# Verify the actual channel, including side builds with their own game provenance.
metadata = json.loads((MOD / ".metadata/metadata.json").read_text(encoding="utf-8-sig"))
channel = "speculative_markets_beta" if args.beta else "speculative_markets"
if metadata["id"] != channel:
    problems["wrong channel"] = [metadata["id"], channel]
if any(item.get("rel_type") != "dependency" or item.get("id") in
       {"speculative_markets", "speculative_markets_beta"} for item in metadata.get("relationships", [])):
    problems["unsupported or conflicting mod relationships"] = metadata["relationships"]
try:
    release_guard.check_content({p.relative_to(MOD).as_posix(): p.read_bytes()
                                if p.suffix.lower() in {".gui", ".txt", ".yml"} else b""
                                for p in MOD.rglob("*") if p.is_file()})
except ValueError as exc:
    problems["release content"] = [str(exc)]
record = (ROOT if MOD == ROOT / "mod" else MOD / ".metadata") / "built_against.txt"
built = record.read_text(encoding="utf-8").strip() if record.exists() else "never recorded"
game = re.search(r'"rawVersion":\s*"([^"]+)"', (GAME.parent / "launcher/launcher-settings.json").read_text(encoding="utf-8")).group(1)
supported = metadata["supported_game_version"]
print("game:", game, "built against:", built, "supported:", supported)
problems["game changed since the build (run generate.py again)"] = [f"{built} -> {game}"] if built != game else []
problems["game version outside supported_game_version"] = [] if re.fullmatch(re.escape(supported).replace(r"\*", ".*"), game) else [f"{game} vs {supported}"]
# the feature switches (tools/tuning.json or SPEC_TUNING, as generate.py reads them) against what the build holds: a
# rebuild must give back the mod as built, so each switch's feature is in the mod exactly when the switch is on.
# (module, switch, a definition the build has only with it on); a switch its module no longer has is skipped
FEATURES = [("centres", "BRAKE", r"^spec_exch_limit = \{"), ("centres", "PLEDGE_ON", r"^spec_pledge_cost = \{"),
            ("centres", "EARN", r"^spec_earn_tc = \{"), ("centres", "LINKS", r"^spec_exch_mood = \{"), ("centres", "NAMES_ON", r"^spec_pursue_\w+ = \{"),
            ("centres", "RIVAL_ON", r"^spec_rival_contest = \{"),
            ("levers", "ISSUE_ON", r"^spec_issue_float = \{")]
script = "\n".join(p.read_text(encoding="utf-8-sig") for d in ("common", "events") for p in (MOD / d).rglob("*.txt"))
sys.dont_write_bytecode = True  # importing the tool modules must not leave tools/__pycache__ behind
sys.path.insert(0, str(ROOT / "tools"))
mismatch = []
for module, switch, mark in FEATURES:
    try:
        on = getattr(__import__(module), switch, None)
    except Exception as e:  # a module that fails to load cannot vouch for the build
        mismatch.append(f"{module} failed to load: {e}")
        continue
    if on is not None and bool(on) != bool(re.search(mark, script, re.M)):
        mismatch.append(f"{module}.{switch} is {'on' if on else 'off'}, the build {'lacks' if on else 'has'} it")
print("feature switches against the build:", mismatch or "match")
problems["build does not match the feature switches (rebuild, or fix the switch defaults)"] = mismatch
# a notification type nothing posts (directly, or as a TYPE parameter of a posting effect) only adds settings and loc
messages = "\n".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/messages").glob("*.txt"))
posting = "\n".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common").rglob("*.txt") if p.parent.name != "messages") + "\n" + \
    "\n".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "events").rglob("*.txt"))
problems["notifications never posted"] = [n for n in re.findall(r"^(\w+) = \{", messages, re.M)
                                          # Legacy IDs remain readable in saves; 1.0.3 posts explicit detail variants.
                                          if n not in {f"spec_boom_end_{s}" for s in (1, 2, 3)}
                                          and not re.search(rf"\b(post_notification|TYPE) = {n}\b", posting)]
# the game misreads a number with 6+ decimals ("Badly read script value") and a comparison with 5+ (its right side
# reads as none, so the limit fails): both found in the 1.4.0 test games
_script = [(p, p.read_text(encoding="utf-8-sig")) for p in [*(MOD / "common").rglob("*.txt"), *(MOD / "events").rglob("*.txt")]]
problems["numbers with 6+ decimals"] = [f"{p.relative_to(MOD)}: {m}" for p, t in _script
                                        for m in re.findall(r"[=<>] -?\d+\.\d{6,}\b", t)][:10]
problems["comparisons with 5+ decimals"] = [f"{p.relative_to(MOD)}: {m}" for p, t in _script
                                            for m in re.findall(r"[<>]=? -?\d+\.\d{5,}\b", t)][:10]
# Building an event option's tooltip runs its effect on the machine showing it, and a local variable or saved scope it
# writes stays in the open event on that machine only: a multiplayer desync (Workshop report 2026-12-05). So no write
# reachable from an option, through scripted effects, unless inside rivals' spec_rv_chosen guard, or a save_scope_as
# of a name the event's immediate already saves (the same root on every machine)
def _block(t, i):  # t[i] is "{": the index of its "}"
    d = 0
    for j in range(i, len(t)):
        d += {"{": 1, "}": -1}.get(t[j], 0)
        if d == 0:
            return j
    return len(t)
def _tops(t):
    out, i = {}, 0
    while m := re.compile(r"^([\w.\-:]+)\s*=\s*\{", re.M).search(t, i):
        j = _block(t, m.end() - 1)
        out[m.group(1)], i = t[m.end():j], j + 1
    return out
_nocomment = lambda p: re.sub(r"#[^\n]*", "", p.read_text(encoding="utf-8-sig"))
_fx = {k: v for p in (MOD / "common/scripted_effects").glob("*.txt") for k, v in _tops(_nocomment(p)).items()}
_call = re.compile(r"\b(" + "|".join(map(re.escape, sorted(_fx, key=len, reverse=True))) + r")\s*=\s*(?:yes|\{)")
_write = re.compile(r"\b(set_local_variable|change_local_variable|clamp_local_variable|remove_local_variable|save_scope_as|"
                    r"save_scope_value_as|save_temporary_scope_as|save_temporary_scope_value_as)\s*=\s*(\{[^{}]*\}|\S+)")
_guard = re.compile(r"\bif\s*=\s*\{\s*limit\s*=\s*\{\s*has_variable\s*=\s*spec_rv_chosen\s*\}")
def _unguarded(t):
    for m in reversed(list(_guard.finditer(t))):
        i = t.index("{", m.start())
        t = t[:i] + "{}" + t[_block(t, i) + 1:]
    return t
def _writes(t, seen):
    out = [(w, v) for w, v in _write.findall(t)]
    for n in _call.findall(_unguarded(t)) if _fx else []:
        if n not in seen:
            seen.add(n)
            out += _writes(_unguarded(_fx[n]), seen)
    return out
opt_writes = []
for p in (MOD / "events").glob("*.txt"):
    for ev, body in _tops(_nocomment(p)).items():
        pre = set(re.findall(r"(?<![.\w])save_scope_as\s*=\s*(\w+)", "".join(
            body[m.end():_block(body, m.end() - 1)] for m in re.finditer(r"\bimmediate\s*=\s*\{", body))))
        for m in re.finditer(r"\boption\s*=\s*\{", body):
            opt_writes += [f"{ev}: {w} {v[:40]}" for w, v in _writes(_unguarded(body[m.end():_block(body, m.end() - 1)]), set())
                           if not (w == "save_scope_as" and v in pre)]
print("writes reachable from event options:", len(opt_writes))
problems["local variables or saved scopes written from event options (multiplayer desync)"] = opt_writes[:10]
versions = {"generate.py": re.search(r'^VERSION = "([^"]+)"', (ROOT / "tools/generate.py").read_text(encoding="utf-8"), re.M).group(1)}
# ponytail: the 1.2 description dropped its "[b]x.y.z[/b]" line; compare it only when one is there
_desc = re.search(r"^\[b\](\d+\.\d+\.\d+)\[/b\]", (ROOT / "workshop/description.bbcode").read_text(encoding="utf-8"), re.M)
if _desc:
    versions["description.bbcode"] = _desc.group(1)
version = metadata["version"]
if args.released:
    # Developers can work ahead of subscribers. Only a byte-exact release may
    # use its own version in place of the development generator version.
    manifest = ROOT / "releases" / f"Speculative_Markets_{version}.manifest.json"
    try:
        release = release_guard.verify_manifest(manifest, metadata, release_guard.hashes(MOD))
        versions = {"released snapshot": release["version"]}
        if release["built_against"] != built:
            problems["stable build provenance mismatch"] = [release["built_against"], built]
    except (OSError, ValueError, KeyError) as exc:
        problems["published stable snapshot"] = [str(exc)]
elif args.beta:
    match = re.fullmatch(r"(\d+\.\d+\.\d+)-beta\.[1-9]\d*", version)
    if not match:
        problems["invalid beta metadata version"] = [version]
    else:
        version = match[1]
versions["metadata.json"] = version
problems["version mismatch"] = [versions] if len(set(versions.values())) > 1 else []
failed = {k: v for k, v in problems.items() if v}
print("versions:", versions)
print("FAILED: " + "; ".join(f"{k}: {v}" for k, v in failed.items()) if failed else "OK")
sys.exit(1 if failed else 0)
