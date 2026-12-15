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
$beta = 'beta/release_152b3/mod'
$review = git rev-parse HEAD
py -3 -B tools/quick_test.py --engine $beta --contracts-ref $review
```

Capture `$review` immediately after the test commit for new development. For an existing release, use its recorded test commit. The beta ID, manifest, archive if present, pinned settings and fixture boundaries are checked. To compare against a base build, also pass `--source PATH` using the standalone source printed by the beta builder. Only launcher metadata may differ.

The default batch runs 29 suites in a single disposable world. Use `--cases bank_display renown_reach` to narrow it. Cases can change another case's balances, laws or rivals. Exercise new groupings in both orders before adding them. A missing, duplicate, failed or unexpected assertion, an incomplete suite, a crash, an early end date or a blocking log entry fails the batch.

## One world per mechanic

```powershell
py -3 -B tools/mechanics_audit.py --engine $beta --cases bank_rate_legacy ai_quotes --contracts-ref $review
py -3 -B tools/mechanics_audit.py --engine $beta --group all --contracts-ref $review
```

The selected cases and the full audit are alternative scopes. The full run takes several hours. Use `--group immediate` for one-event cases, `extra` for immediate cases outside the quick batch, `calendar` for dated timelines or `reload` for the four two-process save tests. The reload cases verify that the second game read the exact checkpoint from the first. The repeated campaign must reach all scheduled observations.

The audit writes an incremental index under `runs/audit_*/index.json`. Every row names a raw report, its digest, assertion counts, dates and a separate cumulative error-log result. An interrupted index with `finished: false` is incomplete. Check failures even when every assertion passed. The two manual war cases and five optional compatibility cases in [calendar.json](tests/mechanics/calendar.json) have separate requirements and are outside the standalone count.

For a full candidate, use the exact index and one-game report printed by the preceding commands. Run the verifier in the same checkout before removing raw evidence.

```powershell
py -3 -B tools/verify_audit.py --engine $beta --contracts-ref $review --index runs/AUDIT_DIRECTORY/index.json --quick runs/QUICK_DIRECTORY/report.json --out runs/verified.json
```

It recreates the disposable test scripts, compares the loaded game files, re-reads every raw report, assertion log, error log and date, and checks the saved-game hashes. A partial selection cannot produce a full verification record. The one-game batch repeats some isolated checks, so keep its count separate.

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

## Live and release evidence

- Record the game version, package version, archive hash, tested commit, reports, assertion results and blocking errors. Distinguish nonblocking engine warnings from an empty log. Keep failed runs and retries.
- Verify visible text, disabled and selected states, affordable actions and resulting values in the running game. After navigation changes use both journal and goods-panel shortcuts and confirm their selected tabs. Check native and CMF panel transitions where applicable.
- Rebuild [CMF compatibility](compatibility/cmf/README.md) after either parent's GUI changes. Record the parent versions and any changed patch bytes.
- Keep separate evidence for real peace or capitulation actions. Headless fixtures cannot establish live UI or war outcomes.
- Keep disposable copies, saves, logs and fixtures outside the package. Run `py -3 -B tools/stage_workshop.py beta PATH_TO_ZIP --check` for a temporary preview of the channel, manifest, content and thumbnail. This leaves the registered staging area untouched. Only a successful Workshop upload and verification establish publication.
