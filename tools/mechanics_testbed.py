"""Run hand-specified mechanic contracts against a disposable copy of beta.

Prepare one suite per fresh game, then run it with sweep.py. No assertions or
test helpers are installed into beta/mod or mod. See MECHANICS_AUDIT.md.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil

import hotfix_testbed
import probe
import release_guard

ROOT = Path(__file__).resolve().parents[1]
KIND = "speculative-markets-mechanic-contracts"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(immediate):
    """Every independent fixture belongs to exactly one execution mode."""
    folder = ROOT / "tests/mechanics"
    schedule = json.loads((folder / "calendar.json").read_text(encoding="utf-8"))
    registered = Counter([*immediate, *schedule["calendar"], *schedule["manual"], *schedule["compatibility"]])
    found = {path.stem for path in folder.glob("*.txt") if "." not in path.stem}
    errors = sorted(n for n in (found | registered.keys()) if n not in found or registered[n] != 1)
    if errors:
        raise ValueError(f"Missing, duplicate or unregistered fixture: {errors}")
    for until in schedule["calendar"].values():
        probe.day_number(datetime.strptime(until, "%Y.%m.%d"))
    return schedule


def fixture_contract(suite):
    fixture = ROOT / "tests/mechanics" / f"{suite}.txt"
    script = fixture.read_text(encoding="utf-8-sig")
    # An incorrectly decoded BOM once turned the namespace into a different
    # token. The event never ran although all its assertion strings were valid.
    prefix = re.escape(f"spec_mechanics_{suite}")
    if (not re.match(rf"(?:\s*#[^\n]*\n)*\s*namespace\s*=\s*{prefix}\b", script)
            or not re.search(rf"(?m)^\s*{prefix}\.1\s*=\s*\{{", script)):
        raise ValueError(f"Missing or invalid namespace or first event in {fixture.name}")
    expected = re.findall(r'"HOTFIX PASS (\w+)"', script)
    failures = re.findall(r'"HOTFIX FAIL (\w+)"', script)
    if not expected or len(expected) != len(set(expected)) or sorted(expected) != sorted(failures):
        raise ValueError("Every assertion needs one uniquely named PASS and FAIL branch")
    if script.count("HOTFIX SUITE COMPLETE") != 1:
        raise ValueError("Suite must explicitly complete exactly once")
    markers = re.findall(r'"(HOTFIX (?:PASS|FAIL)[^"\n]*)"', script)
    if any(not re.fullmatch(r"HOTFIX (?:PASS|FAIL) \w+", marker) for marker in markers):
        raise ValueError("Malformed assertion marker")
    return fixture, script, expected


def fixture_helpers(source, suite, *, overlay=None):
    # Helpers only expose otherwise embedded production blocks. Read the actual
    # beta files, never a second implementation of a mechanic.
    helper_file = ROOT / "tests/mechanics" / f"{suite}.helpers.json"
    helpers = {}
    helper_text = []
    if helper_file.exists():
        for name, spec in json.loads(helper_file.read_text()).items():
            script = source / spec["path"]
            if overlay and (overlay / spec["path"]).is_file():
                script = overlay / spec["path"]
            original = script.read_text(encoding="utf-8-sig")
            # the start must be unique and the end must follow it; an identical end earlier in the file (another
            # block's closing braces, e.g. spec_players_pulse before spec_monthly) is not part of the helper
            if original.count(spec["start"]) != 1 or spec["end"] not in original.split(spec["start"], 1)[1]:
                raise ValueError(f"Ambiguous production helper boundary: {name}")
            snippet = original.split(spec["start"], 1)[1].split(spec["end"], 1)[0]
            # "prefix": the locals the production pulse sets at its top before this block runs (copied, not reimplemented)
            if spec.get("prefix"):
                for line in spec["prefix"].strip().splitlines():
                    if line.strip() not in original:
                        raise ValueError(f"Helper prefix line is not production text: {name}: {line}")
                snippet = spec["prefix"] + snippet
            if snippet.count("{") != snippet.count("}"):
                raise ValueError(f"Helper must contain complete production blocks: {name}")
            helpers[name] = {**spec, "sha256": hashlib.sha256(snippet.encode()).hexdigest()}
            helper_text.append(f"{name} = {{\n{snippet}\n}}\n")
    return helpers, helper_text


def inject(path, script):
    """Use exclusive creation so even a name collision cannot replace production code."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8-sig") as stream:
            stream.write(script)
    except FileExistsError as exc:
        raise ValueError(f"Test helpers would overwrite production content: {path.name}") from exc


