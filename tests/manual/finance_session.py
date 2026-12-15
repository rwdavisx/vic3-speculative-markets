"""Prepare a private interactive game. A log report cannot certify visible UI behavior."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import game_path
import hotfix_testbed
import launch
import mechanics_testbed as mechanics
import observe
import quick_test
import release_guard


# Start at five months of leverage while the player can act. The decision lets
# the tester restore that state after checking the real, unmodified controls.
CREDIT = {
    "common/on_actions/zz_spec_mechanics_credit.txt": """
on_monthly_pulse_country = { on_actions = { spec_mechanics_credit_start } }
spec_mechanics_credit_start = {
    trigger = { is_player = yes has_variable = spec_conf NOT = { has_variable = spec_mechanics_credit_ready } }
    effect = {
        set_variable = spec_mechanics_credit_ready
        trigger_event = { id = spec_mechanics_credit.1 days = 1 }
    }
}
""",
    "common/decisions/zz_spec_mechanics_credit.txt": """
spec_mechanics_credit_reset = {
    is_shown = { is_player = yes has_variable = spec_conf }
    possible = { always = yes }
    ai_chance = { value = 0 }
    when_taken = { trigger_event = { id = spec_mechanics_credit.1 } }
}
""",
    "localization/english/zz_spec_mechanics_credit_l_english.yml": """l_english:
 spec_mechanics_credit_reset: "Inspect cheap credit"
 spec_mechanics_credit_reset_desc: "Restore five months of leverage and a Very Low Bank Rate in this test."
""",
    "events/zz_spec_mechanics_credit.txt": """
namespace = spec_mechanics_credit
spec_mechanics_credit.1 = {
    type = country_event
    hidden = yes
    immediate = {
        if = { limit = { NOT = { has_technology_researched = central_banking } } add_technology_researched = central_banking }
        remove_variable = spec_panic
        remove_variable = spec_crunch
        remove_variable = spec_heat
        remove_variable = spec_risk_top
        remove_variable = spec_rate_paid
        set_variable = spec_debt_units_v2
        set_variable = { name = spec_conf value = 75 }
        set_variable = { name = spec_conf_shown value = 75 }
        set_variable = { name = spec_conf_aim value = 75 }
        set_variable = { name = spec_conf_step value = 0 }
        set_variable = { name = spec_debt value = { value = spec_lev_income multiply = 5 } }
        set_variable = { name = spec_rate_start value = 2 }
        spec_stance_to_cheap = yes
        debug_log = "CREDIT SAMPLE leverage=[THIS.ScriptValue('spec_lev')] rate=[THIS.ScriptValue('spec_bank_rate_pct')]"
    }
}
""",
}


def prepare(source, case, patch=None, cmf=None):
    identity = quick_test.beta_identity(source)
    run = ROOT / "runs" / datetime.now(timezone.utc).strftime(f"live_{case}_%Y%m%d_%H%M%S_%f")
    mod = run / "mod"
    order = [mod]
    if patch:
        cmf = (cmf or game_path.WORKSHOP / "3385002128").resolve()
        for parent, expected in ((cmf, "com.github.Victoria-3-Modding-Co-op.Community-Mod-Framework"),
                                 (patch, "speculative_markets_cmf_compat")):
            meta = json.loads((parent / ".metadata/metadata.json").read_bytes())
            if meta["id"] != expected:
                raise ValueError(f"Wrong mod in the CMF load order: {parent}")
            identity[expected] = {"version": meta["version"], "metadata_sha256": mechanics.digest(parent / ".metadata/metadata.json")}
        identity["patch_files_sha256"] = release_guard.hashes(patch)
        order = [cmf, mod, patch]
    if case in ("war_campaign", "late_peace"):
        mechanics.prepare(source, mod, case)
    else:
        original = release_guard.hashes(source)
        shutil.copytree(source, mod)
        if release_guard.hashes(mod) != original:
            raise ValueError("The selected beta did not copy exactly")
        if case == "credit":
            for name, contents in CREDIT.items():
                mechanics.inject(mod / name, contents)
        injected = {k: v for k, v in release_guard.hashes(mod).items() if k not in original}
        (mod / "mechanics-test-manifest.json").write_text(json.dumps({
            "suite": case, "source_sha256": original, "injected_sha256": injected,
            "warning": "Interactive test only. Never package this folder."}, indent=2), encoding="utf-8")
    settings = run / "settings"
    settings.mkdir()
    prefs = json.loads((observe.DOCS / "pdx_settings.json").read_bytes())
    private = {k: prefs.get(k, {}) for k in ("game", "Graphics", "GUI", "interface")}
    private["game"].update(save_to_cloud=False, save_on_exit=False, autosave="never", pause_on_event=True)
    private["Graphics"].update(display_mode="windowed", resolution="1920x1080", vsync=True)
    private["GUI"]["scale"] = "1"
    (settings / "pdx_settings.json").write_text(json.dumps(private, indent=2), encoding="utf-8")
    (run / "session.json").write_text(json.dumps({
        **identity, "case": case, "order": [str(path) for path in order],
        "staged_sha256": release_guard.hashes(mod)}, indent=2), encoding="utf-8")
    return run, order


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--case", choices=["clean", "credit", "war_campaign", "late_peace"], default="clean")
    parser.add_argument("--patch", type=Path, help="Use CMF and this compatibility patch")
    parser.add_argument("--cmf", type=Path, help="Override the installed framework location")
    parser.add_argument("--launch", action="store_true", help="Open the interactive game after preparation")
    args = parser.parse_args()
    if args.cmf and not args.patch:
        parser.error("--cmf requires --patch")
    run, order = prepare(args.engine.resolve(), args.case, args.patch.resolve() if args.patch else None, args.cmf)
    print(f"Session: {run}", flush=True)
    if not args.launch:
        return 0
    code = launch.launch(run, run / "settings", load_order=order)
    errors, debug = run / "error_mirror.log", run / "debug_mirror.log"
    report = hotfix_testbed.check_error_logs([errors]) if errors.is_file() else {"blocking_error_count": None}
    session = json.loads((run / "session.json").read_bytes())
    report["game_exit"] = code
    report["evidence_sha256"] = {p.name: mechanics.digest(p) for p in (debug, errors) if p.exists()}
    report["copy_unchanged"] = session["staged_sha256"] == release_guard.hashes(run / "mod")
    if args.case in ("war_campaign", "late_peace") and debug.exists() and errors.exists():
        report["war"] = mechanics.assess(run / "mod", [debug], [errors])
    report["logs_ok"] = (code == 0 and report["blocking_error_count"] == 0 and report["copy_unchanged"]
                         and debug.exists() and report.get("war", {}).get("assertion_gate", True))
    (run / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Process and logs: {report['logs_ok']}. Record the visible UI separately.")
    return int(not report["logs_ok"])


if __name__ == "__main__":
    raise SystemExit(main())
