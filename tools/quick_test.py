"""Fast development checks. Use --engine BETA_MOD for a single-boot mechanics batch."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

import contract_guard
import hotfix_testbed
import mechanics_testbed as mechanics
import probe
import release_guard
import rival_notification_testbed


ROOT = Path(__file__).resolve().parents[1]
UNTIL = "1836.2.10"
# These fixtures initialize the values they assert and can share one disposable 1836 world.
IMMEDIATE = (
    "ai_policy", "all_goods_endings", "bank_display", "banking",
    "burst_accounting", "capital_flight", "confidence", "confidence_accounting",
    "construction", "credit_cycle", "economy", "exchange",
    "exchange_monthly", "goods", "interventions", "journal",
    "output_baskets", "politics", "pursuit_weights", "renown_reach",
    "rival_notifications", "technology", "finance_priority", "player_feedback",
    "bank_rate", "bank_rate_warning", "loan_rate_fixed", "bank_rate_legacy", "ai_quotes",
)


def local_checks(source=None, *, beta=False):
    # With no candidate, check the current generators in Python and the published
    # snapshot on disk. When a candidate is selected, all three checks use it.
    target = source or ROOT / "mod"
    mode = ["--beta"] if beta else ["--released"] if source is None else []
    commands = {
        "Python": ["-m", "unittest", "discover", "-s", "tests"],
        "Generated mod": ["tools/check.py", *mode],
        "CMF": ["-m", "unittest", "discover", "-s", "compatibility/cmf", "-p", "test_build.py"],
    }

    if beta:
        commands["Story rules"] = ["tests/stories/verify.py", str(target)]
        commands["Story negative controls"] = ["tests/stories/check_mutations.py", str(target)]

    def run(item):
        name, args = item
        started = time.monotonic()
        env = os.environ.copy()
        env.pop("SPEC_MOD_OUT", None)
        if beta and (target.parent / "tuning.json").is_file():
            env["SPEC_TUNING"] = str(target.parent / "tuning.json")
            for option in ("SPEC_CONFIG", "SPEC_MORGENROETE", "SPEC_TECHRES", "SPEC_BPM"):
                env.pop(option, None)
        if name == "Generated mod" or (name == "Python" and source is not None):
            env["SPEC_MOD_OUT"] = str(target)
        if name == "CMF":
            env["SPEC_CMF_TEST_PARENT"] = str(target)
        result = subprocess.run([sys.executable, "-B", *args], cwd=ROOT, text=True, errors="replace",
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
        return name, result, time.monotonic() - started

    ok = True
    with ThreadPoolExecutor(max_workers=len(commands)) as pool:
        for name, result, elapsed in pool.map(run, commands.items()):
            total = re.search(r"Ran (\d+) tests?", result.stdout)
            skipped = re.search(r"skipped=(\d+)", result.stdout)
            details = f", {total[1]} tests" if total else ""
            if name.startswith("Story "):
                details = f", {len(re.findall(r'^PASS ', result.stdout, re.M))} checks"
            if skipped:
                details += f", {skipped[1]} skipped"
            status = "FAIL" if result.returncode else "SKIP" if skipped and (not total or total[1] == "0") else "PASS"
            print(f"{name}: {status} ({elapsed:.1f}s{details})", flush=True)
            if result.returncode:
                print(result.stdout)
                ok = False
    return ok


def check_fixtures(source=None):
    """Spot stale helper boundaries without launching any game or installing a fixture."""
    mechanics.inventory(immediate_cases())
    count = assertions = 0
    for path in sorted((ROOT / "tests/mechanics").glob("*.txt")):
        if "." in path.stem:  # suite-specific modifiers and on_actions
            continue
        _, _, names = mechanics.fixture_contract(path.stem)
        if source:
            mechanics.fixture_helpers(source, path.stem)
        count += 1
        assertions += len(names)
    print(f"Fixture definitions: {count} suites, {assertions} assertions"
          + (", production helper boundaries checked" if source else ""), flush=True)


def beta_identity(folder, original=None):
    """Verify the actual package, even when the release ZIP lives in another checkout."""
    metadata = json.loads((folder / ".metadata/metadata.json").read_text(encoding="utf-8-sig"))
    match = re.fullmatch(r"(\d+\.\d+\.\d+)-beta\.([1-9]\d*)", metadata["version"])
    if metadata["id"] != "speculative_markets_beta" or not match:
        raise ValueError("Engine fixtures require a versioned beta build.")
    files = release_guard.hashes(folder)
    version = metadata["version"]
    tag = f"Speculative_Markets_Beta_{version}"
    release = folder.parent / "releases" / f"{tag}.manifest.json"
    verified = []
    archive_sha = None
    tuning_sha = None
    if folder.name == "mod":
        for path in (folder.parent / "build_manifest.json", release):
            if path.is_file():
                record = release_guard.verify_manifest(path, metadata, files, beta=True)
                if archive_sha and record["archive_sha256"] != archive_sha:
                    raise ValueError("Conflicting archive hashes in beta manifests")
                if "tuning_sha256" in record:
                    tuning_sha = record["tuning_sha256"]
                    if mechanics.digest(folder.parent / "tuning.json") != tuning_sha:
                        raise ValueError(f"The release tuning.json differs from {path.name}")
                archive_sha = record["archive_sha256"]
                verified.append(path.name)
        archive = release.with_name(tag + ".zip")
        if archive_sha and archive.exists():
            if mechanics.digest(archive) != archive_sha:
                raise ValueError("Beta ZIP differs from its release manifest")
            verified.append(archive.name)
    if original is not None:
        # Recreate the one permitted launcher change as well as every gameplay byte.
        if str(ROOT) not in sys.path:
            sys.path.append(str(ROOT))
        from beta import build
        expected, _, _ = build.beta_files(build.snapshot(original), int(match[2]))
        if files != {k: build.digest(data) for k, data in expected.items()}:
            raise ValueError("The selected beta is not the packaged --source build")
        verified.append("source")
    tree = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    return {"source_version": version, "source_tree_sha256": tree, "source_file_count": len(files),
            "recorded_archive_sha256": archive_sha, "verified_against": verified,
            **({"tuning_sha256": tuning_sha} if tuning_sha else {})}


def immediate_cases():
    # Additional standalone cases can be selected individually when diagnosing a mechanic.
    individual = (
        "ai_frequency", "capitulation", "cashflow", "contagion", "crisis_overlap",
        "depression", "depression_options", "depression_pops", "depression_social",
        "panic", "pledge_cash", "renown_score", "rival_ai", "rival_bounds", "rival_choose",
        "review_120", "investor_sentiment", "rival_large_network", "rival_network",
        "rival_points", "rival_press", "rival_put", "rival_year", "standing", "supply_preview",
        "story_risks",
    )
    available = []
    for case in sorted((*IMMEDIATE, *individual)):
        fixture = ROOT / "tests/mechanics" / f"{case}.txt"
        script = fixture.read_text(encoding="utf-8-sig")
        events = re.findall(r"(?m)^\s*(spec_mechanics_\w+\.\d+)\s*=", script)
        if (events == [f"spec_mechanics_{case}.1"]
                and not re.search(r"trigger_event\s*=\s*\{[^}]*\bdays\s*=", script)
                and not fixture.with_suffix(".on_actions.txt").exists()
                and not fixture.with_suffix(".static_modifiers.txt").exists()):
            available.append(case)
    return available


def prepare_batch(source, dest, cases, *, expected_tree=None):
    if not cases or len(set(cases)) != len(cases):
        raise ValueError("Select one or more distinct mechanics cases")
    if json.loads((source / ".metadata/metadata.json").read_text(encoding="utf-8-sig"))["id"] != "speculative_markets_beta":
        raise ValueError("Engine fixtures require a beta build.")
    shutil.copytree(source, dest)
    if expected_tree and beta_identity(dest)["source_tree_sha256"] != expected_tree:
        raise ValueError("The engine copy differs from the selected beta")
    for name, content in probe.files(clock=True).items():
        mechanics.inject(dest / name, content)
    expected = []
    helpers = []
    for case in cases:
        _, script, names = mechanics.fixture_contract(case)
        rules, snippets = mechanics.fixture_helpers(dest, case)
        # Shared helper names may refer to different blocks in different suites.
        helper_text = "".join(snippets)
        if case == "rival_notifications":
            helper_text = rival_notification_testbed.instrument(helper_text)
        for key in sorted(rules, key=len, reverse=True):
            pattern = rf"\b{re.escape(key)}(?=\s*=\s*(?:yes\b|\{{))"
            script = re.sub(pattern, f"{key}_{case}", script)
            helper_text = re.sub(pattern, f"{key}_{case}", helper_text)
        helpers.append(helper_text)
        script = re.sub(r'"HOTFIX (PASS|FAIL) (\w+)"', rf'"HOTFIX \1 {case}__\2"', script)
        script = script.replace('"HOTFIX SUITE COMPLETE"', f'"HOTFIX COMPLETE {case}"')
        mechanics.inject(dest / "events" / f"zz_fast_{case}.txt", script)
        expected.extend(f"{case}__{name}" for name in names)
    mechanics.inject(dest / "common/scripted_effects/zz_fast_helpers.txt", "".join(helpers))
    calls = "\n".join(f"        trigger_event = {{ id = spec_mechanics_{case}.1 }}" for case in cases)
    mechanics.inject(dest / "common/on_actions/zz_fast_start.txt",
        """on_monthly_pulse_country = { on_actions = { spec_fast_batch } }
