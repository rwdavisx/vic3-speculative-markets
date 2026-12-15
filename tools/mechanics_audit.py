"""Run independent gameplay contracts in separate Victoria 3 worlds, one game at a time."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import contract_guard
import mechanics_testbed as mechanics
import quick_test as quick


def observations(name, path, result):
    """Keep a small portable index. Raw scripts, logs and detailed reports stay in runs/."""
    immediate = "assertion_gate" in result and "assertions_expected" in result
    gate = result["error_gate"] if immediate else result
    return {
        "suite": name, "report": path.parent.name, "report_sha256": mechanics.digest(path),
        "passed": result["passed" if immediate else "ok"],
        "assertions_ok": result["assertion_gate"],
        "assertions_passed": (result["assertions_passed"] if immediate else
                              sum(result["occurrences"][n] for n in result["passed"] if n not in result["failed"])),
        "assertions_expected": (result["assertions_expected"] if immediate else
                                len(mechanics.fixture_contract(name)[2]) * result["expected_per_assertion"]),
        "errors_ok": gate["passed"] if immediate else gate["error_gate"],
        "blocking_errors": gate["blocking_error_count"], "cumulative": gate["cumulative"],
        "dates": [result["date"]] if immediate else [s.get("date") for s in result["segments"]],
        **({"checkpoint_sha256": result["checkpoint_sha256"]} if "checkpoint_sha256" in result else {}),
    }


def run(source, cases, schedule, identity, contracts):
    directory = quick.ROOT / "runs" / datetime.now(timezone.utc).strftime("audit_%Y%m%d_%H%M%S_%f")
    directory.mkdir(parents=True, exist_ok=False)
    report = directory / "index.json"
    rows = []
    summary = {**identity, **(contracts or {}), "requested": cases, "results": rows,
               "manual": schedule["manual"], "compatibility": schedule["compatibility"],
               "finished": False, "passed_selected": False}

    def save():
        tmp = report.with_suffix(".tmp")
        tmp.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        tmp.replace(report)

    print(f"Audit index: {report}", flush=True)
    save()
    for i, case in enumerate(cases, 1):
        if contracts:
            contract_guard.recheck(contracts)
        print(f"[{i}/{len(cases)}] {case}", flush=True)
        if case in schedule["calendar"]:
            path, result = mechanics.execute_case(source, case, schedule["calendar"][case],
                                                   expected_tree=identity["source_tree_sha256"], contracts=contracts)
        else:
            path, result = quick.execute_batch(source, [case], identity=identity, contracts=contracts)
        rows.append(observations(case, path, result))
        save()
    if contracts:
        contract_guard.recheck(contracts)
    if quick.beta_identity(source) != identity:
        raise ValueError("The selected beta or its manifest changed during the audit")
    failed = [row["suite"] for row in rows if not row["passed"]]
    summary.update(finished=True, passed_selected=not failed, failed=failed)
    save()
    print(f"{len(rows) - len(failed)}/{len(rows)} selected suites passed. Failed: {failed}")
    return int(bool(failed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", required=True, type=Path, help="Frozen beta distribution")
    parser.add_argument("--contracts-ref", help="Keep the test inputs at the reviewed Git revision")
    immediate = quick.immediate_cases()
    schedule = mechanics.inventory(immediate)
    calendar = list(schedule["calendar"])
    groups = {"all": immediate + calendar, "calendar": calendar, "immediate": immediate,
              "extra": [case for case in immediate if case not in quick.IMMEDIATE],
              "reload": [case for case in calendar if case.endswith("_reload")]}
    select = parser.add_mutually_exclusive_group(required=True)
    select.add_argument("--group", choices=list(groups))
    select.add_argument("--cases", nargs="+", choices=groups["all"])
    args = parser.parse_args()
    cases = args.cases or groups[args.group]
    if len(cases) != len(set(cases)):
        parser.error("Select each case once")
    source = args.engine.resolve()
    try:
        contracts = contract_guard.pin(args.contracts_ref) if args.contracts_ref else None
        identity = quick.beta_identity(source)
        quick.check_fixtures(source)
        return run(source, cases, schedule, identity, contracts)
    except (OSError, KeyError, ValueError) as error:
        parser.exit(1, f"Audit incomplete: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
