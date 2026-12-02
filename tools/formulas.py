"""The formula map: every script value, variable, static modifier and setting of a built mod, how each one is computed,
what it reads, what reads it and which pulse runs it. Read-only: it parses a built mod and never changes the sources.

py -3 -B tools/formulas.py build [BUILD_DIR]       parse the build -> tools/values/formulas.json (deterministic)
py -3 -B tools/formulas.py trace FROM TO [--gates] [--depth N]
                                                   the paths from one node to another, with every cap, floor,
                                                   threshold and diminishing step on them
py -3 -B tools/formulas.py chains                   the four balance chains -> build_scratch/formulas/chain_*.txt
py -3 -B tools/formulas.py show NAME               one node's record
py -3 -B tools/formulas.py find TEXT               node ids containing TEXT

BUILD_DIR defaults to build_scratch/perf/base_all (any output of SPEC_MOD_OUT=... tools/generate.py works).

Node ids:  sv:<script value>  cfg:<spec_cfg_ setting>  var:<country/scope variable>  gvar:<global variable>
           lvar:<local variable>  mod:<static modifier>  modkey:<modifier effect key>  eff:<scripted effect>
           trig:<scripted trigger>  oa:<on_action>  event:<id>  je:<journal entry>  def:<folder>:<name>
           game:<game effect or game value> (add_investment_pool, investment_pool_gross_income, ...)

Edges run in the direction data flows: A -> B means B reads A. Kind "value" is arithmetic, "gate" a condition (a limit,
a trigger) that decides whether B happens, "control" a caller running a callee (an on_action running an effect,
an effect running its writes).

Semantics worth remembering when reading the map: in a script value or change_variable, "max = X" CAPS the value at X
(result = min(value, X)) and "min = X" FLOORS it (result = max(value, X)).
"""
import hashlib
import json
import re
import sys
from bisect import bisect_right
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BUILD = ROOT / "build_scratch" / "perf" / "base_all"
OUT = ROOT / "tools" / "values" / "formulas.json"

# --------------------------------------------------------------------------------------------------------------- lexer

TOKEN = re.compile(r"""
 (?P<ws>[ \t\r\n\f\v﻿]+)
|(?P<comment>\#[^\n]*)
|(?P<str>"(?:[^"\\\n]|\\.)*")
|(?P<math>@\[[^\]\n]*\])
|(?P<op><=|>=|!=|\?=|==|=|<|>)
|(?P<lb>\{)
|(?P<rb>\})
|(?P<word>[^\s{}=<>!?"\#]+(?:[!?][^\s{}=<>!?"\#]+)*)
|(?P<bad>.)
""", re.X)


def lex(text):
    """[(kind, text, offset)] without whitespace and comments."""
    out = []
    append = out.append
    for m in TOKEN.finditer(text):
        k = m.lastgroup
        if k == "ws" or k == "comment":
            continue
        if k == "math" or k == "str":
            k = "word"
        append((k, m.group(), m.start()))
    return out


class Block(list):
    """A brace block: a list of statements (key, op, value, line). key is None for a bare list item. A tagged block
    (rgb { ... }) has .tag set."""
    __slots__ = ("tag", "line", "end")

    def __init__(self, items=(), line=0):
        super().__init__(items)
        self.tag = None
        self.line = line
        self.end = line


def parse(text, rel, errors):
    """The file as a Block. Problems go to errors as (file:line, what) and are skipped, never guessed."""
    toks = lex(text)
    nl = [i for i, c in enumerate(text) if c == "\n"]

    def line(off):
        return bisect_right(nl, off - 1) + 1 if nl else 1

    top = Block(line=1)
    stack = [top]
    i, n = 0, len(toks)
    while i < n:
        k, t, off = toks[i]
        cur = stack[-1]
        if k == "bad":
            errors.append((f"{rel}:{line(off)}", f"unexpected character {t!r}"))
            i += 1
        elif k == "rb":
            if len(stack) == 1:
                errors.append((f"{rel}:{line(off)}", "closing brace with nothing open"))
            else:
                cur.end = line(off)
                stack.pop()
            i += 1
        elif k == "lb":  # a bare block inside a list
            b = Block(line=line(off))
            cur.append((None, None, b, line(off)))
            stack.append(b)
            i += 1
        elif k == "op":
            errors.append((f"{rel}:{line(off)}", f"operator {t!r} without a key"))
            i += 1
        else:  # word
            if i + 1 < n and toks[i + 1][0] == "op":
                op = toks[i + 1][1]
                if i + 2 >= n:
                    errors.append((f"{rel}:{line(off)}", f"{t} {op} with no value at end of file"))
                    i += 2
                    continue
                vk, vt, voff = toks[i + 2]
                if vk == "lb":
                    b = Block(line=line(voff))
                    cur.append((t, op, b, line(off)))
                    stack.append(b)
                    i += 3
                elif vk == "word":
                    if i + 3 < n and toks[i + 3][0] == "lb" and re.fullmatch(r"rgb|hsv|hsv360|hex|[A-Za-z_]+", vt) \
                            and vt in ("rgb", "hsv", "hsv360", "hex"):
                        b = Block(line=line(toks[i + 3][2]))
                        b.tag = vt
                        cur.append((t, op, b, line(off)))
                        stack.append(b)
                        i += 4
                    else:
                        cur.append((t, op, vt, line(off)))
                        i += 3
                else:
                    errors.append((f"{rel}:{line(off)}", f"{t} {op} followed by {vt!r}"))
                    i += 2
            else:
                cur.append((None, None, t, line(off)))
                i += 1
    while len(stack) > 1:
        b = stack.pop()
        errors.append((f"{rel}:{b.line}", "block never closed"))
    return top


# -------------------------------------------------------------------------------------------------------- vocabulary

VALUE_OPS = {"value", "add", "subtract", "multiply", "divide", "min", "max", "modulo", "round", "floor", "ceiling",
             "abs", "round_to", "fixed_range", "integer_range", "save_temporary_value_as", "sqrt", "pow", "exp"}
VALUE_IGNORED = {"desc", "format", "save_temporary_value_as"}
CONTROL_IF = ("if", "else_if", "else")
LOGIC = {"AND", "OR", "NOT", "NOR", "NAND", "trigger_if", "trigger_else_if", "trigger_else", "calc_true_if"}
COMPARE = {"<", ">", "<=", ">=", "!=", "=="}
WRITES = {
    "set_variable": ("var", "set"), "change_variable": ("var", "change"), "clamp_variable": ("var", "clamp"),
    "round_variable": ("var", "round"), "remove_variable": ("var", "remove"),
    "set_local_variable": ("lvar", "set"), "change_local_variable": ("lvar", "change"),
    "clamp_local_variable": ("lvar", "clamp"), "round_local_variable": ("lvar", "round"),
    "remove_local_variable": ("lvar", "remove"),
    "set_global_variable": ("gvar", "set"), "change_global_variable": ("gvar", "change"),
    "clamp_global_variable": ("gvar", "clamp"), "round_global_variable": ("gvar", "round"),
    "remove_global_variable": ("gvar", "remove"),
    "add_to_variable_list": ("var", "list_add"), "remove_list_variable": ("var", "list_remove"),
    "clear_variable_list": ("var", "list_clear"), "add_to_global_variable_list": ("gvar", "list_add"),
    "remove_list_global_variable": ("gvar", "list_remove"), "clear_global_variable_list": ("gvar", "list_clear"),
    "add_to_local_variable_list": ("lvar", "list_add"), "remove_list_local_variable": ("lvar", "list_remove"),
    "clear_local_variable_list": ("lvar", "list_clear"),
    "save_scope_value_as": ("sval", "set"),
}
HAS_VAR = {"has_variable": "var", "has_local_variable": "lvar", "has_global_variable": "gvar",
           "has_variable_list": "var", "has_global_variable_list": "gvar", "has_local_variable_list": "lvar",
           "is_target_in_variable_list": "var", "is_target_in_global_variable_list": "gvar"}
