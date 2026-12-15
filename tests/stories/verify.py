"""Audit the packaged event choices. Pass a mod directory (not the generator)."""
import argparse
from collections import Counter
from fractions import Fraction
from pathlib import Path
import re


TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|\#[^\n]*|[{}]|\?=|>=|<=|!=|[=<>]|[^\s{}=#<>!?]+')
OPS = {"=", "?=", ">=", "<=", "!=", ">", "<"}


def parse(path):
    tokens = [m.group() for m in TOKEN.finditer(path.read_text(encoding="utf-8-sig")) if not m.group().startswith("#")]
    index = 0

    def block(nested):
        nonlocal index
        result = []
        while index < len(tokens):
            key = tokens[index]
            index += 1
            if key == "}":
                if not nested:
                    raise ValueError(f"Unexpected closing brace in {path}")
                return result
            if index == len(tokens) or tokens[index] not in OPS:
                result.append((None, None, key))
                continue
            operator, value = tokens[index:index + 2]
            index += 2
            result.append((key, operator, block(True) if value == "{" else value))
        if nested:
            raise ValueError(f"Unclosed block in {path}")
        return result

    return block(False)


def values(block, key):
    return [v for k, op, v in block if k == key and op == "="]


def one(block, key):
    items = values(block, key)
    if len(items) != 1:
        raise ValueError(f"Expected exactly one {key}; got {items!r}")
    return items[0]


def options(events, event):
    return {one(option, "name"): option for option in values(one(events, event), "option")}


def walk(block):
    for key, op, value in block:
        yield key, op, value
        if isinstance(value, list):
            yield from walk(value)


# Outcomes are projections onto confidence, newly radicalized groups and delayed
# events. Other known political effects are deliberately outside this audit.
def outcome(amount=0, radicals=(), queued=()):
    return amount, tuple(sorted(radicals)), tuple(sorted(queued))


def combine(a, b):
    return outcome(a[0] + b[0], a[1] + b[1], a[2] + b[2])


def compose(first, second):
    result = Counter()
    for a, p in first.items():
        for b, q in second.items():
            result[combine(a, b)] += p * q
    return result


def single(effect):
    return Counter({effect: Fraction(1)})


def distribution(block, english):
    result = single(outcome())
    for key, op, value in block:
        if key in {"name", "default_option", "ai_chance", "text", "add_modifier", "add_loyalists"}:
            continue
        if key and key.startswith("ig:") and op == "?=":
            if any(k not in {"add_modifier", "name", "days"} for k, _, _ in walk(value)):
                raise ValueError(f"Unexpected scoped effect: {value}")
            continue
        if key == "random_list":
            branches = []
            for weight, operator, nested in value:
                if operator != "=" or not weight.isdigit() or int(weight) <= 0:
                    raise ValueError(f"Conditional or invalid lottery weight: {weight}")
                branches.append((int(weight), distribution(nested, english)))
            total = sum(w for w, _ in branches)
            lottery = Counter()
            for w, branch in branches:
                for effect, probability in branch.items():
                    lottery[effect] += Fraction(w, total) * probability
            result = compose(result, lottery)
        elif key == "custom_tooltip":
            result = compose(result, distribution(value, english))
            if values(value, "spec_story_conf"):
                amount = int(one(one(value, "spec_story_conf"), "AMOUNT"))
                tooltip = english[one(value, "text")]
                if f"{amount:+}#!" not in tooltip:
                    raise ValueError(f"Tooltip {tooltip!r} does not show {amount:+}")
        elif key == "spec_story_conf":
            result = compose(result, single(outcome(int(one(value, "AMOUNT")))))
        elif key == "add_radicals":
            result = compose(result, single(outcome(radicals=[(one(value, "strata"), one(value, "value"))])))
        elif key == "trigger_event":
            if sorted(k for k, _, _ in value) != ["days", "id"]:
                raise ValueError(f"Unexpected scheduling fields: {value}")
            result = compose(result, single(outcome(queued=[(one(value, "id"), int(one(value, "days")))])))
        else:
            raise ValueError(f"Unmodelled effect in audited branch: {key} {op} {value}")
    return result


def check_equal(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}\n  expected: {expected}\n  observed: {actual}")
    print(f"PASS {label}")


