"""Run one isolated compatibility suite against the actual separate mods in load order.

Use the private directories produced by the patch builders, including their parent manifests.
Migration suites additionally require an original save and a suitable exclusive end date.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import contract_guard
from game_path import WORKSHOP
import mechanics_testbed as mechanics
import patch_build
import probe
import quick_test as quick
import sweep


STACKS = {
    "speculative_markets_morgenroete": ("2889925770", "2889925770", "morgenroete",
        ("morgenroete", "morgenroete_endings", "mr_campaign_invariants", "morgenroete_migration",
         "old_bridge_migration")),
    "speculative_markets_techres": ("3472248460", "tech.res", "techres", ("techres_goods",)),
    "speculative_markets_bpm_compat": ("2932134122", "2932134122", "bpm", ("bpm_goods",)),
}


def metadata(folder):
    return json.loads((folder / ".metadata/metadata.json").read_text(encoding="utf-8-sig"))


def verify_stack(engine, patch, cmf, sidebar, case, other=None):
    """Bind both patches to this build, their dependencies and the files actually loaded."""
    patch_id = metadata(patch)["id"]
    if patch_id not in STACKS:
        raise ValueError(f"Unknown compatibility patch: {patch_id}")
    workshop, mod_id, key, suites = STACKS[patch_id]
    other = other or WORKSHOP / workshop
    if case not in suites or metadata(other)["id"] != mod_id:
        raise ValueError("The patch, test and selected dependency do not match")
    if metadata(engine)["id"] != "speculative_markets_beta":
        raise ValueError("A compatibility test requires a beta")
    detail = patch.parent / "manifest.json"
    record = json.loads(detail.read_bytes())
    selected = metadata(engine)
    if (record["parent_id"] != selected["id"] or record["parent_version"] != selected["version"]
            or record["parent_hashes"] != patch_build.hashes(engine)
            or record["patch_hashes"] != patch_build.hashes(patch)):
        raise ValueError("The patch or its parent differs from the tested build")
    if record["tuning_sha256"] != mechanics.digest(patch.parent / "tuning.json"):
        raise ValueError("Compatibility settings have changed")
    preset = engine.parent / "tuning.json"
    if preset.is_file() and record["tuning_sha256"] != mechanics.digest(preset):
        raise ValueError("The patch and parent use different tuning")
    peer_version = record["bpm_version"] if key == "bpm" else record[key + "_metadata"]["version"]
    if peer_version != metadata(other)["version"]:
        raise ValueError(f"The installed {key} version differs from the patch input")
    inputs = record["bpm_panel"] if key == "bpm" else record["upstream_inputs"]
    cmf_detail = sidebar.parent / "build_manifest.json"
    merge = json.loads(cmf_detail.read_bytes())
    if (metadata(sidebar)["id"] != "speculative_markets_cmf_compat"
            or merge["output_files"] != patch_build.hashes(sidebar)):
        raise ValueError("CMF patch differs from the recorded build")
    for root, files in ((other, inputs), (cmf, merge["parents"]["community_mod_framework"]["files"]),
                        (engine, merge["parents"]["speculative_markets"]["files"])):
        if not files or any(mechanics.digest(root / rel) != digest for rel, digest in files.items()):
            raise ValueError(f"Dependency changed since the compatibility build: {root.name}")
    order = sweep.mod_order(engine, (cmf, other), (patch, sidebar))
    return order, {
        "load_order": [{k: metadata(folder)[k] for k in ("id", "version")} for folder in order],
        "patch_manifest_sha256": mechanics.digest(detail),
        "cmf_manifest_sha256": mechanics.digest(cmf_detail), "tuning_sha256": record["tuning_sha256"],
    }


def run(args):
    contracts = contract_guard.pin(args.contracts_ref)
    engine, patch = args.engine.resolve(), args.patch.resolve()
    identity = quick.beta_identity(engine)
    stack = (engine, patch, args.cmf.resolve(), args.cmf_patch.resolve(), args.case, args.dependency)
    order, proof = verify_stack(*stack)
    print("Load order:", ", ".join(f"{m['id']} {m['version']}" for m in proof["load_order"]), flush=True)
    if args.check:
        return 0
    name = datetime.now(timezone.utc).strftime(f"compat_{args.case}_%Y%m%d_%H%M%S_%f")
    root = quick.ROOT / "runs" / name
    mod = root / "mod"
    manifest = mechanics.prepare(engine, mod, args.case, overlay=patch)
    if manifest["injected_sha256"].keys() & patch_build.hashes(patch).keys():
        raise ValueError("A patch file would replace a test helper")
    start = mechanics.digest(args.save) if args.save else None
    until = args.until or "1836.5.1"
    sweep.run(name, {"test": mod}, 1, until, 1, save=args.save, before=order[:2], after=order[3:])
    evidence = root.parent / ("sweep_" + name) / "test_01"
    result = mechanics.assess_run(mod, [(evidence, until)])
    result.update(**identity, **proof, **contracts, save_sha256=start, until=until)
    if start:
        result["save_verified"] = (start == result["segments"][0].get("loaded_save_sha256")
                                   and start == mechanics.digest(args.save))
        result["ok"] &= result["save_verified"]
    try:
        contract_guard.recheck(contracts)
        if verify_stack(*stack) != (order, proof) or quick.beta_identity(engine) != identity:
            raise ValueError("One of the compatibility inputs changed during the test")
    except (ValueError, OSError, KeyError) as exc:
        result.update(ok=False, verification_error=str(exc))
    output = root / "report.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"{args.case}: {len(result['passed'])} passed, {len(result['failed'])} failed, "
          f"{len(result['missing'])} missing, {result['blocking_error_count']} blocking errors. "
          f"{'PASS' if result['ok'] else 'FAIL'}. {output}")
    return int(not result["ok"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--patch", type=Path, required=True)
    parser.add_argument("--cmf-patch", type=Path, required=True)
    parser.add_argument("--cmf", type=Path, default=WORKSHOP / "3385002128")
    parser.add_argument("--dependency", type=Path, help="Override the installed dependency path")
    parser.add_argument("--case", required=True, choices=[case for *_, cases in STACKS.values() for case in cases])
    parser.add_argument("--contracts-ref", required=True)
    parser.add_argument("--save", type=Path, help="Original pre-upgrade .v3 checkpoint, used on a private copy")
    parser.add_argument("--until", help="Exclusive stop date in YYYY.M.D format")
    parser.add_argument("--check", action="store_true", help="Only check the build inputs and load order")
    args = parser.parse_args()
    if not args.check and args.case.endswith("_migration") and not (args.save and args.until):
        parser.error("Migration tests need both --save and --until")
    if args.save and not args.case.endswith("_migration"):
        parser.error("Use a fresh world for non-migration cases")
    try:
        if args.until:
            probe.day_number(datetime.strptime(args.until, "%Y.%m.%d"))
        return run(args)
    except (KeyError, ValueError, OSError) as exc:
        parser.exit(1, f"Compatibility check failed: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