TOOLTIP_ONLY = {"show_as_tooltip"}
TRIGGER_KEYS = {"limit", "trigger", "possible", "is_shown", "is_valid", "potential", "visible", "is_shown_when_inactive",
                "complete", "fail", "invalid", "can_take", "ai_is_valid", "selectable", "allow", "is_enabled",
                "should_be_pinned_by_default", "can_enact", "unlocking_technologies_trigger", "show_as_tooltip_trigger",
                "can_be_canceled", "is_progressing", "accept"}
VALUE_KEYS = {"ai_value", "ai_weight", "weight", "current_value", "goal_add_value", "value", "ai_chance", "chance",
              "progressbar_value", "amount", "cost", "days", "months", "years", "modifier", "ai_will_do",
              "start_value", "min_value", "max_value", "progress_value", "monthly_progress", "base_value"}
EFFECT_KEYS = {"effect", "immediate", "after", "on_activate", "on_deactivate", "on_complete", "on_fail", "on_timeout",
               "on_invalid", "on_enact", "on_accept", "on_decline", "on_start", "on_end", "on_finish", "on_weekly_pulse",
               "on_monthly_pulse", "on_yearly_pulse", "on_create", "on_enactment_start", "on_enactment_end",
               "on_accept_effect", "on_decline_effect", "on_cancel", "on_become_active", "on_progress",
               "accept_effect", "decline_effect", "option"}
WORDS = re.compile(r"[A-Za-z_][A-Za-z0-9_$:]*")
NUMBER = re.compile(r"[-+]?(\d+(\.\d*)?|\.\d+)(%)?")
PULSES = {"on_monthly_pulse_country": "monthly per country", "on_monthly_pulse": "global monthly",
          "on_yearly_pulse_country": "yearly per country", "on_yearly_pulse": "global yearly",
          "on_half_yearly_pulse_country": "half-yearly per country", "on_weekly_pulse_country": "weekly per country",
          "on_monthly_pulse_state": "monthly per state", "on_yearly_pulse_state": "yearly per state",
          "on_game_started": "game start"}
SCOPE_WORDS = {"root", "this", "prev", "owner", "from", "capital", "country", "state", "market", "overlord",
               "top_overlord", "ruler", "heir", "power_bloc", "power_bloc_leader", "owning_company", "building",
               "market_capital", "region", "religion", "culture", "interest_group", "leader", "player", "target",
               "initiator", "actor", "recipient", "law", "political_movement", "war", "diplomatic_play", "company",
               "employer", "location", "state_region", "home_country", "occupant", "unit", "commander"}
KEYWORDS = {"yes", "no", "none", "always", "yes_no", "never"}


def is_number(t):
    return bool(NUMBER.fullmatch(t))


def render(v, limit=400):
    """A statement or block in one line."""
    if isinstance(v, str):
        return v
    parts = []
    size = 0
    for k, op, val, _ in v:
        s = (f"{k} {op} " if k is not None else "") + render(val, limit)
        parts.append(s)
        size += len(s)
        if size > limit:
            parts.append("...")
            break
    body = " ".join(parts)
    return (f"{v.tag} " if v.tag else "") + "{ " + body + " }"


# ------------------------------------------------------------------------------------------------------------- walker

