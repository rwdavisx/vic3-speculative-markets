"""Run the independent quarterly world census in a private Victoria 3 campaign."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil

import contract_guard
import hotfix_testbed
import mechanics_testbed as mechanics
import probe
import quick_test as quick
import release_guard


FIXTURES = quick.ROOT / "tests/manual"
SCRIPTS = {
    "events/zz_spec_mechanics_health.txt": "campaign_health.txt",
    "common/on_actions/zz_spec_mechanics_health.txt": "campaign_health.on_actions.txt",
}
FIELDS = ("health_sample", "markets", "mapped_rates", "nonmedium", "outstanding_credit",
          "trust_records", "panics", "bad_debts", "invalid")
SAMPLE = re.compile(r"HOTFIX INFO " + " ".join(fr"{k}=(\d+)(?:\.0+)?" for k in FIELDS)
                    + r" date=([A-Za-z]+ \d{1,2}, \d{4})")


def samples(text, years):
    """Verify each date and index rather than inferring coverage from the final year."""
    rows = []
    for values in SAMPLE.findall(text):
        row = dict(zip(FIELDS, map(int, values[:-1])))
        row["date"] = datetime.strptime(values[-1], "%B %d, %Y").date().isoformat()
        rows.append(row)
    expected = [(i + 1, f"{1836 + i // 4}-{3 * (i % 4 + 1):02d}") for i in range(years * 4)]
    observed = [(r["health_sample"], r["date"][:7]) for r in rows]
    dated = observed == expected and len(rows) == text.count("HOTFIX INFO health_sample=")
    totals = {field: sum(row[field] for row in rows) for field in FIELDS[1:]}
    required = Counter(health_observed_live_markets=years * 4, health_country_values_valid=years * 4)
    if years == 100:
        required["health_full_campaign_coverage"] = 1
    results = hotfix_testbed.RESULT.findall(text)
    passed = Counter(k for result, k in results if result == "PASS")
    failed = Counter(k for result, k in results if result == "FAIL")
    complete = text.count("HOTFIX SUITE COMPLETE") == int(years == 100)
    consistent = all(0 < r["markets"] == r["mapped_rates"] and not r["invalid"]
                     and all(r[k] <= r["markets"] for k in FIELDS[3:-1]) for r in rows)
    assertions = passed == required and not failed and complete and consistent
    return rows, {
        "years_requested": years, "observations_expected": years * 4, "observations": len(rows),
        "scheduled_dates_ok": dated, "assertions_expected": required.total(),
        "assertions_passed": (passed & required).total(), "unexpected": dict(passed - required),
        "failed": dict(failed), "assertion_gate": assertions, "totals": totals,
        "first": rows[0] if rows else None, "last": rows[-1] if rows else None,
    }


def run(source, years, contracts):
    import sweep
    name = datetime.now(timezone.utc).strftime("health_%Y%m%d_%H%M%S_%f")
    root = quick.ROOT / "runs" / name
    identity = quick.beta_identity(source)
    mod = root / "mod"
    shutil.copytree(source, mod)
    if quick.beta_identity(mod)["source_tree_sha256"] != identity["source_tree_sha256"]:
        raise ValueError("The staged copy differs from the selected build")
    additions = {**probe.files(), **{path: (FIXTURES / filename).read_text(encoding="utf-8-sig")
                                    for path, filename in SCRIPTS.items()}}
    for path, contents in additions.items():
        mechanics.inject(mod / path, contents)
    staged = release_guard.hashes(mod)
    until = f"{1836 + years}.1.1"
    print(f"Campaign to {until}, {root}", flush=True)
    sweep.run(name, {"test": mod}, 1, until, 1, timeout=30 + 8 * years)
    evidence = quick.ROOT / "runs" / f"sweep_{name}/test_01"
    log, errors, info = (evidence / file for file in ("assertions.log", "error.log", "meta.json"))
    text = log.read_text(encoding="utf-8-sig", errors="replace") if log.exists() else ""
    meta = json.loads(info.read_bytes()) if info.is_file() else {}
    rows, summary = samples(text, years)
    with (root / "quarters.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["date", *FIELDS])
        writer.writeheader()
        writer.writerows(rows)
    gate = hotfix_testbed.check_error_logs([errors]) if errors.is_file() else {"blocking_error_count": None}
    cumulative = meta.get("error_log_cumulative") is True and errors.is_file()
    unchanged = quick.beta_identity(source) == identity and release_guard.hashes(mod) == staged
    if contracts:
        contract_guard.recheck(contracts)
    reached = meta.get("status") == "done" and mechanics.reached(meta, until)
    ok = (reached and unchanged and cumulative and gate["blocking_error_count"] == 0
          and summary["assertion_gate"] and summary["scheduled_dates_ok"])
    report = {**identity, **(contracts or {}), **summary, "until": until, "meta": meta, "passed": ok,
              "full_campaign_passed": ok and years == 100, "date_reached": reached, "copy_unchanged": unchanged,
              "error_gate": {**gate, "cumulative": cumulative, "passed": cumulative and not gate["blocking_error_count"]},
              "injected_sha256": {key: staged[key] for key in additions},
              "evidence_sha256": {p.name: mechanics.digest(p) for p in (log, errors, info, root / "quarters.csv")
                                  if p.is_file()}}
    (root / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)}/{4 * years} quarters, {summary['assertions_passed']}/{summary['assertions_expected']} "
          f"assertions, {gate['blocking_error_count']} blocking errors. {'PASS' if ok else 'FAIL'}.")
    return int(not ok)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--contracts-ref", help="Pin to the reviewed test commit")
    parser.add_argument("--years", type=int, default=100, help="Use 1 for a pilot. Only 100 counts as a full run.")
    args = parser.parse_args()
    if not 1 <= args.years <= 100:
        parser.error("Choose between 1 and 100 years")
    pin = contract_guard.pin(args.contracts_ref) if args.contracts_ref else None
    return run(args.engine.resolve(), args.years, pin)


if __name__ == "__main__":
    raise SystemExit(main())
