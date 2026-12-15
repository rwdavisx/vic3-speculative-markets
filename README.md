# Speculative Markets

A Victoria 3 mod about investment, booms, financial panics and the policies used to manage them. The current test environment runs Victoria 3 **1.15.3**.

| Channel | Last verified Workshop release | Release record |
| --- | --- | --- |
| [Stable](https://steamcommunity.com/sharedfiles/filedetails/?id=3831434383) | 1.5.1 | [December 8](RELEASE_1.5.1.md) |
| [Beta](https://steamcommunity.com/sharedfiles/filedetails/?id=3839275304) | 1.5.2-beta.2 | [December 10 and local development](RELEASE_1.5.2.md) |
| [Optional CMF patch](https://steamcommunity.com/sharedfiles/filedetails/?id=3839275348) | 1.1.1 | [Compatibility and load order](compatibility/cmf/README.md) |

Enable exactly one Speculative Markets channel. With Community Mod Framework, load CMF first, the chosen channel second and the optional compatibility patch last. Use a separate playset and a copy of your save when testing a beta.

## Start here

- [Bank Rate](BANK_RATE.md) explains when to tighten, how confidence costs work and how old saves migrate.
- [Release testing](RELEASE_TESTING.md) covers independent rule tests, isolated game runs and live checks.
- [Mechanics audit](MECHANICS_AUDIT.md) tracks open questions. Balance is frozen during this work.
- [Beta builds](beta/README.md) covers standalone packaging, settings and immutable release archives.

## Build a local candidate

The generators live under `tools/`. Edit them there and regenerate. Keep `mod/` matched to the released stable snapshot. The working generator can be ahead of that snapshot. Use the release-specific paths below for the local 1.5.2-beta.3 candidate. The older `beta/mod/` folder is historical.

Use Windows with Python 3.13, Pillow, NumPy and an installed copy of Victoria 3. The tools look in common Steam libraries. Set `VIC3_DIR` to the Victoria 3 directory containing `game/` and `binaries/` for another install. Engine tests need local game data. CMF checks use the installed framework. Logs, saves, crash dumps and disposable builds stay outside Git.

```powershell
py -3 -B tools/quick_test.py
py -3 -B beta/build.py --generate --out beta/release_152b3 --revision 3
py -3 -B tools/quick_test.py --engine beta/release_152b3/mod --contracts-ref HEAD
```

This build takes its balance settings from `beta/release_152b3/tuning.json`, matching the public beta. Two later tuning experiments remain in `tools/tuning.json`. The candidate uses a private generation folder and checks the archive against the versioned manifest. Choose a fresh revision and output folder for changed bytes.

## Distribution

Packaging never publishes a mod. After beta verification and an explicit release decision, regenerate stable with the **same settings**, compare every gameplay file with the tested beta, then package with `tools/package_release.py`. Use `tools/stage_workshop.py` to verify the intended channel and archive. Uploads require a separate explicit action. Keep Workshop credentials and receipts local.

See [AGENTS.md](AGENTS.md) for project conventions.
