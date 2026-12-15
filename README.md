# Speculative Markets

A Victoria 3 mod about investment, booms, financial panics and the policies used to manage them. The current test environment runs Victoria 3 **1.15.3**.

| Channel | Last verified Workshop release | Release record |
| --- | --- | --- |
| [Stable](https://steamcommunity.com/sharedfiles/filedetails/?id=3831434383) | 1.5.1 | [December 8](RELEASE_1.5.1.md) |
| [Beta](https://steamcommunity.com/sharedfiles/filedetails/?id=3839275304) | 1.5.2-beta.5 | [December 15](RELEASE_1.5.2.md) |
| [Morgenroete patch](https://steamcommunity.com/sharedfiles/filedetails/?id=3839705018) | 1.5.1 | [Goods and load order](compatibility/morgenroete/README.md) |
| [Tech & Res patch](https://steamcommunity.com/sharedfiles/filedetails/?id=3841713072) | 1.4.1 | [Goods and load order](compatibility/techres/README.md) |
| [Better Politics Mod patch](https://steamcommunity.com/sharedfiles/filedetails/?id=3844392018) | 1.3.1 | [Interest groups and load order](compatibility/bpm/README.md) |
| [Optional CMF patch](https://steamcommunity.com/sharedfiles/filedetails/?id=3839275348) | 1.1.1 | [Compatibility and load order](compatibility/cmf/README.md) |

Enable exactly one Speculative Markets channel. With Community Mod Framework, load CMF first, the chosen channel second and the optional compatibility patch last. Use a separate playset and a copy of your save when testing a beta.

The published goods and politics patches replace files from stable 1.5.1. For a newer beta, build a matching patch in a separate directory. [Compatibility testing](RELEASE_TESTING.md#optional-compatibility-patches) lists the commands.

## Start here

- [Bank Rate](BANK_RATE.md) explains when to tighten, how confidence costs work and how old saves migrate.
- [Release testing](RELEASE_TESTING.md) covers independent rule tests, isolated game runs and live checks.
- [Mechanics audit](MECHANICS_AUDIT.md) tracks open questions. Balance is frozen during this work.
- [Beta builds](beta/README.md) covers standalone packaging, settings and immutable release archives.

## Build a local candidate

The generators live under `tools/`. Edit them there and regenerate. Keep `mod/` matched to the released stable snapshot. The working generator can be ahead of that snapshot. Use the release-specific paths below for the 1.5.2-beta.5 build. The older `beta/mod/` folder is historical.

Use Windows with Python 3.13, Pillow, NumPy and an installed copy of Victoria 3. The tools look in common Steam libraries. Set `VIC3_DIR` to the Victoria 3 directory containing `game/` and `binaries/` for another install. Engine tests need a local game profile. Launch the game once to create it. CMF checks use the installed framework.

For a nonstandard setup, `VIC3_WORKSHOP` selects the Workshop content folder ending in `529340`, `VIC3_USER_DIR` selects the directory containing `pdx_settings.json` and `SPEC_TEST_WORK` selects a separate location for disposable user folders and test seeds. New checkouts use `build_scratch/vic` unless an existing shared seed directory is available. Logs, saves, crash dumps and disposable builds stay outside Git.

```powershell
py -3 -B tools/quick_test.py
py -3 -B beta/build.py --generate --out beta/release_152b5 --revision 5
py -3 -B tools/quick_test.py --engine beta/release_152b5/mod --contracts-ref b95ea93d3d43ba5be48c8a78acccc0c0aa6bc26b
```

This build takes its balance settings from `beta/release_152b5/tuning.json`, matching the public beta. Two later tuning experiments remain in `tools/tuning.json`. The builder uses a private generation folder and checks the archive against the versioned manifest. Choose a fresh revision and output folder for changed bytes.

## Distribution

Packaging never publishes a mod. After beta verification and an explicit release decision, regenerate stable with the **same settings**, compare every gameplay file with the tested beta, then package with `tools/package_release.py`. Use `tools/stage_workshop.py` to verify the intended channel and archive. Uploads require a separate explicit action. Keep Workshop credentials and receipts local.

See [AGENTS.md](AGENTS.md) for project conventions.
