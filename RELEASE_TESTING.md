# Release testing

## Daily checks

Run `py -3 -B tools/quick_test.py` from the repository root. This runs the Python tests, checks the released stable snapshot against its manifest and tests the CMF builder in parallel. Use `--source PATH` for a separate generated base build. Read any reported skips. A skipped CMF check leaves parent compatibility unverified.

## Two independent roles

1. **Rule author** — give a second model the player-facing rule, frozen beta, fixture format and relevant prior release notes. Ask for exact results, thresholds on both sides, negative controls and at least one way a plausible wrong implementation would fail. For example, testing a paid rate rise requires observing confidence after a retrace and a second rise in the same month.
2. **Implementer** — commit the reviewed tests independently and record their commit with `git rev-parse HEAD`. Run them against the frozen beta. Preserve the failure report. Change the generator or simulator and build a disposable candidate.
3. **Review** — run the same tests against the candidate, then the related regressions. When a fixture contradicts a documented rule or omits required state, send the observed values and rule back to the test author. Commit any agreed fixture correction separately and repeat both runs. Leave a disputed rule open.

Use `--contracts-ref` with the original review commit, even if production has moved ahead. It checks tracked and untracked Python, text and JSON inputs under `tests/` before and after execution. Generated `verification_*` evidence is excluded. The reports include the commit and a digest of the test inputs. The runner cannot determine who authored a test. Record the actual division of work and any single-model exceptions.

## One game for quick feedback

```powershell
$beta = 'beta/release_152b5/mod'
$review = 'b95ea93d3d43ba5be48c8a78acccc0c0aa6bc26b'
py -3 -B tools/quick_test.py --engine $beta --contracts-ref $review
```

The example pins the tests for 1.5.2-beta.5. For new development, capture `$review = git rev-parse HEAD` immediately after the test commit. The runner checks the beta ID, manifest, archive if present, pinned settings and fixture boundaries. To compare against a base build, also pass `--source PATH` using the standalone source printed by the beta builder. Only launcher metadata may differ.

The default batch runs 29 suites in a single disposable world. Use `--cases bank_display renown_reach` to narrow it. Cases can change another case's balances, laws or rivals. Exercise new groupings in both orders before adding them. A missing, duplicate, failed or unexpected assertion, an incomplete suite, a crash, an early end date or a blocking log entry fails the batch.

## One world per mechanic

```powershell
py -3 -B tools/mechanics_audit.py --engine $beta --cases bank_rate_legacy ai_quotes --contracts-ref $review
py -3 -B tools/mechanics_audit.py --engine $beta --cases blue_chips blue_expiry --contracts-ref $review
py -3 -B tools/mechanics_audit.py --engine $beta --group all --contracts-ref $review
```

The selected cases and the full audit are alternative scopes. The full run takes several hours. Use `--group immediate` for one-event cases, `extra` for immediate cases outside the quick batch, `calendar` for dated timelines or `reload` for the four two-process save tests. The reload cases verify that the second game read the exact checkpoint from the first. The repeated campaign must reach all scheduled observations.

The audit writes an incremental index under `runs/audit_*/index.json`. Every row names a raw report, its digest, assertion counts, dates and a separate cumulative error-log result. An interrupted index with `finished: false` is incomplete. Check failures even when every assertion passed. The two manual war cases and the optional compatibility cases in [calendar.json](tests/mechanics/calendar.json) have separate requirements and are outside the standalone count.

For a full candidate, use the exact index and one-game report printed by the preceding commands. Run the verifier in the same checkout before removing raw evidence.

```powershell
py -3 -B tools/verify_audit.py --engine $beta --contracts-ref $review --index runs/AUDIT_DIRECTORY/index.json --quick runs/QUICK_DIRECTORY/report.json --out runs/verified.json
```

It recreates the disposable test scripts, compares the loaded game files, re-reads every raw report, assertion log, error log and date, and checks the saved-game hashes. A partial selection cannot produce a full verification record. The one-game batch repeats some isolated checks, so keep its count separate.

The calendar probe in test worlds reads the native `game_date` value. The 365-day calendar has no leap years. The console observation mode still exposes detailed country economics. Its interface clock can trigger a game-state assertion in a headless process. Keep that telemetry out of regression runs.

## Long campaign

```powershell
py -3 -B tools/campaign_health.py --engine $beta --contracts-ref $review --years 1
py -3 -B tools/campaign_health.py --engine $beta --contracts-ref $review
```

