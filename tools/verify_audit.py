"""Re-read a complete standalone release audit without starting another game."""
import argparse
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import re
import tempfile

import contract_guard
import mechanics_audit as audit
import mechanics_testbed as mechanics
import quick_test as quick
import release_guard


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def matches(actual, required, label):
    drift = [key for key, value in required.items() if key not in actual or actual[key] != value]
    require(not drift, f"{label} no longer matches: {', '.join(drift[:8])}")


def check_index(index, suites):
    rows = index["results"]
    names = [row["suite"] for row in rows]
    require(index.get("finished") and index.get("passed_selected") and index.get("failed") == [],
            "The audit was interrupted or failed")
    require(len(names) == len(suites) and set(names) == set(suites) and names == index["requested"],
            "Missing, repeated or unexpected standalone suites")
    require(len({row["report"] for row in rows}) == len(rows), "Reused report")
    for row in rows:
        require(row["passed"] and row["assertions_ok"] and row["errors_ok"] and row["cumulative"]
                and row["blocking_errors"] == 0 and 0 < row["assertions_expected"] == row["assertions_passed"],
                f"Incomplete evidence in {row['suite']}")


def verify_case(path, engine, cases, until, contracts, identity):
    """Regenerate only injected helpers and compare all loaded bytes and raw evidence."""
    label = path.parent.name
    case = cases[0]
    calendar = until is not None
    prefix = "case_" + case if calendar else "quick"
    require(re.fullmatch(re.escape(prefix) + r"_\d{8}_\d{6}_\d{6}", label), f"Invalid report name: {label}")
    report = json.loads(path.read_bytes())
    matches(report, contracts, label)
    for key in ("source_tree_sha256", "source_version"):
        require(report[key] == identity[key], f"Wrong beta for {label}")
    mod = path.parent / "mod"
    runs = quick.ROOT / "runs"
    with tempfile.TemporaryDirectory(prefix="verify_", dir=runs) as folder, redirect_stdout(io.StringIO()):
        fresh = Path(folder) / "mod"
        if calendar:
            manifest = mechanics.prepare(engine, fresh, case)
            recorded = json.loads((mod / "mechanics-test-manifest.json").read_bytes())
            matches(recorded, manifest, label)
        else:
            expected = quick.prepare_batch(engine, fresh, cases, expected_tree=identity["source_tree_sha256"])
        require(release_guard.hashes(fresh) == release_guard.hashes(mod), f"Changed game files in {label}")
    if calendar:
        if case.endswith("_reload"):
            segments = [(runs / f"sweep_{label}_before/test_01", "1837.1.10"),
                        (runs / f"sweep_{label}_after/test_01", until)]
            checkpoint = mod.parent / f"{case}_1837.v3"
        else:
            segments = [(runs / f"sweep_{label}/test_01", until)]
            checkpoint = None
        evidence = mechanics.assess_run(mod, segments, checkpoint)
        require(evidence["ok"] and report["until"] == until, f"Failed calendar evidence: {label}")
    else:
        evidence = quick.assess_evidence(runs / f"sweep_{label}/test_01", cases, expected)
        require(evidence["passed"], f"Failed immediate evidence: {label}")
        require(report["recorded_archive_sha256"] == identity["recorded_archive_sha256"],
                f"Wrong archive for {label}")
    matches(report, evidence, label)
    return report


def verify(engine, index_file, quick_file, contracts):
    identity = quick.beta_identity(engine)
    require(identity["recorded_archive_sha256"] and
            any(item.endswith(".zip") for item in identity["verified_against"]),
            "A full release check requires the versioned manifest and local archive")
    data = json.loads(index_file.read_bytes())
    matches(data, {**identity, **contracts}, "audit")
    immediate = quick.immediate_cases()
    schedule = mechanics.inventory(immediate)
    check_index(data, [*immediate, *schedule["calendar"]])
    runs = (quick.ROOT / "runs").resolve()
    require(index_file.parent.parent == runs and quick_file.parent.parent == runs,
            "Expected the original reports directly under runs/")
    batch = verify_case(quick_file, engine, list(quick.IMMEDIATE), None, contracts, identity)
    rows = data["results"]
    for n, row in enumerate(rows, 1):
        name, folder = row["suite"], row["report"]
        require(folder == Path(folder).name, f"Invalid report path for {name}")
        path = runs / folder / "report.json"
        require(row["report_sha256"] == mechanics.digest(path), f"Changed report for {name}")
        result = verify_case(path, engine, [name], schedule["calendar"].get(name), contracts, identity)
        require(audit.observations(name, path, result) == row, f"Summary differs for {name}")
        if n % 10 == 0:
            print(f"Rechecked {n}/{len(rows)} suites", flush=True)
    contract_guard.recheck(contracts)
    require(quick.beta_identity(engine) == identity, "The selected beta changed during verification")
    return {
        "scope": "Standalone engine fixtures. The quick batch overlaps the isolated cases.",
        **identity, **contracts,
        "audit": index_file.parent.name, "audit_sha256": mechanics.digest(index_file),
        "quick": audit.observations("quick", quick_file, batch), "quick_suites": batch["cases"],
        "isolated_suites": len(rows), "isolated_assertion_observations": sum(r["assertions_passed"] for r in rows),
        "isolated_unique_assertions": sum(len(mechanics.fixture_contract(r["suite"])[2]) for r in rows),
        "blocking_errors": 0, "all_logs_cumulative": True, "results": rows,
        "separate_manual": schedule["manual"], "separate_compatibility": schedule["compatibility"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--quick", type=Path, required=True)
    parser.add_argument("--contracts-ref", required=True)
    parser.add_argument("--out", type=Path, help="Write a new portable JSON record without replacing any file")
    args = parser.parse_args()
    try:
        result = verify(args.engine.resolve(), args.index.resolve(), args.quick.resolve(),
                        contract_guard.pin(args.contracts_ref))
        if args.out:
            with args.out.open("x", encoding="utf-8") as output:
                json.dump(result, output, indent=2)
                output.write("\n")
        print(f"Verified the one-game batch and {result['isolated_suites']} isolated suites, "
              f"{result['isolated_assertion_observations']} observations and zero blocking errors.")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Audit rejected: {exc}\n")


if __name__ == "__main__":
    main()