def prepare(source, out, suite, *, overlay=None):
    source, out = source.resolve(), out.resolve()
    if not out.is_relative_to(ROOT / "runs") or out == ROOT / "runs":
        raise ValueError("Test builds must be a new child of runs/")
    if out.exists():
        raise ValueError("Use a new test directory; previous evidence is immutable")
    metadata = json.loads((source / ".metadata/metadata.json").read_text(encoding="utf-8-sig"))
    if metadata["id"] != "speculative_markets_beta":
        raise ValueError("Mechanics tests require the beta distribution")
    fixture, script, expected = fixture_contract(suite)
    # Capture source hashes before copying; no regenerated production substitute.
    hashes = release_guard.hashes(source)
    shutil.copytree(source, out)
    if release_guard.hashes(out) != hashes:
        raise ValueError("The fixture copy differs from the selected beta")
    for rel, content in probe.files(clock=True).items():
        inject(out / rel, content)
    inject(out / "events/zz_spec_mechanics_tests.txt", script)
    action = f'''on_monthly_pulse_country = {{ on_actions = {{ spec_mechanics_start }} }}
spec_mechanics_start = {{
    trigger = {{ c:GBR ?= this has_variable = spec_conf NOT = {{ has_variable = spec_mechanics_started }} }}
    effect = {{
        set_variable = spec_mechanics_started
        debug_log = "HOTFIX SUITE START"
        trigger_event = {{ id = spec_mechanics_{suite}.1 days = 1 }}
    }}
}}
'''
    inject(out / "common/on_actions/zz_spec_mechanics_start.txt", action)
    hooks = fixture.with_suffix(".on_actions.txt")
    if hooks.exists():
        inject(out / "common/on_actions/zz_spec_mechanics_hooks.txt", hooks.read_text(encoding="utf-8-sig"))
    modifiers = fixture.with_suffix(".static_modifiers.txt")
    if modifiers.exists():
        target = out / "common/static_modifiers/zz_spec_mechanics_modifiers.txt"
        inject(target, modifiers.read_text(encoding="utf-8-sig"))
    helpers, helper_text = fixture_helpers(out, suite, overlay=overlay)
    if helper_text:
        inject(out / "common/scripted_effects/zz_spec_mechanics_helpers.txt", "".join(helper_text))
    injected = release_guard.hashes(out)
    if "mechanics-test-manifest.json" in hashes or any(injected.get(k) != v for k, v in hashes.items()):
        raise ValueError("Test helpers would overwrite production content")
    manifest = {"kind": KIND, "suite": suite, "source": str(source), "source_version": metadata["version"],
                "expected_assertions": expected, "source_sha256": hashes, "fixture_sha256": digest(fixture),
                "injected_sha256": {k: v for k, v in injected.items() if k not in hashes},
                "helpers": helpers, "warning": "TEST ONLY. Never package or upload this build."}
    if hooks.exists():
        manifest["hooks_sha256"] = digest(hooks)
    if modifiers.exists():
        manifest["test_modifiers_sha256"] = digest(modifiers)
    (out / "mechanics-test-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Prepared {suite}: {len(expected)} assertions in {out}")
    return manifest


def assess(out, logs, errors):
    manifest = json.loads((out / "mechanics-test-manifest.json").read_text())
    text = "\n".join(p.read_text(encoding="utf-8-sig", errors="replace") for p in logs)
    results = hotfix_testbed.RESULT.findall(text)
    passed = {name for status, name in results if status == "PASS"}
    failed = {name for status, name in results if status == "FAIL"}
    expected = set(manifest["expected_assertions"])
    # This fixture samples every 90 days. One successful reading cannot stand in for the series.
    repetitions = 21 if manifest["suite"] == "campaign_repeated" else 1
    counts = Counter(name for _, name in results)
    result = {"suite": manifest["suite"], "passed": sorted(passed), "failed": sorted(failed),
              "occurrences": dict(counts), "expected_per_assertion": repetitions,
              "missing": sorted(name for name in expected if counts[name] < repetitions),
              "unexpected": sorted((passed | failed) - expected),
              "duplicates": {name: count for name, count in counts.items() if count > repetitions},
              "complete": text.count("HOTFIX SUITE COMPLETE") == 1,
              **hotfix_testbed.check_error_logs(errors)}
    result["assertion_gate"] = (not failed and not result["missing"] and not result["unexpected"]
                                and not result["duplicates"] and result["complete"])
    result["error_gate"] = bool(errors) and not result["blocking_error_count"]
    return result


def report(out, logs, errors):
    result = assess(out, logs, errors)
    print(json.dumps(result, indent=2))
    return int(not (result["assertion_gate"] and result["error_gate"]))


def reached(info, until):
    """The last PROBE is on the day before the engine's exclusive stop date."""
    try:
        date = probe.day_number(datetime.strptime(info["date"], "%B %d, %Y"))
        return date >= probe.day_number(datetime.strptime(until, "%Y.%m.%d")) - 1
    except (KeyError, TypeError, ValueError):
        return False