The first command checks the observer for one year. The second starts a fresh campaign, samples active markets every quarter for a century and writes `quarters.csv` and `report.json` under `runs/health_*`. Check exact quarter coverage, positive observations and the cumulative game log. Country counts include repeat observations across quarters. The campaign measures rule consistency and stability, not the quality of a balance choice.

## Save upgrades

```powershell
py -3 -B tools/rate_upgrade_test.py --prior mod --engine $beta --contracts-ref $review
py -3 -B tools/rate_upgrade_test.py --prior PATH_TO_EXTRACTED_BETA_1 --engine $beta --contracts-ref $review
py -3 -B tools/rate_upgrade_test.py --prior PATH_TO_EXTRACTED_BETA_2 --engine $beta --contracts-ref $review
```

The prior build must match the release manifest for stable 1.5.1 or the first or second public 1.5.2 beta. Each run seeds a private save through the old rate controls, then opens it with the target beta. Use `--replay runs/upgrade_.../report.json` to run a different target on the identical local save. The original checkpoint, setup scripts and recorded evidence are verified again.

## Optional compatibility patches

Each goods or politics patch replaces generated files. Rebuild it for the exact selected channel, even if an older patch appears to load. Use fresh output directories for every build. A pinned `tuning.json` beside the parent mod takes precedence. For an unpinned development build, pass the same `--tuning PATH` to each builder. Without either, the builders use `tools/tuning.json`. They ignore unrelated feature settings, run the base and extended checks and record the chosen tuning hash.

```powershell
$beta = 'beta/release_152b5/mod'
$overlay = 'runs/patches_152b5'
py -3 -B compatibility/cmf/build.py --spec $beta --out "$overlay/cmf/mod"
py -3 -B tools/morgenroete_build.py --parent $beta --out "$overlay/mr" --version 1.5.2-test
py -3 -B tools/techres_build.py --parent $beta --out "$overlay/tr" --version 1.4.2-test
py -3 -B compatibility/bpm/build.py --parent $beta --out "$overlay/bpm" --version 1.3.2-test
```

Use the reviewed test revision in `$review`. The following examples each run one private world. Add `--check` to verify only the versions, manifests, settings and load order. The engine loads CMF, the selected upstream mod, the disposable beta copy, its matching patch and the CMF patch in that order. Rebuild if a parent changed. Keep the original and the optional patch directories separate.

```powershell
$common = @('--engine', $beta, '--contracts-ref', $review, '--cmf-patch', "$overlay/cmf/mod")
py -3 -B tools/compatibility_test.py @common --patch "$overlay/mr/mod" --case morgenroete
py -3 -B tools/compatibility_test.py @common --patch "$overlay/mr/mod" --case morgenroete_endings
py -3 -B tools/compatibility_test.py @common --patch "$overlay/mr/mod" --case mr_campaign_invariants
py -3 -B tools/compatibility_test.py @common --patch "$overlay/tr/mod" --case techres_goods
py -3 -B tools/compatibility_test.py @common --patch "$overlay/bpm/mod" --case bpm_goods
```

Use `--save PATH --until YYYY.M.D` with `morgenroete_migration` or `old_bridge_migration`. The first requires a pre-existing Morgenroete game with the three test industries. The second requires a checkpoint from the obsolete third-party bridge. Record the provenance of each save separately. A new campaign cannot establish migration.

## Live and release evidence

- Record the game version, package version, archive hash, tested commit, reports, assertion results and blocking errors. Distinguish nonblocking engine warnings from an empty log. Keep failed runs and retries.
- Verify visible text, disabled and selected states, affordable actions and resulting values in the running game. Check the journal shortcut and the goods route in-game, including the selected tabs, native panels and CMF transitions. [Version 1.0.5](HOTFIX_1.0.5.md) removed the individual goods shortcut. On current builds confirm that the journal opens Speculation and the Finance sidebar replaces the goods panel with Overview. Test a direct goods shortcut too if the selected build provides one.
- Rebuild [CMF compatibility](compatibility/cmf/README.md) after either parent's GUI changes. Record the parent versions and any changed patch bytes.
- Keep separate evidence for real peace or capitulation actions. Headless fixtures cannot establish live UI or war outcomes.
- Keep disposable copies, saves, logs and fixtures outside the package. Run `py -3 -B tools/stage_workshop.py beta PATH_TO_ZIP --check` for a temporary preview of the channel, manifest, content and thumbnail. This leaves the registered staging area untouched. Only a successful Workshop upload and verification establish publication.