class Mod:
    def __init__(self, build):
        self.build = Path(build)
        self.errors = []
        self.files = {}  # rel -> Block
        self.defs = {}  # id -> (folder, name, rel, line, block)
        self.def_order = []
        self.sv = set()
        self.eff = set()
        self.trig = set()
        self.mods = set()
        self.events = set()
        self.ons = set()
        self.unknown_value_keys = defaultdict(list)
        # results
        self.nodes = {}
        self.edges = defaultdict(set)  # (src, dst) -> kinds
        self.calls = defaultdict(set)  # caller def id -> callee def ids (control flow)
        self.call_sites = []
        self.tooltip_skipped = 0
        self.digest = hashlib.sha256()

    # ------------------------------------------------------------------ loading
    FOLDERS = ("common", "events")

    def load(self):
        paths = []
        for top in self.FOLDERS:
            base = self.build / top
            if base.is_dir():
                paths += [p for p in base.rglob("*.txt")]
        paths.sort(key=lambda p: p.relative_to(self.build).as_posix())
        for p in paths:
            rel = p.relative_to(self.build).as_posix()
            raw = p.read_bytes()
            self.digest.update(rel.encode() + b"\0" + raw)
            text = raw.decode("utf-8-sig", errors="replace")
            self.files[rel] = parse(text, rel, self.errors)
        self.svals = set()

        def scan(b):
            for k, _, v, _ in b:
                if isinstance(v, Block):
                    if k == "save_scope_value_as":
                        self.svals.update(x for kk, _, x, _ in v if kk == "name" and isinstance(x, str))
                    else:
                        scan(v)
        for blk in self.files.values():
            scan(blk)
        for rel, blk in self.files.items():
            parts = rel.split("/")
            folder = parts[1] if parts[0] == "common" else "events"
            if parts[0] == "common" and len(parts) > 3:
                folder = "/".join(parts[1:-1])
            for k, op, val, line in blk:
                if k is None:
                    self.errors.append((f"{rel}:{line}", f"bare top-level item {render(val, 60)!r}"))
                    continue
                if folder == "events" and k == "namespace":
                    continue
                if isinstance(val, str) and folder != "script_values":
                    self.errors.append((f"{rel}:{line}", f"top-level {k} = {val} (not a block)"))
                    continue
                name = k.split(":", 1)[1] if k.startswith(("INJECT:", "REPLACE:", "TRY_INJECT:", "REPLACE_OR_CREATE:",
                                                           "INJECT_OR_CREATE:", "TRY_REPLACE:")) else k
                did = self.def_id(folder, name)
                if folder == "on_actions" and did in self.defs:
                    did = f"{did}#{rel}:{line}"  # vanilla on_actions are appended to, file by file
                elif did in self.defs:
                    self.errors.append((f"{rel}:{line}", f"{name} defined again (first at {self.defs[did][2]}:"
                                                         f"{self.defs[did][3]}); the later one wins in game"))
                self.defs[did] = (folder, name, rel, line, val)
                self.def_order.append(did)
                {"script_values": self.sv, "scripted_effects": self.eff, "scripted_triggers": self.trig,
                 "static_modifiers": self.mods, "events": self.events,
                 "on_actions": self.ons}.get(folder, set()).add(name)

    @staticmethod
    def def_id(folder, name):
        pre = {"script_values": "sv", "scripted_effects": "eff", "scripted_triggers": "trig",
               "static_modifiers": "mod", "events": "event", "on_actions": "oa", "journal_entries": "je"}.get(folder)
        if pre == "sv" and name.startswith("spec_cfg_"):
            pre = "cfg"
        return f"{pre}:{name}" if pre else f"def:{folder}:{name}"

    # ------------------------------------------------------------------ nodes
    def node(self, nid):
        n = self.nodes.get(nid)
        if n is None:
            kind, _, name = nid.partition(":")
            n = self.nodes[nid] = {"kind": kind, "name": name, "defined": [], "ops": [], "caps": [], "floors": [],
                                   "thresholds": [], "writes": [], "uses": []}
        return n

    def edge(self, src, dst, kind):
        if src != dst and not src.startswith("tmp:") and not dst.startswith("tmp:"):
            self.edges[(src, dst)].add(kind)

    def ref(self, t):
        """The node a token names, or None for numbers, keywords and scopes."""
        if not t or is_number(t) or t in KEYWORDS:
            return None
        if t.startswith('"') or t.startswith("@["):
            ids = [self.ref(w) for w in WORDS.findall(t)]
            ids = [i for i in ids if i]
            return ids[0] if ids else None
        seg = t.split(".")[-1]
        if seg.startswith("var:"):
            return "var:" + seg[4:]
        if seg.startswith("local_var:"):
            return "lvar:" + seg[10:]
        if seg.startswith("global_var:"):
            return "gvar:" + seg[11:]
        if seg.startswith("modifier:"):
            return "modkey:" + seg[9:]
        if seg.startswith("scope:") and seg[6:] in self.svals:
            return "sval:" + seg[6:]
        if ":" in seg or seg in SCOPE_WORDS or seg.startswith("$"):
            return None
        if seg in self.sv:
            return ("cfg:" if seg.startswith("spec_cfg_") else "sv:") + seg
        if seg in self.trig:
            return "trig:" + seg
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", seg):
            return "game:" + seg
        return None

    def refs_in(self, v, out):
        """Every node a value expression (scalar or block) reads, into out."""
        if isinstance(v, str):
            r = self.ref(v)
            if r:
                out.add(r)
            return out
        for k, op, val, _ in v:
            if k == "limit" or (k in HAS_VAR):
                self.refs_in_trigger(val, out, k)
                continue
            if k is not None and k not in VALUE_OPS and k not in CONTROL_IF and k not in VALUE_IGNORED \
                    and k not in ("name",):
                r = self.ref(k)
                if r and r.startswith(("sv:", "cfg:", "var:", "lvar:", "gvar:")):
                    out.add(r)
            if k in ("name", "desc", "format"):
                continue
            self.refs_in(val, out)
        return out

    def refs_in_trigger(self, v, out, key=None):
        if key in HAS_VAR:
            if isinstance(v, str):
                out.add(f"{HAS_VAR[key]}:{v}")
            else:
                for k, _, val, _ in v:
                    if k == "name" and isinstance(val, str):
                        out.add(f"{HAS_VAR[key]}:{val}")
            return out
        if isinstance(v, str):
            r = self.ref(v)
            if r:
                out.add(r)
            return out
        for k, op, val, _ in v:
            if k in HAS_VAR:
                self.refs_in_trigger(val, out, k)
                continue
            if k == "has_modifier" and isinstance(val, str):
                out.add("mod:" + val)
                continue
            if k is not None:
                r = self.ref(k)
                if r and not r.startswith("game:"):
                    out.add(r)
            if isinstance(val, str):
                if op in COMPARE or (op == "=" and k is not None and (self.ref(k) or "").startswith(
                        ("sv:", "cfg:", "var:", "lvar:", "gvar:", "trig:"))):
                    r = self.ref(val)
                    if r:
                        out.add(r)
                elif op in ("=", "?=") and val not in KEYWORDS and not is_number(val):
                    r = self.ref(val)
                    if r and not r.startswith("game:"):
                        out.add(r)
            else:
                self.refs_in_trigger(val, out)
        return out

    # ----------------------------------------------------------- value bodies
    def walk_value(self, v, nid, rel, when, depth=0):
        """Record a script value's ops (top level) and every cap and floor (any depth) on node nid."""
        n = self.node(nid)
        if isinstance(v, str):
            n["ops"].append({"at": f"{rel}", "op": "value", "arg": v, "when": list(when)})
            return
        for k, op, val, line in v:
            at = f"{rel}:{line}"
            if k in CONTROL_IF:
                cond = []
                inner = list(when)
                for k2, _, v2, _ in (val if isinstance(val, Block) else []):
                    if k2 == "limit":
                        cond.append(render(v2, 200))
                        self.walk_trigger(v2, nid, rel, gate_to=nid)
                inner.append(f"{k} ({' AND '.join(cond)})" if cond else k)
                self.walk_value(Block() if isinstance(val, str) else Block([s for s in val if s[0] != "limit"]),
                                nid, rel, inner, depth)
                continue
            if k in VALUE_IGNORED or k is None and isinstance(val, str) and val in KEYWORDS:
                continue
            if k not in VALUE_OPS:
                if k is None:
                    self.unknown_value_keys["(bare)"].append(at)
                    continue
                if isinstance(val, Block) and (k.startswith(("every_", "random_", "ordered_", "any_")) or
                                               k in SCOPE_WORDS or ":" in k or "." in k):
                    # a scope change: its ops add into the value from another scope (every_scope_state = { add = x })
                    for k2, _, v2, _ in val:
                        if k2 == "limit":
                            self.walk_trigger(v2, nid, rel, gate_to=nid)
                    self.walk_value(Block([s for s in val if s[0] != "limit"]), nid, rel, when + [f"in {k}"], depth)
                    continue
                if k in ("save_temporary_scope_as", "save_scope_as"):
                    continue
                r = self.ref(k)
                # a comparison or lookup inside a value is unusual; keep it visible
                self.unknown_value_keys[k].append(at)
                if r:
                    self.edge(r, nid, "value")
                continue
            reads = self.refs_in(val, set())
            for r in reads:
                self.edge(r, nid, "value")
            rec = {"at": at, "op": k, "arg": render(val, 300), "when": list(when)}
            if depth:
                rec["nested"] = depth
            if depth == 0:
                n["ops"].append(rec)
            if k == "max":
                n["caps"].append({"at": at, "cap": render(val, 200), "when": list(when), "nested": depth})
            elif k == "min":
                n["floors"].append({"at": at, "floor": render(val, 200), "when": list(when), "nested": depth})
            elif k in ("fixed_range", "integer_range"):
                n["caps"].append({"at": at, "cap": render(val, 200), "when": list(when), "nested": depth})
            if isinstance(val, Block):
                self.walk_value(val, nid, rel, when, depth + 1)

    # --------------------------------------------------------------- triggers
    def walk_trigger(self, v, owner, rel, gate_to=None):
        """Comparisons in a trigger block -> thresholds on the node compared; every read -> gate edge into gate_to."""
        if isinstance(v, str):
            return
        for k, op, val, line in v:
            at = f"{rel}:{line}"
            if k is None:
                continue
            if k in HAS_VAR or k == "has_modifier":
                for r in self.refs_in_trigger(Block([(k, op, val, line)]), set()):
                    if gate_to:
                        self.edge(r, gate_to, "gate")
                continue
            if k in self.trig and isinstance(val, str):
                if gate_to:
                    self.edge("trig:" + k, gate_to, "gate")
                continue
            left = self.ref(k)
            if isinstance(val, Block):
                if left and left.startswith(("sv:", "cfg:", "var:", "lvar:", "gvar:")) and op in COMPARE | {"="}:
                    reads = self.refs_in(val, set())
                    self.threshold(left, op, render(val, 200), at, owner, reads, gate_to)
                    continue
                if k == "limit":
                    self.walk_trigger(val, owner, rel, gate_to)
                    continue
                self.walk_trigger(val, owner, rel, gate_to)
                continue
            right = self.ref(val)
            is_cmp = op in COMPARE or (op == "=" and left and left.startswith(("sv:", "cfg:", "var:", "lvar:", "gvar:")))
            if is_cmp and (left and not left.startswith(("game:", "trig:")) or right and not right.startswith("game:")
                           or op in COMPARE):
                reads = {right} if right else set()
                subj = left if left and not left.startswith(("game:", "trig:")) else (right or left or "game:" + k)
                if subj == right and left:
                    reads = {left}
                self.threshold(subj, op, f"{k} {op} {val}", at, owner, reads, gate_to)
            elif right and gate_to and not right.startswith("game:"):
                self.edge(right, gate_to, "gate")

    def threshold(self, subj, op, text, at, owner, reads, gate_to):
        n = self.node(subj)
        n["thresholds"].append({"at": at, "test": text, "in": owner})
        if gate_to:
            self.edge(subj, gate_to, "gate")
            for r in reads:
                if r:
                    self.edge(r, gate_to, "gate")

    # ---------------------------------------------------------------- effects
    def walk_effect(self, v, owner, rel, when, gates, tooltip=False):
        """A block of effects run by def `owner`. when: the rendered conditions around it; gates: the node ids those
        conditions read (they become gate edges into everything written here)."""
        if isinstance(v, str):
            return
        for k, op, val, line in v:
            at = f"{rel}:{line}"
            if k is None:
                continue
            if k in CONTROL_IF or k in ("while", "random", "trigger_if"):
                cond, g = [], set(gates)
                if isinstance(val, Block):
                    for k2, _, v2, _ in val:
                        if k2 == "limit":
                            cond.append(render(v2, 200))
                            self.walk_trigger(v2, owner, rel, gate_to=None)
                            g |= self.refs_in_trigger(v2, set())
                        elif k2 in ("count", "chance") and isinstance(v2, (str, Block)):
                            g |= self.refs_in(v2, set())
                            cond.append(f"{k2} = {render(v2, 100)}")
                    body = Block([s for s in val if s[0] not in ("limit", "count", "chance")])
                    self.walk_effect(body, owner, rel, when + [f"{k} ({' AND '.join(cond)})" if cond else k], g, tooltip)
                continue
            if k == "random_list" and isinstance(val, Block):
                for k2, _, v2, l2 in val:
                    if isinstance(v2, Block):
                        g = set(gates)
                        g |= self.refs_in(Block([s for s in v2 if s[0] == "modifier"]), set())
                        self.walk_effect(Block([s for s in v2 if s[0] not in ("modifier", "trigger")]), owner, rel,
                                         when + [f"random_list weight {k2}"], g, tooltip)
                continue
            if k in TOOLTIP_ONLY:
                self.tooltip_skipped += 1
                continue
            if k in WRITES:
                self.write(k, val, owner, at, when, gates, tooltip)
                continue
            if k in ("add_modifier", "remove_modifier"):
                self.modifier(k, val, owner, at, when, gates)
                continue
            if k == "trigger_event":
                eid = val if isinstance(val, str) else next((x for kk, _, x, _ in val if kk == "id"), None)
                if eid:
                    self.calls[owner].add("event:" + eid)
                    self.call_sites.append((owner, "event:" + eid, at, tuple(when)))
                    for gnode in gates:
                        self.edge(gnode, "event:" + eid, "gate")
                    self.edge(owner, "event:" + eid, "control")
                continue
            if k in self.eff:
                callee = "eff:" + k
                self.calls[owner].add(callee)
                self.call_sites.append((owner, callee, at, tuple(when)))
                for gnode in gates:
                    self.edge(gnode, callee, "gate")
                self.edge(owner, callee, "control")
                if isinstance(val, Block):  # parameters
                    for k2, _, v2, _ in val:
                        for r in self.refs_in(v2, set()):
                            self.edge(r, callee, "value")
                continue
            if isinstance(val, Block):
                keys = {s[0] for s in val}
                if keys and keys <= (VALUE_OPS | set(CONTROL_IF) | VALUE_IGNORED) and "value" in keys:
                    self.sink(k, val, owner, at, when, gates)
                elif keys & {"value", "multiplier", "amount"} and not keys & set(self.eff) and k not in self.eff:
                    self.sink(k, val, owner, at, when, gates)
                    # a parameter block may still hold effects
                    inner = Block([s for s in val if s[0] in EFFECT_KEYS or s[0] in self.eff or s[0] in WRITES])
                    if inner:
                        self.walk_effect(inner, owner, rel, when, gates, tooltip)
                else:  # a scope change or effect container: its own trigger keys gate the inside
                    g = set(gates)
                    sub_when = list(when)
                    lim = [s for s in val if s[0] in ("limit",)]
                    for _, _, v2, _ in lim:
                        g |= self.refs_in_trigger(v2, set())
                        sub_when.append(f"{k} limit ({render(v2, 150)})")
                    if k.startswith(("every_", "random_", "ordered_")) and not lim:
                        sub_when.append(k)
                    self.walk_effect(Block([s for s in val if s[0] != "limit"]), owner, rel, sub_when, g, tooltip)
                continue
            # scalar game effect
            r = self.ref(val)
            if r and not r.startswith("game:") or (r and k.startswith(("add_", "change_", "set_"))):
                self.sink(k, val, owner, at, when, gates)

    def write(self, k, val, owner, at, when, gates, tooltip):
        space, how = WRITES[k]
        if isinstance(val, str):
            name, args = val, []
        else:
            name = next((x for kk, _, x, _ in val if kk == "name" and isinstance(x, str)), None)
            args = [(kk, x) for kk, _, x, _ in val if kk != "name"]
        if not name:
            self.errors.append((at, f"{k} without a name"))
            return
        nid = f"{space}:{name}"
        n = self.node(nid)
        ops = []
        reads = set()
        for kk, x in args:
            if kk in ("days", "months", "years", "target"):
                ops.append(f"{kk} = {render(x, 100)}")
                continue
            r = self.refs_in(x, set())
            reads |= r
            ops.append(f"{kk} = {render(x, 300)}")
            if kk == "max" or (how == "clamp" and kk == "max"):
                n["caps"].append({"at": at, "cap": render(x, 200), "when": list(when), "in": owner})
            elif kk == "min":
                n["floors"].append({"at": at, "floor": render(x, 200), "when": list(when), "in": owner})
            if isinstance(x, Block):  # caps inside the value block
                tmp = "tmp:" + nid
                self.walk_value(x, tmp, at.split(":")[0], [])
                t = self.nodes.pop(tmp)
                for c in t["caps"]:
                    n["caps"].append({**c, "in": owner, "inside": kk})
                for f in t["floors"]:
                    n["floors"].append({**f, "in": owner, "inside": kk})
        if how in ("set", "list_add") and not args:
            ops.append("value = 1 (flag)" if how == "set" else "")
        # a clamp written as an if: if = { limit = { var:x < -35 } set_variable = { name = x value = -35 } }
        if how == "set" and when and len(args) == 1 and args[0][0] == "value" and isinstance(args[0][1], str):
            m = re.search(r"(?:var|local_var|global_var):" + re.escape(name) + r" (<=|>=|<|>) (\S+) \}\)$", when[-1])
            if m and m.group(2) == args[0][1]:
                key, word = ("floors", "floor") if m.group(1).startswith("<") else ("caps", "cap")
                n[key].append({"at": at, word: args[0][1], "when": list(when), "in": owner, "inside": "if-clamp"})
        rec = {"at": at, "in": owner, "how": how, "ops": ops, "when": list(when)}
        if tooltip:
            rec["tooltip_only"] = True
        n["writes"].append(rec)
        for r in reads:
            self.edge(r, nid, "value")
        for gnode in gates:
            self.edge(gnode, nid, "gate")
        self.edge(owner, nid, "control")

    def modifier(self, k, val, owner, at, when, gates):
        if isinstance(val, str):
            name, mult, extra = val, None, []
        else:
            name = next((x for kk, _, x, _ in val if kk == "name" and isinstance(x, str)), None)
            mult = next((x for kk, _, x, _ in val if kk == "multiplier"), None)
            extra = [f"{kk} = {render(x, 80)}" for kk, _, x, _ in val if kk not in ("name", "multiplier")]
        if not name:
            self.errors.append((at, f"{k} without a name"))
            return
        nid = "mod:" + name
        n = self.node(nid)
        if k == "remove_modifier":
            n["uses"].append({"at": at, "in": owner, "how": "remove", "when": list(when)})
        else:
            dyn = mult is not None and not (isinstance(mult, str) and is_number(mult))
            rec = {"at": at, "in": owner, "how": "add", "multiplier": render(mult, 300) if mult is not None else "1",
                   "dynamic": dyn, "when": list(when)}
            if extra:
                rec["extra"] = extra
            n["uses"].append(rec)
            if mult is not None:
                for r in self.refs_in(mult, set()):
                    self.edge(r, nid, "value")
                if isinstance(mult, Block):
                    tmp = "tmp:" + nid
                    self.walk_value(mult, tmp, at.split(":")[0], [])
                    t = self.nodes.pop(tmp)
                    for c in t["caps"]:
                        n["caps"].append({**c, "in": owner, "inside": "multiplier"})
                    for f in t["floors"]:
                        n["floors"].append({**f, "in": owner, "inside": "multiplier"})
        for gnode in gates:
            self.edge(gnode, nid, "gate")
        self.edge(owner, nid, "control")

    def sink(self, k, val, owner, at, when, gates):
        nid = "game:" + k
        n = self.node(nid)
        n["uses"].append({"at": at, "in": owner, "arg": render(val, 300), "when": list(when)})
        for r in self.refs_in(val, set()):
            self.edge(r, nid, "value")
        if isinstance(val, Block):
            tmp = "tmp:" + nid
            self.walk_value(Block([s for s in val if s[0] in VALUE_OPS or s[0] in CONTROL_IF]), tmp,
                            at.split(":")[0], [])
            t = self.nodes.pop(tmp)
            for c in t["caps"]:
                n["caps"].append({**c, "in": owner})
            for f in t["floors"]:
                n["floors"].append({**f, "in": owner})
        for gnode in gates:
            self.edge(gnode, nid, "gate")
        self.edge(owner, nid, "control")

    # ------------------------------------------------------------ definitions
    def walk_def(self, did):
        folder, name, rel, line, blk = self.defs[did]
        nid = did.split("#")[0]
        n = self.node(nid)
        n["defined"].append(f"{rel}:{line}")
        if folder == "script_values":
            if isinstance(blk, str):
                n["ops"].append({"at": f"{rel}:{line}", "op": "value", "arg": blk, "when": []})
                r = self.ref(blk)
                if r:
                    self.edge(r, nid, "value")
            else:
                self.walk_value(blk, nid, rel, [])
            return
        if folder == "scripted_effects":
            self.walk_effect(blk, nid, rel, [], set())
            return
        if folder == "scripted_triggers":
            self.walk_trigger(blk, nid, rel, gate_to=nid)
            for r in self.refs_in_trigger(blk, set()):
                self.edge(r, nid, "gate")
            return
        if folder == "static_modifiers":
            keys = {}
            for k, op, val, l2 in blk:
                if k in ("icon", "name"):
                    continue
                keys[k] = render(val, 80)
                self.edge(nid, "modkey:" + k, "value")
            n["effect_keys"] = keys
            return
        if folder == "on_actions":
            for k, op, val, l2 in blk:
                if k == "effect":
                    self.walk_effect(val, nid, rel, [], set())
                elif k == "trigger":
                    self.walk_trigger(val, nid, rel, gate_to=nid)
                elif k in ("on_actions", "events", "random_events", "random_on_actions", "first_valid",
                           "first_valid_on_action"):
                    items = [x for kk, _, x, _ in val if isinstance(x, str) and not is_number(x)] \
                        if isinstance(val, Block) else [val]
                    items += [x for kk, _, x, _ in val if kk is not None and isinstance(x, str)
                              and not is_number(x) and kk not in ("chance_to_happen", "chance_of_no_event")] \
                        if isinstance(val, Block) else []
                    for x in items:
                        if x in ("delay",):
                            continue
                        callee = ("oa:" if "on_actions" in k else "event:") + x
                        self.calls[nid].add(callee)
                        self.edge(nid, callee, "control")
                elif isinstance(val, Block):
                    self.walk_generic(val, nid, rel, k)
            return
        if folder == "events":
            for k, op, val, l2 in blk:
                if k in ("trigger", "cancellation_trigger"):
                    self.walk_trigger(val, nid, rel, gate_to=nid)
                    for r in self.refs_in_trigger(val, set()):
                        self.edge(r, nid, "gate")
                elif k in ("immediate", "after", "option"):
                    if k == "option" and isinstance(val, Block):
                        sub = Block([s for s in val if s[0] not in ("name", "trigger", "ai_chance", "default_option",
                                                                    "highlighted_option")])
                        self.walk_effect(sub, nid, rel, [f"option {next((x for kk, _, x, _ in val if kk == 'name'), '')}"],
                                         set())
                    else:
                        self.walk_effect(val, nid, rel, [k] if k != "immediate" else [], set())
                elif k in ("title", "desc", "flavor", "icon", "event_image", "type", "duration", "on_created_soundeffect",
                           "on_opened_soundeffect", "hidden", "placement", "gui_window", "orientation", "dlc",
                           "left_icon", "right_icon", "minor_left_icon", "minor_right_icon", "category"):
                    continue
                elif isinstance(val, Block):
                    self.walk_generic(val, nid, rel, k)
            return
        self.walk_generic(blk, nid, rel, None)

    def walk_generic(self, blk, nid, rel, key):
        """Journal entries, buildings, guis, laws...: route each block by what its key means."""
        if key in EFFECT_KEYS or (key and key.startswith("on_") and key not in TRIGGER_KEYS):
            inner = blk
            if isinstance(blk, Block) and any(s[0] == "effect" for s in blk):
                hook = nid + "." + key
                for k2, _, v2, _ in blk:
                    if k2 == "effect":
                        self.walk_effect(v2, nid, rel, [key], set())
                    elif k2 in ("events", "random_events") and isinstance(v2, Block):
                        for kk, _, x, _ in v2:
                            ev = x if isinstance(x, str) and not is_number(x) else None
                            if ev:
                                self.calls[nid].add("event:" + ev)
                                self.edge(nid, "event:" + ev, "control")
                    elif k2 == "trigger":
                        self.walk_trigger(v2, nid, rel, gate_to=nid)
                return
            self.walk_effect(inner, nid, rel, [key] if key else [], set())
            return
        if key in TRIGGER_KEYS:
            self.walk_trigger(blk, nid, rel, gate_to=nid)
            for r in self.refs_in_trigger(blk, set()):
                self.edge(r, nid, "gate")
            return
        if key in VALUE_KEYS:
            sub = f"{nid}.{key}"
            if isinstance(blk, Block) and {s[0] for s in blk} & (VALUE_OPS | set(CONTROL_IF)):
                self.walk_value(blk, sub, rel, [])
                self.edge(sub, nid, "value")
            elif isinstance(blk, Block):
                for r in self.refs_in(blk, set()):
                    self.edge(r, nid, "value")
            return
        if key == "modifiers_while_active" or key == "modifier" and isinstance(blk, str):
            return
        if isinstance(blk, Block):
            for k, op, val, line in blk:
                if k is None:
                    continue
                if isinstance(val, Block):
                    self.walk_generic(val, nid, rel, k)
                elif k in self.mods and False:
                    pass
                else:
                    r = self.ref(val)
                    if r and r.startswith(("sv:", "cfg:", "var:", "lvar:", "gvar:")):
                        self.edge(r, nid, "value")

    # -------------------------------------------------------------- contexts
    def contexts(self):
        """Which pulse or root runs each definition, following on_actions, effect calls and trigger_event."""
        roots = {}
        for did in self.def_order:
            folder, name, rel, line, blk = self.defs[did]
            nid = did.split("#")[0]
            if folder == "on_actions":
                if not name.startswith("spec_"):
                    roots[nid] = PULSES.get(name, f"on_action {name}")
            elif folder in ("scripted_effects", "scripted_triggers", "script_values", "static_modifiers", "events",
                            "modifier_type_definitions"):
                continue
            elif folder == "journal_entries":
                roots[nid] = f"journal {name}"
            elif folder in ("scripted_guis", "scripted_buttons"):
                roots[nid] = f"player button {name}"
            else:
                roots[nid] = f"{folder} {name}"
        called = {c for cs in self.calls.values() for c in cs}
        for did in self.def_order:
            nid = did.split("#")[0]
            if nid.startswith(("oa:", "event:", "eff:")) and nid not in called and nid not in roots:
                roots[nid] = f"uncalled {nid}"
        labels = defaultdict(set)
        for root in sorted(roots):
            seen = {root}
            q = deque([(root, roots[root])])
            while q:
                cur, lab = q.popleft()
                labels[cur].add(lab)
                for nxt in sorted(self.calls.get(cur, ())):
                    if nxt in seen:
                        continue
                    seen.add(nxt)
                    sub = lab if not nxt.startswith("event:") else lab
                    q.append((nxt, sub))
                    if nxt.startswith("event:"):
                        labels[nxt].add(f"{lab} > {nxt}")
        # events: also say which events lie on the way
        self.labels = labels
        return labels

    # ------------------------------------------------------------------ build
    def run(self):
        self.load()
        for did in self.def_order:
            self.walk_def(did)
        labels = self.contexts()
        for did in self.def_order:  # make sure every definition is a node
            self.node(did.split("#")[0])
        reads = defaultdict(set)
        gates = defaultdict(set)
        read_by = defaultdict(set)
        gated = defaultdict(set)
        ctl = defaultdict(set)
        for (s, d), kinds in self.edges.items():
            self.node(s)
            self.node(d)
            if "value" in kinds:
                reads[d].add(s)
                read_by[s].add(d)
            if "gate" in kinds:
                gates[d].add(s)
                gated[s].add(d)
            if "control" in kinds:
                ctl[s].add(d)
        # run contexts for data nodes: the defs that write/use them; script values: through their readers
        runs = defaultdict(set)
        for nid, n in self.nodes.items():
            for w in n["writes"] + n["uses"]:
                runs[nid] |= labels.get(w["in"], {"(unknown caller)"})
            if nid in labels:
                runs[nid] |= labels[nid]
        # script values and triggers take the contexts of what reads them (fixed point over the value graph)
        order = sorted(self.nodes)
        changed = True
        it = 0
        while changed and it < 50:
            changed = False
            it += 1
            for nid in order:
                if not nid.startswith(("sv:", "cfg:", "trig:", "game:")):
                    continue
                if nid.startswith("game:") and self.nodes[nid]["uses"]:
                    continue
                acc = set()
                for r in read_by[nid] | gated[nid]:
                    acc |= runs.get(r, set())
                if not acc <= runs[nid]:
                    runs[nid] |= acc
                    changed = True
        self.gui_refs = self.scan_gui()
        for nid, n in self.nodes.items():
            n["reads"] = sorted(reads[nid])
            n["gated_by"] = sorted(gates[nid])
            n["read_by"] = sorted(read_by[nid])
            n["gates"] = sorted(gated[nid])
            n["runs"] = sorted({x.split(" > ")[0] for x in runs[nid]})
            ev = sorted({x.split(" > ")[1] for x in runs[nid] if " > " in x})
            if ev:
                n["via_events"] = ev
            if ctl[nid]:
                n["runs_children"] = len(ctl[nid])
            if n["name"] in self.gui_refs:
                n["shown_in_gui"] = True
            if not n["runs"] and n["kind"] in ("sv", "cfg") and n["name"] in self.gui_refs:
                n["runs"] = ["gui only"]
            n["diminishing"] = self.diminishing(nid, n)
            for key in ("defined", "ops", "caps", "floors", "thresholds", "writes", "uses"):
                if key in ("ops", "writes", "uses"):
                    n[key].sort(key=lambda r: _at_key(r["at"]))
                elif key == "defined":
                    n[key].sort(key=_at_key)
                else:
                    n[key].sort(key=lambda r: (_at_key(r["at"]), json.dumps(r, sort_keys=True)))
            for key in ("ops", "writes", "uses", "caps", "floors"):
                for r in n.get(key, []):
                    if r.get("when"):
                        r["when"] = _short(r["when"])
            n["gates"] = n.pop("gates")
            if self.calls.get(nid):
                n["calls"] = sorted(self.calls[nid])
            for key in list(n):
                if n[key] in ([], {}, None, 0) and key not in ("kind", "name"):
                    del n[key]
        return self

    def diminishing(self, nid, n):
        """Steps that flatten a value as its inputs grow: clamped ramps, ratios of a shared input, self-decay."""
        out = []
        ops = n.get("ops", [])
        for i, o in enumerate(ops):
            if o["op"] == "divide":
                num = set()
                for p in ops[:i]:
                    if p["op"] in ("value", "add", "subtract", "multiply"):
                        num |= self.closure(self.refs_of(p["arg"]))
                den = self.closure(self.refs_of(o["arg"]))
                shared = sorted((num & den) - {nid})
                shared = [s for s in shared if not s.startswith(("cfg:", "game:"))] or \
                    [s for s in shared if s.startswith("game:")]
                if shared:
                    out.append({"at": o["at"], "step": f"divides by {o['arg']}, which also grows with "
                                                       f"{', '.join(shared[:6])}: a ratio that flattens"})
        ops_seq = [(o["op"], o["arg"]) for o in ops if not o["when"]]
        for i in range(len(ops_seq) - 3):
            a, b, c, d = ops_seq[i:i + 4]
            if a[0] == "subtract" and b[0] == "divide" and c[0] == "min" and d[0] == "max":
                out.append({"at": ops[i]["at"], "step": f"linear ramp: (x - {a[1]}) / {b[1]} clamped to "
                                                        f"[{c[1]}, {d[1]}]: stops rising at x = {a[1]} + {b[1]}"})
        for c in n.get("caps", []):
            out.append({"at": c["at"], "step": f"capped at {c['cap']}" + (f" when {'; '.join(c['when'])}"
                                                                         if c.get("when") else "")})
        if n["kind"] in ("var", "lvar", "gvar"):
            mults = [w for w in n.get("writes", []) if any(
                re.match(r"(multiply = |value = \{ value = (var|local_var|global_var):" + re.escape(n["name"]) +
                         r" multiply)", o) for o in w["ops"])]
            adds = [w for w in n.get("writes", []) if w["how"] == "change" and any(o.startswith("add = ") for o in w["ops"])]
            if mults and adds:
                out.append({"at": mults[0]["at"], "step": "multiplied by itself each pass and added to: a decaying "
                                                          "stock that levels off at add / (1 - keep)"})
            for w in n.get("writes", []):
                for o in w["ops"]:
                    if o.startswith("divide = ") and re.search(r"\b" + re.escape(n["name"]) + r"\b", o[9:]):
                        out.append({"at": w["at"], "step": f"divided by itself: {o}"})
        return out

    def refs_of(self, text):
        out = set()
        for w in re.findall(r"[A-Za-z_][A-Za-z0-9_:.]*", text):
            r = self.ref(w)
            if r:
                out.add(r)
        return out

    def closure(self, ids, limit=4000, depth=3):
        """What ids are computed from, up to depth steps back (value edges only)."""
        if not hasattr(self, "_rev"):
            self._rev = defaultdict(set)
            for (s, d), k in self.edges.items():
                if "value" in k:
                    self._rev[d].add(s)
        seen = {i: 0 for i in ids}
        q = deque(ids)
        while q and len(seen) < limit:
            cur = q.popleft()
            if seen[cur] >= depth:
                continue
            for s in sorted(self._rev.get(cur, ())):
                if s not in seen:
                    seen[s] = seen[cur] + 1
                    q.append(s)
        return set(seen)

    def scan_gui(self):
        found = set()
        gui = self.build / "gui"
        if gui.is_dir():
            for p in sorted(gui.rglob("*.gui")):
                found |= set(re.findall(r"spec_\w+", p.read_text("utf-8-sig", errors="replace")))
        return found

    # ----------------------------------------------------------------- output
    def summary(self):
        kinds = defaultdict(int)
        for n in self.nodes.values():
            kinds[n["kind"]] += 1
        errs = defaultdict(list)
        for at, what in self.errors:
            errs[re.sub(r"'.*'|\S+ defined again.*", "…", what)].append(at)
        return {
            "build": self.build.relative_to(ROOT).as_posix() if self.build.is_relative_to(ROOT) else str(self.build),
            "input_sha256": self.digest.hexdigest(),
            "files": len(self.files),
            "definitions": len(self.def_order),
            "nodes_by_kind": dict(sorted(kinds.items())),
            "edges": len(self.edges),
            "parse_problems": sorted([{"at": at, "what": what} for at, what in self.errors],
                                     key=lambda r: (_at_key(r["at"]), r["what"])),
            "unknown_value_keys": {k: sorted(v, key=_at_key)[:20] + ([f"... {len(v)} in all"] if len(v) > 20 else [])
                                   for k, v in sorted(self.unknown_value_keys.items())},
            "tooltip_only_blocks_skipped": self.tooltip_skipped,
            "not_parsed": "gui/*.gui, localization/*.yml (only scanned for spec_ names shown in the GUI)",
        }


