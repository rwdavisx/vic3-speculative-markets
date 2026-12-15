# Speculative Markets - Beta

The [last confirmed public beta](../RELEASE_1.5.2.md) is **1.5.2-beta.2** from December 10, 2026. **1.5.2-beta.3** is a local candidate. The [stable release](../RELEASE_1.5.1.md) is **1.5.1**.

Enable **one channel only**. Beta is a complete mod with its own launcher name and ID `speculative_markets_beta`. Stable uses `speculative_markets`. Both define the same game objects. Set the load order manually since the game rejects the launcher's conflict relationships. With [CMF](../compatibility/cmf/README.md), load CMF first, one channel second and the optional patch last.

Keep a separate playset and a copy of the original save. A beta save may depend on content absent in older releases.

## Standalone build

Run these commands from the repository root.

```powershell
py -3 -B beta/build.py --generate --out beta/release_152b3 --revision 3
py -3 -B tools/quick_test.py --engine beta/release_152b3/mod --contracts-ref HEAD
```

The generator creates a new `SPEC_MOD_OUT` under `build_scratch/beta/`, copies the stable thumbnail, checks localization and validates the generated source. Packaging changes only launcher metadata. The builder does not install, enable or upload a mod.

The release folder's `tuning.json` takes precedence over `SPEC_TUNING` and `tools/tuning.json`. This candidate uses the public beta.2 settings from `d8e6e02`. For a subsequent revision, select a new folder under `beta/`, put the agreed settings in its `tuning.json` and commit those settings. Increment the revision whenever the packaged content changes. The builder refuses to overwrite an existing archive, a conflicting versioned manifest or modified generated content.

| Output under the selected directory | Purpose |
| --- | --- |
| `mod/` | Installable beta. Use this directory for engine tests. |
| `releases/Speculative_Markets_Beta_<version>.zip` | Reproducible archive with the mod files at its root. |
| `releases/Speculative_Markets_Beta_<version>.manifest.json` | Immutable per-file source and package hashes, archive hash and pinned settings hash when supplied. |
| `build_manifest.json` | Local record of the current output and source directory. |

For an existing checked base build, use `--source PATH` instead of `--generate` and supply the intended `--out` and `--revision`. Include the original thumbnail. Keep debug scripts and test fixtures outside that folder. The older `beta/mod/` output has a separate history. Check the exact candidate path before testing.

Follow [release testing](../RELEASE_TESTING.md) for isolated, save upgrade and live checks.

## Historical cautions

Steam verified **1.2.0-beta.1** on November 19, 2026 (interest group stances, Monetary Standard, Financial Integration; see `workshop/new_items.md` for its validation scope). Before that, Steam verified **1.1.5-beta.2** on November 17, 2026 (US Eastern). It adds Banking breakdowns, a risk sort for goods, recovery and Great Issue timers, and clearer explanations for panic recalls, failed pledges, charter changes, and Shore Up. The packaged beta passed 295 assertions across 23 scenarios in one game instance. See the [verification record](../tests/mechanics/verification_finance_readability_115b2.json).

**Do not use 1.0.3-beta.1.** It failed runtime verification because notification multipliers were blank. Its archive remains immutable; only revision 2 was published.

**Do not use 1.0.2-beta.1.** Its archived ZIP is retained unchanged for the audit, with a `.rejected.json` record. The game rejected its `incompatible_with` metadata field. Revision 2 removes that field; gameplay files are unchanged.
