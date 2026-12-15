# 1.5.2 release state

## 1.5.2-beta.5

[Steam Workshop beta](https://steamcommunity.com/sharedfiles/filedetails/?id=3839275304) was updated publicly on December 15, 2026 at 19:43:12 UTC. Steam returned result 1 with no legal step required. A second query verified item `3839275304`, its public visibility, title and description SHA-256 `21c5a7fd5a78dcc6603b5b24c83bcd2db196e4ff737bebb79d53ac9eddc2013a`. Stable 1.5.1 retained its prior timestamp. No compatibility patch was uploaded.

This update adds earlier debt advice, fixes Bank Rate migration and protects the first loan offer after loading. It also fixes first-time quotations and supply previews, blue-chip expiry, confidence during journal gaps and repeated Long Depression entries. Exchange map tooltips now use the seat of the displayed Exchange. See the [player changelog](beta/changelog_1.5.2-beta.5.bbcode).

### Package

- The [manifest](beta/release_152b5/releases/Speculative_Markets_Beta_1.5.2-beta.5.manifest.json) covers 492 files in `Speculative_Markets_Beta_1.5.2-beta.5.zip` (56,773,170 bytes). SHA-256 `908bf3d549e24ea293e60ffce6cfbe296d50de154585cb45ebc5c8cf5dc9edd7`.
- Generated at `6b3becb` for Victoria 3 1.15.3. The release uses the public beta.2 [settings](beta/release_152b5/tuning.json) with SHA-256 `a07b27df1b23194a82be7c7e669e4375a4eab79a7ab869710e3aa31c50a26447`. Balance remains frozen.
- Beta.3 and beta.4 were private candidates. Their original archives and manifests remain intact. Only the version metadata and one line of `gui/map_markers.gui` differ between beta.4 and beta.5. The archived files match the tested beta directory. The credit and automated test fixtures were excluded from the archive.

### Checks on the packaged builds

The independent `regression_tests` session wrote the company deadline tests and map regressions. The implementation session changed the production generators and diagnostic classifier in separate commits. [Focused evidence](tests/mechanics/verification_152b5_focus.json) includes the test revisions, report digests, failed assertions, save hashes and diagnostic counts. Original reports and private saves stay under `runs/`.

| Check | Earlier observation | Result |
| --- | --- | --- |
| Company controls | The first fixture lost track of newly created companies on beta.2 and beta.3. Both passed 8/18. The author switched to two persistent British companies in `dbda03d`. Both then passed 16/19. | Ordinary companies lost status after three low months. Dated support still survived its deadline. |
| Propped Up and Fragile | Beta.2 passed 20/27 with `886e0fc`. Deadlines of today and yesterday still blocked the first low month. | `183416f` makes monthly checks, raid targeting and badges agree. Beta.4 passed 27/27, including unexpired and legacy markers. Beta.5 passed 27/27. |
| Paid support event | The original beta.2 event passed 4/5 with `af4f8b3`. The company remained protected after the country timer ended. | The same scenario passed 5/5 on beta.4. Protection held through day 359 and the first low month after the 360-day term counted. Beta.5 passed 5/5. |
| Exchange map | A beta.4 CMF session showed the right Speculation tab and warning but failed on hover. The old log checker missed 1,029 `SPEC_MAP_EXCH_TT` errors. The stricter checker detects them in the original log. | `b95ea93` reproduced the missing state for the two buttons and the label, plus misclassification of the uppercase key. City and unrelated controls passed. `3dffe06` fixed the context and diagnostic matching. The beta.5 live check produced zero repeats. |
| Save upgrades | The same stable 1.5.1 checkpoint had passed 6/9 on beta.2. | Beta.4 passed 9/9 after loading each of 1.5.1, beta.1 and beta.2. Beta.5 passed 9/9 on each identical checkpoint. |
| Further regressions | Beta.4 passed 17/17 raid, 5/5 company strength, 5/5 supply preview and 10/10 story risk assertions. | Beta.5 passed 10/10 story risk assertions. Raid, strength and supply counts are from beta.4. |

Beta.5 passed 179 Python and 11 CMF checks. All 53 packaged story checks passed, and the six deliberately broken variants were detected. The single-process engine run passed 454/454 assertions across 29 cases using the 203 inputs pinned to `b95ea93d3d43ba5be48c8a78acccc0c0aa6bc26b`. The 42 focused assertions and the three save replays passed separately. All these beta.5 runs had zero blocking errors. The logs still contain variable-load warnings and other engine diagnostics.

### Live checks and remaining scope

- In Britain on beta.3 without CMF, the journal opened Speculation. At five months of leverage, Very Low (2%) and Low (3%) warned about debt. The first step was free. Medium (4%) cleared the advice. The tooltip showed actual confidence of 67 and a government charge of 8, unchanged after retracing and repeating the rise that month. The smoothed headline still showed 75 while paused. Market replaced Finance. Grain showed Investor Interest and no direct shortcut, consistent with [1.0.5](HOTFIX_1.0.5.md). The Finance sidebar replaced Grain with Overview.
- The rebuilt patch for CMF 1.68.2 matches all six files of 1.1.1. With that patch and the credit and Organizations fixtures on beta.5, the journal opened Speculation and displayed the warning. London, Amsterdam and Vienna showed the expected seats. London and Paris opened their Exchange details. Finance and CMF Organizations replaced each other, then Market closed Finance. The live run exited normally with no blocking errors. Terrain appeared black after restoring the test window, including in the country selector. Resizing did not clear it. The cause is unresolved. A separate clean launch was stopped during initialization and does not count as a terrain check.
- These are focused beta checks. The full 102-suite audit, century run, separate live peace checks and optional goods and politics combinations remain open. The expiry checks measure game state. They do not capture a badge changing on screen. Stable promotion needs a separate decision.

## Earlier December 15 development checkpoint

At this checkpoint the public versions were stable 1.5.1 and 1.5.2-beta.2. The following notes describe the work before the beta.5 release. The stable output matches its December 8 manifest. The public beta preset in `beta/release_152b3/tuning.json` excludes two later tuning experiments.

### Evidence from this review

The rule author used a separate model from the implementer. The former supplied gameplay and simulator contracts, boundary cases and matched controls. The latter edited production generators, the simulator, release tooling and test infrastructure. Tests can now be pinned with `--contracts-ref`. See [release testing](RELEASE_TESTING.md) for reproduction commands.

| Check | Frozen public beta.2 | Local development or control |
| --- | --- | --- |
| A real 1.5.1 Bank Rate save | 6 of 9 after load | 9 of 9 on the same checkpoint. An independent beta.2 save also passed 9 of 9 after load. |
| Three-level policy before the first pulse | 1 of 7 | The corrected batch passed in both orders, with 454 checks in each. |
| AI quotations before the first rating | 3 of 7 and 6 blocking errors | The same two batch runs covered the corrected quotation path with zero blocking errors. |
| Previously unsurveyed supply | 5 of 5 with 3 blocking errors | Guarded the preview when the total is absent or zero. |
| Ownership effects | 70 of 70 with 84 errors in the groups case. 10 of 10 with 120 errors in the strata case. | Both need isolated confirmation on the eventual package. |
| Producer interventions | 14 of 14 after matching untreated buildings | 14 of 14, including the actual effects while active and zero net effect after cancellation. |
| Event odds, timing and effects | 53 checks and 6 deliberately broken examples detected | The same 53 checks passed and all 6 changes were detected in disposable copies. These are packaged-script checks. |
| Correction, bust and collapse | Prior setup could create three corrections | The new controlled test passed 12 of 12 across an actual save and reload. |
| One-year market census | Separate instrument check | Four dated quarters, 8 of 8 assertions, zero blocking errors. |

The earlier two-order batches used a development copy before the last journal change. A later private development build passed the journal-gap case with 4 of 4 and no blockers. The blue-chip world cleared the prior journal errors but passed only 8 of 9 company checks. The original test did not observe support or every monthly prosperity reading. Its revised control needs an engine run. The [story checks](tests/stories/README.md) cover option weights and scheduling. Native delivery remains separate.

Two public-beta test processes crashed. The original five-year world stopped after 20 of 21 observations. A fresh run of its unchanged scripts passed all 210 checks. A separate early crash also passed on retry. The cause remains unknown. Isolated vanilla experiments traced a recurring game-state assertion to the testing clock. The regression harness now logs the native game day. The clock change by itself does not establish a crash fix.

The optional builders were exercised against local development copies with CMF 1.68.2, Morgenroete 2.9.2d, Tech & Res 1.7' and BPM 2.5. All six CMF files matched 1.1.1. Extra goods and interest groups exposed nine untranslated tooltip variants. Their catalog entries now pass in all ten translated languages. Regenerate and retest matching patches before distribution.

### Local evidence

The development selection finished 9 of 10 suites, with 304 of 305 assertion observations passing and zero blocking errors across the cumulative logs. The five-year campaign reached April 30, 1841, with 210 of 210 observations. The single failed assertion was `monthly_update_applies_blue_chip_rules`.

The final local check at `ff80edd` passed 177 Python tests, the released stable content check and 11 CMF tests. The reviewed inputs at `5facf640bfde6a86273c2d685f23cdf0855580dd` contain 101 suite definitions with 1,341 assertions. Helper boundaries were checked against the private development beta. These counts describe the inventory. A complete engine audit of those revised inputs is still outstanding.

The raw records remain in `runs/`. The development audit used test revision `31e74a0` before the latest company and story fixtures. The second public-beta audit was stopped at the start of its last, redundant five-year world. Its first twelve results are preserved. The stopped run is incomplete.

| Scope | Record |
| --- | --- |
| Stable upgrade before and after | `upgrade_stable_20261215_154018_402827`, `upgrade_stable_20261215_154346_503356` |
| Beta.2 upgrade | `upgrade_beta_20261215_154435_243308` |
| Both immediate batches | `quick_20261215_145742_034096`, `quick_20261215_145900_883782` |
| Public beta calendar runs | `audit_20261215_162910_233516`, `audit_20261215_165654_531774` |
| Original campaign replay | `replay_campaign_20261215_165029` |
| Development calendar checks | `audit_20261215_165349_631991` |
| One-year census | `health_20261215_165149_056941` |

### Audit plan at that checkpoint

Run the revised company and story scenarios on the frozen beta and candidate, including the independent odds and negative controls. Review the retired rivalry override separately. Finish the full isolated audit, the century run, all three upgrade paths, the live Finance and peace checks and the optional compatibility worlds. Keep the original failed reports. The [audit](MECHANICS_AUDIT.md) and [draft changelog](beta/changelog_1.5.2-beta.3.bbcode) separate development work from the published history below.

## 1.5.2-beta.2

Beta UPLOADED 2026-12-10 04:32 UTC on the user's instruction ("push to beta"), public. Steam result 1 (OK); the
post-upload query shows update time 04:32:50 UTC and the staged description hash 820dfa92. Receipts
`workshop/upload_receipts/20261210T0432*_beta_update_*` (intent 4f211ff5, result 9ed9c12e, verified 2122f654).
Stable and the patches are unchanged.

| Item | Version | Archive SHA256 |
|---|---|---|
| Beta 3839275304 | 1.5.2-beta.2 | 448d3d21fd1ca53a5a53fb5d0c25a611dacf26c9dcb6ff20aca1dac26fab0299 |

Source: `build_scratch/beta_152b2c`, generated from d8e6e02 with `tools/generate.py` (VERSION 1.5.2). Package:
`beta/release_152b2c/releases/Speculative_Markets_Beta_1.5.2-beta.2.zip` (492 files, 54 MB, gameplay bytes match the
source). Changelog: `beta/changelog_1.5.2-beta.2.bbcode`. `beta/release_152b2/` holds an earlier build of the same
version with uncompressed paintings (228 MB); it was never staged or uploaded and can be deleted.

Contents since beta.1: the events revamp (37 paintings, 12 new stories, 6 follow-ups, gambles), the confidence band
fix, the Mania fix and the growth fix (balance numbers in the changelog and the commits).

CMF patch: the 14 GUI files are byte-identical to beta.1, so 1.1.1 stays.

### Checks run
- `tools/check.py` on the source: OK (versions 1.5.2). Beta builder checks: OK.
- `tools/i18n.py check` on the source: 0 missing, 0 broken in all ten languages.
- Tuner, 1000 games: 72 of 73 targets met.
- Not run: `quick_test.py` (it failed on its own outdated checks for beta.1), any in-game check of the package, save
  compatibility with a beta.1 campaign.

## 1.5.2-beta.1

Beta UPLOADED 2026-12-09 13:38-13:39 UTC on the user's instruction, public. Steam result 1 (OK); the post-upload query
shows the new update time and the staged description hash. Receipts `workshop/upload_receipts/20261209T1338*_beta_update_*`
(intent 2d5fdc9a, result b59f183f, verified 93ebc7b9). Stable and the patches are unchanged; stable follows at the
weekly promotion.

| Item | Version | Archive SHA256 |
|---|---|---|
| Beta 3839275304 | 1.5.2-beta.1 | 22a9dd41218e1573ee8030e107a9cac03fe322a71bce044acbaf736ad39e6a50 |

Source: `build_scratch/beta_152`, generated from this branch with `tools/generate.py` (VERSION 1.5.2). Package:
`beta/release_152/releases/Speculative_Markets_Beta_1.5.2-beta.1.zip` (454 files, gameplay bytes match the source).
Changelog: `beta/changelog_1.5.2-beta.1.bbcode`. The launcher description now says "you set the Bank Rate"
(`mod/.metadata/metadata.json` is the template; stable `mod/` is otherwise still 1.5.0).

CMF patch: rebuilt against the beta and CMF 1.68.2. Every GUI file matches the published 1.1.1, so 1.1.1 stays.
Morgenroete, TechRes and BPM: rebuild against stable `mod/` at the promotion, not for the beta.

## Checks run
- `tools/check.py` on the source: OK (versions 1.5.2). Beta builder checks: OK.
- `tools/i18n.py check` with SPEC_MOD_OUT on the source: 0 missing, 0 broken in all ten languages.
- `tools/quick_test.py --engine beta/release_152/mod`: FAILED before any game check. The failures are in the
  checks themselves: 28 unit tests use tuner and UI names from before the Bank Rate, the CMF test predates the 1.5.1
  sidebar button, and the version check reads stable `mod/` (1.5.0). The engine batch, run directly, stops building
  its fixtures (`spec_mechanics_lend` no longer matches a production block). No mechanic was tested in the engine.
- Not run: any in-game check of the beta package, save compatibility with a 1.5.1 campaign.
