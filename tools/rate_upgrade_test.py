"""Carry actual Bank Rate choices across two game processes and a change of release."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil

import contract_guard
import hotfix_testbed
import mechanics_testbed as mechanics
import probe
import quick_test
import release_guard


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/manual/rate_upgrade"
RELEASES = {
    ("stable", "1.5.1"): ROOT / "releases/Speculative_Markets_1.5.1.manifest.json",
    ("beta", "1.5.2-beta.1"): ROOT / "beta/release_152/releases/Speculative_Markets_Beta_1.5.2-beta.1.manifest.json",
    ("beta", "1.5.2-beta.2"): ROOT / "beta/release_152b2c/releases/Speculative_Markets_Beta_1.5.2-beta.2.manifest.json",
}
START = """on_monthly_pulse_country = { on_actions = { spec_mechanics_upgrade_start } }
spec_mechanics_upgrade_start = {
    trigger = { c:GBR ?= this has_variable = spec_conf NOT = { has_variable = spec_test_upgrade_started } }
    effect = {
        set_variable = spec_test_upgrade_started
        trigger_event = { id = spec_mechanics_rate_upgrade.1 }
    }
}
"""


def stage(source, folder, phase, *, old_probe=False):
    original = release_guard.hashes(source)
    shutil.copytree(source, folder)
    if release_guard.hashes(folder) != original:
        raise ValueError("Save test copy differs from the selected release")
    for rel, text in probe.files(clock=not old_probe).items():
        mechanics.inject(folder / rel, text)
    if phase != "target":
        mechanics.inject(folder / "common/on_actions/zz_spec_mechanics_upgrade.txt", START)
    event = folder / "events/zz_spec_mechanics_upgrade.txt"
    script = (FIXTURES / (phase + ".txt")).read_text(encoding="utf-8-sig")
    mechanics.inject(event, script)
    files = release_guard.hashes(folder)
    return script, {k: v for k, v in files.items() if k not in original}


def evaluate(folder, script, channel, until, *, target=False, checkpoint=None):
    """Only the selected channel's branch should run. Every other result is unexpected."""
    opposite = "stable_" if channel == "beta" else "beta_"
    expected = Counter(k for k in re.findall(r'"HOTFIX PASS (\w+)"', script) if not k.startswith(opposite))
    meta, assertions, errors = (folder / name for name in ("meta.json", "assertions.log", "error.log"))
    info = json.loads(meta.read_text()) if meta.exists() else {}
    text = assertions.read_text(encoding="utf-8-sig") if assertions.exists() else ""
    results = hotfix_testbed.RESULT.findall(text)
    counts = Counter(name for status, name in results if status == "PASS")
    seen = Counter(name for _, name in results)
    failed = [name for status, name in results if status == "FAIL"]
    gate = hotfix_testbed.check_error_logs([errors] if errors.is_file() else [])
    assertions_ok = (bool(expected) and counts == expected and not failed
                     and text.count("HOTFIX SUITE COMPLETE") == int(target)
                     and text.count(f"HOTFIX UPGRADE SEED READY {channel}") == int(not target))
    errors_ok = errors.is_file() and info.get("error_log_cumulative") is True and gate["blocking_error_count"] == 0
    completed = info.get("status") == "done" and mechanics.reached(info, until)
    saved = bool(checkpoint and checkpoint.is_file() and checkpoint.stat().st_size)
    if target and saved:
        saved = info.get("save") == checkpoint.stem and info.get("loaded_save_sha256") == mechanics.digest(checkpoint)
    return {"meta": info, "until": until, "passed": list(counts.elements()), "failed": failed,
            "missing": list((expected - seen).elements()), "extra": list((seen - expected).elements()),
            "assertion_gate": assertions_ok, "error_gate": errors_ok, "checkpoint_verified": saved,
            "evidence_sha256": {p.name: mechanics.digest(p) for p in (meta, assertions, errors) if p.is_file()},
            **gate, "ok": completed and saved and assertions_ok and errors_ok}