def _short(when, keep=3, width=110):
    """The innermost conditions only: the outer ones (spec_law_mult > 0 around all of spec_monthly) repeat everywhere."""
    w = [x if len(x) <= width else x[:width] + "..." for x in when[-keep:]]
    return (["..."] if len(when) > keep else []) + w


def _at_key(at):
    f, _, l = at.rpartition(":")
    try:
        return (f, int(l))
    except ValueError:
        return (at, 0)


def build(build_dir=None):
    m = Mod(build_dir or DEFAULT_BUILD).run()
    data = {"summary": m.summary(), "nodes": {k: m.nodes[k] for k in sorted(m.nodes)}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # one node per line: diffs between builds stay readable
    lines = ["{", ' "summary": ' + json.dumps(data["summary"], sort_keys=True, ensure_ascii=False) + ",", ' "nodes": {']
    items = list(data["nodes"].items())
    for i, (k, v) in enumerate(items):
        lines.append("  " + json.dumps(k) + ": " + json.dumps(v, sort_keys=True, ensure_ascii=False)
                     + ("," if i < len(items) - 1 else ""))
    lines.append(" }")
    lines.append("}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    s = data["summary"]
    print(f"{s['files']} files, {s['definitions']} definitions, {len(data['nodes'])} nodes, {s['edges']} edges, "
          f"{len(s['parse_problems'])} parse problems -> {OUT.relative_to(ROOT).as_posix()}")
    print("  " + ", ".join(f"{k} {v}" for k, v in s["nodes_by_kind"].items()))
    return data


# -------------------------------------------------------------------------------------------------------------- trace

def load():
    if not OUT.exists():
        build()
    return json.loads(OUT.read_text("utf-8"))


def resolve(data, name):
    nodes = data["nodes"]
    if name in nodes:
        return name
    for pre in ("sv", "cfg", "var", "mod", "gvar", "lvar", "eff", "trig", "game", "modkey", "oa", "event", "je"):
        if f"{pre}:{name}" in nodes:
            return f"{pre}:{name}"
    hits = [k for k in nodes if k.split(":", 1)[-1] == name]
    if hits:
        return sorted(hits)[0]
    raise SystemExit(f"no node {name!r}; try: formulas.py find {name}")


def graph(data, gates, control=False):
    """Forward edges rebuilt from the nodes: reads (value), gated_by (gate), writes' and calls' owners (control)."""
    g = defaultdict(set)
    for d, n in data["nodes"].items():
        for s in n.get("reads", ()):
            g[s].add(d)
        if gates:
            for s in n.get("gated_by", ()):
                g[s].add(d)
        if control:
            for w in n.get("writes", []) + n.get("uses", []):
                g[w["in"]].add(d)
            for c in n.get("calls", ()):
                g[d].add(c)
    return g


def bfs(g, start, depth):
    dist = {start: 0}
    q = deque([start])
    while q:
        cur = q.popleft()
        if dist[cur] >= depth:
            continue
        for nxt in sorted(g.get(cur, ())):
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                q.append(nxt)
    return dist


def paths(g, src, dst, depth, limit=12):
    """Up to `limit` shortest-first simple paths."""
    rev = defaultdict(set)
    for s, ds in g.items():
        for d in ds:
            rev[d].add(s)
    to_dst = bfs(rev, dst, depth)
    if src not in to_dst:
        return []
    out = []
    stack = [(src, [src])]
    budget = 200000
    # depth-first along nodes that get strictly closer or equal + slack 1
    best = to_dst[src]
    for slack in (0, 1, 2):
        stack = [(src, [src])]
        while stack and budget > 0 and len(out) < limit:
            budget -= 1
            cur, p = stack.pop()
            if cur == dst:
                if p not in out:
                    out.append(p)
                continue
            if len(p) - 1 >= best + slack:
                continue
            for nxt in sorted(g.get(cur, ()), reverse=True):
                if nxt in to_dst and nxt not in p and len(p) + to_dst[nxt] <= best + slack:
                    stack.append((nxt, p + [nxt]))
        if len(out) >= limit:
            break
    return out


def describe(data, nid, indent="    "):
    n = data["nodes"].get(nid, {})
    out = []
    if n.get("defined"):
        out.append(f"{indent}defined {', '.join(n['defined'][:3])}")
    for o in n.get("ops", [])[:14]:
        w = f"   [{'; '.join(o['when'])[:160]}]" if o.get("when") else ""
        out.append(f"{indent}{o['at'].split('/')[-1]}  {o['op']} = {o['arg'][:160]}{w}")
    if len(n.get("ops", [])) > 14:
        out.append(f"{indent}... {len(n['ops']) - 14} more ops")
    for w in n.get("writes", [])[:10]:
        when = f"   [{'; '.join(w['when'])[-200:]}]" if w.get("when") else ""
        out.append(f"{indent}{w['at'].split('/')[-1]}  {w['how']} {' '.join(w['ops'])[:200]}  (in {w['in']}){when}")
    if len(n.get("writes", [])) > 10:
        out.append(f"{indent}... {len(n['writes']) - 10} more writes")
    for u in n.get("uses", [])[:8]:
        arg = u.get("multiplier", u.get("arg", ""))
        when = f"   [{'; '.join(u['when'])[-160:]}]" if u.get("when") else ""
        out.append(f"{indent}{u['at'].split('/')[-1]}  {u.get('how', 'use')} {arg[:200]}"
                   f"{' (dynamic)' if u.get('dynamic') else ''}  (in {u['in']}){when}")
    if len(n.get("uses", [])) > 8:
        out.append(f"{indent}... {len(n['uses']) - 8} more uses")
    if n.get("effect_keys"):
        out.append(f"{indent}effects: " + ", ".join(f"{k} {v}" for k, v in n["effect_keys"].items()))
    for c in n.get("caps", [])[:8]:
        out.append(f"{indent}CAP   {c['at'].split('/')[-1]}  max = {c['cap'][:120]}"
                   + (f"  (inside {c['inside']})" if c.get("inside") else ""))
    for f in n.get("floors", [])[:8]:
        out.append(f"{indent}FLOOR {f['at'].split('/')[-1]}  min = {f['floor'][:120]}"
                   + (f"  (inside {f['inside']})" if f.get("inside") else ""))
    th = n.get("thresholds", [])
    for t in th[:8]:
        out.append(f"{indent}TEST  {t['at'].split('/')[-1]}  {t['test'][:140]}  (in {t['in']})")
    if len(th) > 8:
        out.append(f"{indent}... {len(th) - 8} more thresholds")
    for d in n.get("diminishing", []):
        if not d["step"].startswith("capped"):
            out.append(f"{indent}FLAT  {d['at'].split('/')[-1]}  {d['step'][:200]}")
    if n.get("runs"):
        out.append(f"{indent}runs: {', '.join(n['runs'][:6])}" + (f" (+{len(n['runs']) - 6})" if len(n['runs']) > 6 else ""))
    return out


def families(data):
    """Per-good copies (spec_exp_months_coal, ..._iron, ...) -> one family id (sv:spec_exp_months_*), so a trace
    shows one path per mechanism, not one per good. A member name is a tail (coal, luxury_clothes) found after 10 or
    more different prefixes; a family is a prefix with 20 or more member names after it."""
    tails = defaultdict(set)
    split = {k: k.split("_") for k in data["nodes"]}
    for k, parts in split.items():
        for j in (1, 2, 3):
            if len(parts) > j + 1:
                tails["_".join(parts[-j:])].add("_".join(parts[:-j]))
    names = {t for t, ps in tails.items() if len(ps) >= 10}
    count = defaultdict(int)
    for k, parts in split.items():
        for j in (1, 2, 3):
            if len(parts) > j + 1 and "_".join(parts[-j:]) in names:
                count["_".join(parts[:-j])] += 1
    fam = {}
    for k, parts in split.items():
        for j in (3, 2, 1):  # the longest member name first: luxury_clothes before clothes
            if len(parts) > j + 1 and "_".join(parts[-j:]) in names and count["_".join(parts[:-j])] >= 20:
                fam[k] = "_".join(parts[:-j]) + "_*"
                break
    return fam


def collapse(g, fam):
    out = defaultdict(set)
    for s, ds in g.items():
        fs = fam.get(s, s)
        for d in ds:
            fd = fam.get(d, d)
            if fs != fd:
                out[fs].add(fd)
    return out


def trace(src, dst, gates=False, depth=12, out=None):
    data = load()
    a, b = resolve(data, src), resolve(data, dst)
    fam = families(data)
    fam = {k: v for k, v in fam.items() if k not in (a, b)}
    members = defaultdict(list)
    for k, v in fam.items():
        members[v].append(k)
    g = collapse(graph(data, gates), fam)
    ps = paths(g, a, b, depth)
    lines = [f"trace {a} -> {b}  ({'value and gate' if gates else 'value'} edges, depth {depth})"]
    if not ps and not gates:
        g = collapse(graph(data, True), fam)
        ps = paths(g, a, b, depth)
        if ps:
            lines[0] += "; no value-only path, so gate edges were used"
    if not ps:
        lines.append("  no path")
    on_path = []
    for p in ps:
        lines.append("  " + " -> ".join(p))
        on_path += [x for x in p if x not in on_path]
    lines.append("")
    for nid in on_path:
        if nid in members:  # a family: describe its first member as the example
            ex = sorted(members[nid])[0]
            lines.append(f"  {nid}  ({len(members[nid])} copies; {ex} shown)")
            lines += describe(data, ex)
        else:
            lines.append(f"  {nid}")
            lines += describe(data, nid)
    text = "\n".join(lines) + "\n"
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(text if not out else f"{len(ps)} paths, {len(on_path)} nodes -> {out}\n")
    return ps


REPORT = ROOT / "build_scratch" / "formulas"
CHAINS = {  # the balance chains: (from, to, gates) per chain; trace each into build_scratch/formulas/chain_<n>.txt
    "1_leverage_growth": [("sv:spec_lev", "modkey:building_throughput_add", False),
                          ("sv:spec_lev", "modkey:state_construction_mult", False),
                          ("sv:spec_lev", "modkey:state_capitalists_investment_pool_efficiency_mult", False),
                          ("sv:spec_credit_limit", "game:add_investment_pool", False),
                          ("var:spec_debt", "game:add_investment_pool", False)],
    "2_leverage_panic": [("sv:spec_lev", "var:spec_panic", True), ("sv:spec_lev", "var:spec_crunch", False),
                         ("sv:spec_lev", "mod:spec_credit_crunch_v2", False), ("sv:spec_lev", "mod:spec_panic_crunch", False),
                         ("sv:spec_lev", "var:spec_clawed", False), ("sv:spec_lev", "var:spec_c_crash", False),
                         ("sv:spec_lev", "sv:spec_crunch_lend", False)],
    "3_stance_growth": [("var:spec_stance", "game:add_investment_pool", True),
                        ("sv:spec_stance_credit", "game:add_investment_pool", False), ("var:spec_stance", "var:spec_c_tight", True),
                        ("var:spec_stance", "mod:spec_loose_credit", True), ("var:spec_stance", "var:spec_crunch", True)],
    "4_lax": [("var:spec_lax", "game:add_investment_pool", False), ("var:spec_lax", "var:spec_clawed", False),
              ("var:spec_lax", "sv:spec_crunch_lend", False), ("var:spec_c_crash", "var:spec_lax", False),
              ("var:spec_lax", "sv:spec_rescue_share", False)],
}


def chains():
    for name, pairs in CHAINS.items():
        parts = []
        for a, b, gates in pairs:
            tmp = REPORT / f".{name}.part"
            trace(a, b, gates, 10, tmp)
            parts.append(tmp.read_text("utf-8"))
            tmp.unlink()
        (REPORT / f"chain_{name}.txt").write_text("\n\n".join(parts), encoding="utf-8", newline="\n")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, rest = argv[0], argv[1:]
    if cmd == "build":
        build(Path(rest[0]).resolve() if rest else None)
    elif cmd == "trace":
        gates = "--gates" in rest
        depth = 12
        out = None
        args = []
        i = 0
        while i < len(rest):
            if rest[i] == "--depth":
                depth = int(rest[i + 1])
                i += 2
                continue
            if rest[i] == "--out":
                out = rest[i + 1]
                i += 2
                continue
            if rest[i] != "--gates":
                args.append(rest[i])
            i += 1
        trace(args[0], args[1], gates, depth, out)
    elif cmd == "chains":
        chains()
    elif cmd == "show":
        data = load()
        nid = resolve(data, rest[0])
        print(nid)
        print("\n".join(describe(data, nid, "  ")))
        n = data["nodes"][nid]
        for k in ("reads", "gated_by", "read_by", "gates", "via_events", "calls"):
            if n.get(k):
                print(f"  {k}: {', '.join(n[k][:40])}" + (f" (+{len(n[k]) - 40})" if len(n[k]) > 40 else ""))
    elif cmd == "find":
        data = load()
        for k in data["nodes"]:
            if rest[0] in k:
                print(k)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