def assess_run(out, segments, checkpoint=None):
    """Require full evidence for every process and the right save on a reload."""
    records, hashes, logs, errors = [], {}, [], []
    for directory, deadline in segments:
        meta = directory / "meta.json"
        info = json.loads(meta.read_text()) if meta.is_file() else {}
        records.append({"run": directory.parent.name, "until": deadline, "date_reached": reached(info, deadline), **info})
        for name, collection in [("assertions.log", logs), ("error.log", errors), ("meta.json", None)]:
            file = directory / name
            if file.is_file():
                hashes[f"{directory.parent.name}/{name}"] = digest(file)
                if collection is not None:
                    collection.append(file)
    result = assess(out, logs, errors)
    reload_required = result["suite"].endswith("_reload")
    if reload_required:
        present = bool(checkpoint and checkpoint.is_file() and checkpoint.stat().st_size)
        result["checkpoint_sha256"] = digest(checkpoint) if present else None
        result["reload_verified"] = bool(present and len(records) == 2
                                         and records[0]["run"] != records[1]["run"]
                                         and records[1].get("save") == checkpoint.stem
                                         and records[1].get("loaded_save_sha256") == result["checkpoint_sha256"])
    done = bool(records) and all(r.get("status") == "done" and r["date_reached"] for r in records)
    result.update(game_status="done" if done else "incomplete", segments=records,
                  cumulative=all(r.get("error_log_cumulative") is True for r in records),
                  manifest_sha256=digest(out / "mechanics-test-manifest.json"), evidence_sha256=hashes)
    result["error_gate"] &= result["cumulative"] and len(errors) == len(records)
    result["assertion_gate"] &= len(logs) == len(records)
    result["ok"] = (done and result.get("reload_verified", True)
                    and result["assertion_gate"] and result["error_gate"])
    return result


def execute_case(source, suite, until, *, expected_tree=None, contracts=None):
    """Run one suite in a clean world, resuming the four reload fixtures from an actual autosave."""
    import sweep
    import contract_guard
    name = "case_" + suite + "_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    out = ROOT / "runs" / name / "mod"
    manifest = prepare(source, out, suite)
    tree = hashlib.sha256(json.dumps(manifest["source_sha256"], sort_keys=True).encode()).hexdigest()
    if expected_tree and expected_tree != tree:
        raise ValueError("The tested beta changed before fixture preparation")
    segments = []

    def play(label, stop, **kwargs):
        sweep.run(label, {"test": str(out)}, 1, stop, 1, **kwargs)
        segments.append((ROOT / "runs" / f"sweep_{label}" / "test_01", stop))

    checkpoint = None
    if suite.endswith("_reload"):
        label = name + "_before"
        play(label, "1837.1.10", keep=(1837,))
        saved = sweep.SAVES / f"{label}_test_1_1837.v3"
        if saved.is_file() and saved.stat().st_size:
            checkpoint = out.parent / (suite + "_1837.v3")
            shutil.copy2(saved, checkpoint)
            play(name + "_after", until, save=checkpoint)
    else:
        play(name, until)
    result = assess_run(out, segments, checkpoint)
    result.update(until=until, source_tree_sha256=tree, source_version=manifest["source_version"])
    if contracts:
        result.update(contracts)
        try:
            contract_guard.recheck(contracts)
        except (ValueError, OSError) as exc:
            result.update(ok=False, contract_error=str(exc))
    path = out.parent / "report.json"
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"{suite}: {len(result['passed'])} passed, {len(result['failed'])} failed, "
          f"{len(result['missing'])} missing, {result['blocking_error_count']} blocking errors. "
          f"{'PASS' if result['ok'] else 'FAIL'}. {path}")
    return path, result


def run_case(source, suite, until):
    return int(not execute_case(source, suite, until)[1]["ok"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "beta/mod")
    parser.add_argument("--out", type=Path, help="New test directory for preparation or existing directory for --report")
    parser.add_argument("--until", help="Run the named suite in a fresh headless game to a date such as 1836.2.15")
    parser.add_argument("--suite")
    parser.add_argument("--report", type=Path, nargs="+")
    parser.add_argument("--error-log", type=Path, nargs="+")
    args = parser.parse_args()
    if args.until:
        if (args.out or args.report or args.error_log or not re.fullmatch(r"[a-z][a-z0-9_]*", args.suite or "")
                or not re.fullmatch(r"\d{4}\.\d{1,2}\.\d{1,2}", args.until)):
            parser.error("Use --until YYYY.M.D with --suite and --source for a new isolated run")
        return run_case(args.source, args.suite, args.until)
    if not args.out:
        parser.error("--out is required when preparing or reporting a suite")
    if args.report:
        if not args.error_log:
            parser.error("Reports require cumulative error logs, not just PASS markers")
        return report(args.out, args.report, args.error_log)
    if not args.suite or not re.fullmatch(r"[a-z][a-z0-9_]*", args.suite):
        parser.error("Choose a named suite from tests/mechanics")
    prepare(args.source, args.out, args.suite)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
