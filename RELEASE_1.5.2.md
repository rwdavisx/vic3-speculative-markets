# 1.5.2 release state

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