def audit(mod):
    events = parse(mod / "events/spec_markets_story_events.txt")
    english_file = mod / "localization/english/spec_markets_l_english.yml"
    english = dict(re.findall(r'^\s*([\w.]+):\s*"([^\n]*)"\s*$', english_file.read_text(encoding="utf-8-sig"), re.M))
    middle = [("middle", "small_radicals")]
    medium = [("middle", "medium_radicals")]

    def delayed(amount, number, days, radicals=()):
        return outcome(amount, radicals, [(f"spec_story.{number}", days)])

    # Literal product contracts. Percentages apply to the whole selected option,
    # including effects before/after the random_list. Delays are game days.
    expectations = {
        "1.c": [(100, delayed(-6, 9, 180))],
        "2.a": [(65, delayed(-8, 10, 150)), (35, delayed(-8, 11, 150))],
        "2.b": [(70, outcome(-2, middle)), (30, delayed(-2, 12, 240, middle))],
        "3.b": [(50, outcome(-2)), (50, outcome(-8, middle))],
        "4.b": [(60, outcome(-1)), (40, outcome(-6))],
        "13.a": [(75, outcome(5)), (25, delayed(5, 14, 360))],
        "23.a": [(60, outcome(4)), (40, delayed(4, 24, 300))],
        "9.a": [(100, outcome(4))], "9.b": [(100, outcome(2))],
        "10.a": [(100, outcome(5))],
        "11.a": [(100, outcome(-2))], "11.b": [(100, outcome(-5, middle))],
        "12.a": [(100, outcome(-5))], "12.b": [(100, outcome(-10, medium))],
        "14.a": [(100, outcome(3))], "14.b": [(100, outcome(-6, middle))],
        "24.a": [(100, outcome(-2))], "24.b": [(100, outcome(-8, middle))],
    }
    for suffix, outcomes in expectations.items():
        event = "spec_story." + suffix.split(".")[0]
        key = "spec_story." + suffix
        opt = options(events, event)[key]
        if suffix in {"3.b", "4.b"}:
            one(opt, "random_list")  # native option lottery is exposed to the tooltip
        expected = Counter({effect: Fraction(percent, 100) for percent, effect in outcomes})
        check_equal(f"{key} {english[key]}", distribution(opt, english), expected)

    # Follow-ups must have a route from the promised choice only; a correct
    # lottery on one choice cannot mask another choice scheduling it too.
    incoming = Counter()
    follows = {f"spec_story.{n}" for n in (9, 10, 11, 12, 14, 24)}
    for event, _, definition in events:
        if not isinstance(definition, list):
            continue
        for option, code in options(events, event).items():
            for key, _, block in walk(code):
                if key == "trigger_event" and one(block, "id") in follows:
                    incoming[option, one(block, "id")] += 1
    expected_routes = Counter({("spec_story." + a, "spec_story." + b): 1 for a, b in (
        ("1.c", "9"), ("2.a", "10"), ("2.a", "11"), ("2.b", "12"), ("13.a", "14"), ("23.a", "24"))})
    check_equal("six follow-ups have unique incoming choices", incoming, expected_routes)
    for key in sorted(follows):
        check_equal(f"{key} requires a live, open market",
                    sorted(one(one(events, key), "trigger")),
                    sorted([("has_variable", "=", "spec_conf"), ("spec_law_mult", ">", "0")]))

    warning = options(events, "spec_story.8")["spec_story.8.c"]
    check_equal("warning offers an eligible rise to High", sorted(one(warning, "trigger")),
                sorted([("spec_can_stance_dear", "=", "yes"), ("spec_stance_value", ">", "-1")]))
    check_equal("warning uses the manual High Bank Rate action",
                one(one(warning, "custom_tooltip"), "spec_stance_to_dear"), "yes")
    awards = parse(mod / "events/spec_bluechip_events.txt")
    chairman = one(options(awards, "spec_bluechip.3")["spec_bluechip.3.b"], "create_character")
    check_equal("award produces an ambitious non-leading Industrialist politician",
                (one(chairman, "role"), one(chairman, "interest_group"), one(chairman, "ig_leader"), one(chairman, "traits")),
                ("politician", "ig_industrialists", "no", [(None, None, "ambitious")]))

    actions = parse(mod / "common/on_actions/spec_story_on_actions.txt")
    pick = one(actions, "spec_story_pick")
    check_equal("monthly country pulse calls the player story pulse",
                one(one(actions, "on_monthly_pulse_country"), "on_actions"), [(None, None, "spec_story_pulse")])
    pulse = one(actions, "spec_story_pulse")
    check_equal("only initialized players roll stories", sorted(one(pulse, "trigger")),
                sorted([("is_player", "=", "yes"), ("has_variable", "=", "spec_conf")]))
    check_equal("eligible pulse calls story selection", one(pulse, "on_actions"), [(None, None, "spec_story_pick")])
    check_equal("selection is disabled during the story cooldown", one(pick, "trigger"),
                [("NOT", "=", [("has_variable", "=", "spec_story_cd")])])
    pool = one(pick, "random_events")
    eligible = [v for k, _, v in pool if k and k.isdigit() and int(k) > 0]
    check_equal("20 entry stories, including all 12 additions; no follow-up can be randomly picked",
                Counter(eligible), Counter({f"spec_story.{n}": 1 for n in range(1, 27)} ) - Counter(follows))
    config = parse(mod / "common/script_values/00_spec_config.txt")
    for key in eligible:
        immediate = one(one(events, key), "immediate")
        timers = [v for v in values(immediate, "set_variable") if isinstance(v, list) and one(v, "name") == "spec_story_cd"]
        if len(timers) != 1:
            raise ValueError(f"Missing or duplicate story cooldown for {key}")
        days = one(timers[0], "days")
        check_equal(f"{key} starts a 365-day window", int(days if days.isdigit() else one(config, days)), 365)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mod", type=Path)
    audit(parser.parse_args().mod)