def run(prior, target, contracts=None, replay=None):
    import sweep
    meta = json.loads((prior / ".metadata/metadata.json").read_text(encoding="utf-8-sig"))
    channel = "beta" if meta["id"] == "speculative_markets_beta" else "stable"
    release = RELEASES.get((channel, meta["version"]))
    if release is None:
        raise ValueError("Select stable 1.5.1 or a published 1.5.2 beta")
    record = release_guard.verify_manifest(release, meta, release_guard.hashes(prior), beta=channel == "beta")
    identity = quick_test.beta_identity(target)
    name = datetime.now(timezone.utc).strftime(f"upgrade_{channel}_%Y%m%d_%H%M%S_%f")
    root = ROOT / "runs" / name
    before, after = root / "before/mod", root / "after/mod"
    # Old checkpoints include the full economic probe in their staged hashes.
    # Reconstruct it only when validating that exact pre-existing evidence.
    previous = json.loads(replay.read_text()) if replay else None
    old_probe = bool(replay and previous.get("source_clock") != "game_date")
    source_script, source_files = stage(prior, before, channel, old_probe=old_probe)
    target_script, target_files = stage(target, after, "target")
    report = {**identity, **(contracts or {}), "prior": meta["version"], "prior_archive_sha256": record["archive_sha256"],
              "source_clock": "economic" if old_probe else "game_date",
              "injected_sha256": {"before": source_files, "after": target_files}, "ok": False}
    output = root / "report.json"
    print(f"Testing {meta['version']} -> {identity['source_version']}. Report {output}", flush=True)
    start, end = "1836.2.5", "1836.3.25"
    origin = name
    if replay:
        origin = replay.resolve().parent.name
        if (not re.fullmatch(rf"upgrade_{channel}_\d{{8}}_\d{{6}}_\d{{6}}", origin)
                or previous["prior_archive_sha256"] != record["archive_sha256"]
                or previous["injected_sha256"]["before"] != source_files):
            raise ValueError("The previous report used a different source or setup")
        report["replayed_from"] = origin
    else:
        sweep.run(name + "_before", {"test": before}, 1, start, 1, capture_save=True)
    seed = ROOT / "runs" / f"sweep_{origin}_before/test_01"
    checkpoint = seed / "checkpoint.v3"
    report["before"] = evaluate(seed, source_script, channel, start, checkpoint=checkpoint)
    if replay and (previous["before"]["evidence_sha256"] != report["before"]["evidence_sha256"]
                   or previous["checkpoint_sha256"] != mechanics.digest(checkpoint)):
        raise ValueError("The saved game or its original evidence has changed")
    output.write_text(json.dumps(report, indent=2) + "\n")
    if report["before"]["ok"]:
        report["checkpoint_sha256"] = mechanics.digest(checkpoint)
        sweep.run(name + "_after", {"test": after}, 1, end, 1, save=checkpoint)
        loaded = ROOT / "runs" / f"sweep_{name}_after/test_01"
        report["after"] = evaluate(loaded, target_script, channel, end, target=True, checkpoint=checkpoint)
        report["ok"] = (report["after"]["ok"] and mechanics.digest(checkpoint) == report["checkpoint_sha256"]
                        and quick_test.beta_identity(target) == identity and release_guard.hashes(prior) == record["files_sha256"])
    if contracts:
        try:
            contract_guard.recheck(contracts)
        except (ValueError, OSError) as exc:
            report.update(ok=False, contract_error=str(exc))
    output.write_text(json.dumps(report, indent=2) + "\n")
    for phase in ("before", "after"):
        if phase in report:
            step = report[phase]
            print(f"{phase}: {len(step['passed'])} passed, {len(step['failed'])} failed, "
                  f"{len(step['missing'])} missing, {step['blocking_error_count']} blocking errors", flush=True)
    return int(not report["ok"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior", type=Path, required=True,
                        help="Released stable 1.5.1 or extracted 1.5.2-beta.1 or 1.5.2-beta.2")
    parser.add_argument("--engine", type=Path, required=True, help="Target beta")
    parser.add_argument("--replay", type=Path, help="Reuse the exact checkpoint of an earlier two-process report")
    parser.add_argument("--contracts-ref", help="Require test inputs at the reviewed commit")
    args = parser.parse_args()
    pin = contract_guard.pin(args.contracts_ref) if args.contracts_ref else None
    raise SystemExit(run(args.prior.resolve(), args.engine.resolve(), pin, args.replay))
