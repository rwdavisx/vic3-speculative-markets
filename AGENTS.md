# Release workflow

The user requested a separate beta distribution on November 13, 2026 to reduce disruption to stable subscribers.

- Keep `mod/` as the stable release output. Generate experiments into a separate `SPEC_MOD_OUT` directory and package them with `beta/build.py`.
- Test changes in the beta distribution before promoting them to stable. A focused, verified stable hotfix is appropriate for a reported broken feature.
- Run `py -3 -B tools/quick_test.py` for routine checks. For a stable or beta content release, add `--engine PATH_TO_BETA_MOD` to check the intended beta in one game process. Record the checks actually run and verify relevant live UI or war behavior separately. See `RELEASE_TESTING.md`.
- Stable uses `speculative_markets`; beta uses `speculative_markets_beta`. Enable exactly one. Never upload beta content to the stable Workshop item.
- The optional Community Mod Framework compatibility mod is separate under `compatibility/cmf/`. It loads after CMF and whichever Speculative Markets channel is enabled. Rebuild and retest it when either parent's GUI changes.
- Edit generators under `tools/`, then regenerate; do not maintain divergent handwritten copies of generated gameplay files.
- For Finance navigation changes, verify the journal and goods-panel Open Finance shortcuts in-game, including the selected tab, and exercise native/CMF panel transitions as applicable. Static handler checks alone are insufficient.
- Keep versioned release archives immutable, with hashes and precise validation notes. Do not describe a package as published unless a successful Workshop upload was observed.

See `beta/README.md`, `compatibility/cmf/README.md`, and `HOTFIX_1.0.2.md` for build commands and release details.

# Mechanics correctness before balance

- The user requested isolated, test-driven checks of each mechanic before further balance changes. Keep balance frozen while the open checks in `MECHANICS_AUDIT.md` remain.
- Reproduce a reported failure against a frozen beta, fix the generator, and rerun the case plus relevant regressions. A clean launch or static check is not proof that a mechanic works.
- Record assertion results and full error-log gates separately from live UI checks. Test fixtures must never enter a release package.
- CMF is now a periodic compatibility maintenance task, not the focus of the mechanics audit. Rebuild when its parent GUI changes and record whether the resulting patch bytes differ.

## Independent game rules

- Use separate models for the game rules and their implementation when available. Give a test author the intended player behavior, release evidence, fixture conventions and a frozen build. Keep proposed production changes out of that brief. If only one model is available, record the limitation and separate the review from the implementation.
- Have the test author write the expected outcomes first, including boundary values, unaffected controls and assertions on real game state. Commit those tests separately. Reproduce failures on the unchanged build before editing the generator.
- Pass the reviewed test commit to `--contracts-ref` on `quick_test.py`, `mechanics_audit.py` and `rate_upgrade_test.py`. Keep fixes to production and fixtures in separate commits. Return a disputed expectation to the test author with observed behavior and the rule behind it. Rerun both builds after correcting a fixture.
- Record who wrote the expectations, what failed before the fix and what passed afterward. A matching test hash proves the inputs were unchanged. It cannot prove independence or correctness on its own.
