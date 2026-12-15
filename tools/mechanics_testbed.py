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

ROOT = Path(__file__).resolve().parents[1]
KIND = "speculative-markets-mechanic-contracts"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fixture_contract(suite):
    fixture = ROOT / "tests/mechanics" / f"{suite}.txt"
    script = fixture.read_text(encoding="utf-8-sig")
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


def fixture_helpers(source, suite):
    # Helpers only expose otherwise embedded production blocks. Read the actual
    # beta files, never a second implementation of a mechanic.
    helper_file = ROOT / "tests/mechanics" / f"{suite}.helpers.json"
    helpers = {}
    helper_text = []
    if helper_file.exists():
        for name, spec in json.loads(helper_file.read_text()).items():
            original = (source / spec["path"]).read_text(encoding="utf-8-sig")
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


def prepare(source, out, suite):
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
    hashes = {p.relative_to(source).as_posix(): digest(p) for p in sorted(source.rglob("*")) if p.is_file()}
    shutil.copytree(source, out)
    for rel, content in probe.files().items():
        (out / rel).write_text(content, encoding="utf-8-sig")
    (out / "events/zz_spec_mechanics_tests.txt").write_text(script, encoding="utf-8-sig")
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
    (out / "common/on_actions/zz_spec_mechanics_start.txt").write_text(action, encoding="utf-8-sig")
    hooks = fixture.with_suffix(".on_actions.txt")
    if hooks.exists():
        (out / "common/on_actions/zz_spec_mechanics_hooks.txt").write_text(hooks.read_text(encoding="utf-8-sig"), encoding="utf-8-sig")
    modifiers = fixture.with_suffix(".static_modifiers.txt")
    if modifiers.exists():
        target = out / "common/static_modifiers/zz_spec_mechanics_modifiers.txt"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(modifiers.read_text(encoding="utf-8-sig"), encoding="utf-8-sig")
    helpers, helper_text = fixture_helpers(source, suite)
    if helper_text:
        (out / "common/scripted_effects/zz_spec_mechanics_helpers.txt").write_text("".join(helper_text), encoding="utf-8-sig")
    manifest = {"kind": KIND, "suite": suite, "source": str(source), "source_version": metadata["version"],
                "expected_assertions": expected, "source_sha256": hashes, "fixture_sha256": digest(fixture),
                "helpers": helpers, "warning": "TEST ONLY. Never package or upload this build."}
    if hooks.exists():
        manifest["hooks_sha256"] = digest(hooks)
    if modifiers.exists():
        manifest["test_modifiers_sha256"] = digest(modifiers)
    (out / "mechanics-test-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Prepared {suite}: {len(expected)} assertions in {out}")


def assess(out, logs, errors):
    manifest = json.loads((out / "mechanics-test-manifest.json").read_text())
    text = "\n".join(p.read_text(encoding="utf-8-sig", errors="replace") for p in logs)
    results = hotfix_testbed.RESULT.findall(text)
    passed = {name for status, name in results if status == "PASS"}
    failed = {name for status, name in results if status == "FAIL"}
    expected = set(manifest["expected_assertions"])
    counts = Counter(name for _, name in results)
    result = {"suite": manifest["suite"], "passed": sorted(passed), "failed": sorted(failed),
              "missing": sorted(expected - passed - failed), "unexpected": sorted((passed | failed) - expected),
              "duplicates": {name: count for name, count in counts.items() if count > 1},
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


def run_case(source, suite, until):
    """Run one calendar-paced suite in a clean world, including any fixture-specific hooks."""
    import sweep
    name = "case_" + suite + "_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    out = ROOT / "runs" / name / "mod"
    prepare(source, out, suite)
    sweep.run(name, {"test": str(out)}, 1, until, 1)
    evidence = ROOT / "runs" / f"sweep_{name}" / "test_01"
    meta = evidence / "meta.json"
    info = json.loads(meta.read_text()) if meta.is_file() else {}
    logs = [p for p in (evidence / "assertions.log",) if p.is_file()]
    errors = [p for p in (evidence / "error.log",) if p.is_file()]
    result = assess(out, logs, errors)
    result.update(game_status=info.get("status", "missing"), until=until,
                  cumulative=info.get("error_log_cumulative") is True,
                  manifest_sha256=digest(out / "mechanics-test-manifest.json"),
                  evidence_sha256={p.name: digest(p) for p in [*logs, *errors, meta] if p.is_file()})
    result["error_gate"] &= result["cumulative"]
    result["ok"] = result["game_status"] == "done" and result["assertion_gate"] and result["error_gate"]
    path = out.parent / "report.json"
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"{suite}: {len(result['passed'])} passed, {len(result['failed'])} failed, "
          f"{len(result['missing'])} missing, {result['blocking_error_count']} blocking errors. "
          f"{'PASS' if result['ok'] else 'FAIL'}. {path}")
    return int(not result["ok"])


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