spec_fast_batch = {
    trigger = { c:GBR ?= this has_variable = spec_conf NOT = { has_variable = spec_fast_started } }
    effect = {
        set_variable = spec_fast_started
""" + calls + "\n    }\n}\n")
    return expected


def assess_evidence(evidence, cases, expected):
    assertions = evidence / "assertions.log"
    log = assertions.read_text(encoding="utf-8") if assertions.is_file() else ""
    results = hotfix_testbed.RESULT.findall(log)
    failed = [name for result, name in results if result == "FAIL"]
    passed = Counter(name for result, name in results if result == "PASS")
    seen = Counter(name for _, name in results)
    required = Counter(expected)
    completed = Counter(re.findall(r"HOTFIX COMPLETE (\w+)", log))
    error_log = evidence / "error.log"
    errors = hotfix_testbed.check_error_logs([error_log]) if error_log.is_file() else {"blocking_error_count": None}
    info = evidence / "meta.json"
    meta = json.loads(info.read_text(encoding="utf-8")) if info.is_file() else {}
    cumulative = meta.get("error_log_cumulative") is True and error_log.is_file()
    assertions_ok = bool(expected) and not failed and passed == required and completed == Counter(cases)
    errors_ok = cumulative and errors["blocking_error_count"] == 0
    status = meta.get("status", "missing")
    reached = mechanics.reached(meta, UNTIL)
    return {"passed": status == "done" and reached and assertions_ok and errors_ok,
            "date": meta.get("date"), "until": UNTIL, "date_reached": reached,
            "cases": cases, "assertion_gate": assertions_ok,
            "assertions_expected": len(expected), "assertions_passed": sum((passed & required).values()),
            "failed": failed, "missing": list((required - seen).elements()),
            "duplicates": {k: n for k, n in seen.items() if n > 1},
            "unexpected": sorted(seen.keys() - required.keys()), "completions": dict(completed),
            "error_gate": {**errors, "cumulative": cumulative, "passed": errors_ok},
            "game_status": status, "evidence": str(evidence),
            "evidence_sha256": {p.name: mechanics.digest(p) for p in (assertions, error_log, info) if p.is_file()}}


def execute_batch(source, cases, *, identity=None, contracts=None):
    import sweep
    stamp = "quick_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    dest = ROOT / "runs" / stamp / "mod"
    identity = identity or beta_identity(source)
    expected = prepare_batch(source, dest, cases, expected_tree=identity["source_tree_sha256"])
    test_files = {name: mechanics.digest(dest / name) for name in probe.files(clock=True)}
    test_files.update({p.relative_to(dest).as_posix(): mechanics.digest(p) for p in sorted(dest.rglob("zz_fast_*.txt"))})
    # A month is enough to initialize Finance and enter the dispatcher.
    sweep.run(stamp, {"test": str(dest)}, 1, UNTIL, 1, timeout=4)
    evidence = ROOT / "runs" / f"sweep_{stamp}" / "test_01"
    report = {**assess_evidence(evidence, cases, expected), "source": str(source),
              **identity, "injected_scripts_sha256": test_files}
    if contracts:
        report.update(contracts)
        try:
            contract_guard.recheck(contracts)
        except (ValueError, OSError) as exc:
            report.update(passed=False, contract_error=str(exc))
    path = dest.parent / "report.json"
    path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"One game: {report['assertions_passed']}/{len(expected)} assertions, "
          f"{report['error_gate']['blocking_error_count']} blocking errors, "
          f"{'PASS' if report['passed'] else 'FAIL'}. {path}", flush=True)
    return path, report


def engine_batch(source, cases, *, identity=None, contracts=None):
    return execute_batch(source, cases, identity=identity, contracts=contracts)[1]["passed"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Generated stable layout for static checks or byte comparison with --engine")
    parser.add_argument("--engine", type=Path, metavar="BETA_MOD", help="Also check immediate mechanics in one game")
    parser.add_argument("--contracts-ref", help="Require the tests to match the independently reviewed Git commit")
    parser.add_argument("--cases", nargs="+", choices=immediate_cases(), help="Run selected immediate cases in one disposable world; the default group is tested together")
    args = parser.parse_args()
    if args.cases and (not args.engine or len(args.cases) != len(set(args.cases))):
        parser.error("--cases requires --engine and distinct case names")
    started = time.monotonic()
    source = args.source.resolve() if args.source else None
    engine = args.engine.resolve() if args.engine else None
    try:
        contracts = contract_guard.pin(args.contracts_ref) if args.contracts_ref else None
        if contracts:
            print(f"Contracts: {contracts['contracts_count']} inputs at {contracts['contracts_commit']}", flush=True)
        identity = beta_identity(engine, source) if engine else None
        check_fixtures(engine or source)
        ok = local_checks(engine or source, beta=bool(engine))
        if contracts:
            contract_guard.recheck(contracts)
        if ok and engine:
            ok = engine_batch(engine, args.cases or IMMEDIATE, identity=identity, contracts=contracts)
            if contracts:
                contract_guard.recheck(contracts)
    except (ValueError, KeyError, OSError) as error:
        parser.exit(1, f"Checks failed: {error}\n")
    print(f"Elapsed {time.monotonic() - started:.1f}s", flush=True)
    return int(not ok)


if __name__ == "__main__":
    raise SystemExit(main())
