# 1.3.1 release state

Published 2026-11-26 16:15 to 16:16 UTC, public, every upload verified by Steam query (`update_verified` receipts in
`workshop/upload_receipts/`). Went straight to stable at the user's request; the AI-rule and speed changes were not on Beta first.
Beta (3839275304) stays on 1.3.1-beta.4. CMF rebuilt against 1.3.1 is byte-identical to 1.0.4, so it was not uploaded.

| Item | Version | Archive SHA256 | Receipt |
|---|---|---|---|
| Stable 3831434383 | 1.3.1 | 0430b073641c8dfacf7cb80df59a4eeab106ca0b56f6dba65c190dd9af3d0fbf | `20261126T161548.035186Z_stable_update_verified_e7c2a033` |
| Morgenroete 3839705018 | 1.3.1 | d316d412e455b5a8221eb2654b9cf6550d8e8b2e3b6249878d7066965fdc55ac | `20261126T161553.298677Z_morgenroete_update_verified_94ad3a39` |
| TechRes 3841713072 | 1.2.1 | 672d59284c235397795b0adb6d730a9b23616a64dd12f9b37dcf9ca55c8d6f8a | `20261126T161558.741615Z_techres_update_verified_8e4bf8d4` |
| BPM 3844392018 | 1.1.1 | 23f46cfbb5a38dd8b4e727fedfdb0ada30aa222d4679e56c533c74d492b7b874 | `20261126T161603.688333Z_bpm_update_verified_0a9e1ade` |

Archives are in `releases/`; patches were built against `mod/` 1.3.1 into `runs/patches131/<patch>`. Changelogs:
`workshop/changelog_1.3.1.bbcode`, `compatibility/{morgenroete,techres,bpm}/changelog_*.bbcode`.

## Known error in the published changelog (found 2026-11-26, after upload)
The 1.3.1 changelog (from the beta.4 notes) says Central Banking raises the Lending Limit to 10 and Investment Banks and
International Exchange Standards add 1 each. The shipped build has 3 / 6 / 9 / 12 (`tools/tuning.json` LEV_LADDER;
1.3.0 had 3 / 8 / 10 / 12), so Central Banking actually lowered the limit from 8 to 6. The user chose to leave it and
correct the wording in the next (tuning) release's changelog. 3 / 6 / 9 / 12 is the intended design (each finance
technology adds 3 months) and stays; tuning works around it.

## Contents since 1.3.0
- The 1.3.1-beta.1 to beta.4 balance (`tools/tuning.json`).
- AI under the player's rules: rescues and bailouts paid by borrowing, rescue chance by economic system, suspension
  conditions, pledge and relief waits, temperament redrawn on ruler or economic-system change, Encourage only where it fits,
  no charter move while locked.
- Speed: Finance tab arranged only where seen (`spec_tab_shown`), Exchange reach by candidates, rival AI candidate lists,
  risk cache, lever modifier change-gating, monthly-pulse trims, lending pull cached once per month (exposure.py), company
  blueprint once per month (`spec_bp_clean`, companies.py/levers.py), per-good market value and price cached in locals
  (generate.py, investor_sentiment.py).

## Checks run
- `tools/check.py` OK on `mod/`; `mod/` equals the timed build `build_scratch/final2/mod` apart from thumbnail and `built_against.txt`.
- Static unit tests: 28 failures, the same 28 as the 2026-11-25 source snapshot (`build_scratch/inv_snap`).
- Engine batch, default 24 cases (`runs/quick_20261126_160755_352098`): 295/313. 1.3.0 on the same cases: the 9 known
  failures. The 9 new: 5 `ai_policy` and `banking__loose_credit_within_limits` encode pre-beta.2/beta.4 values; 3
  `bank_display` copy the bank-chart block, now inside `spec_tab_shown`, for a non-player country. No production-file script
  errors; the 13 blocking errors are all in the `zz_fast_player_feedback` fixture.
- Timing, windowed, 1836: vanilla 6.4 s/month, 1.3.0 8.4, 1.3.1 7.4–7.9 (the last three caching fixes gave no measurable gain).
- After upload (`build_scratch/patchtest/run.py`, headless, Jan–Jul 1836, listing load orders): SM alone, CMF+SM+CMF patch,
  CMF+Morgenroete+SM+patch+CMF patch, CMF+T&R+SM+patch+CMF patch, BPM+SM+patch. All reached their date with 0 script errors
  in Speculative Markets or patch files; the usual 147 load warnings. BPM logs ~5,400 script errors from its own files, ~5,600
  with BPM alone. A 1.3.0 save (Mar 1837) loaded into 1.3.1 and ran 6 months with 0 script errors in our files.
- Not run: the patches in a played (windowed) game.

## Tooling changes made for this release
- `workshop/upload_receipts/{beta,cmf,morgenroete,techres,bpm}.binding.json` restored from the IDs in `RELEASE_1.3.0.md`
  (the originals are on the G: drive); each patch ID was checked with `steam_upload.py query` before upload.
- `compatibility/cmf/build.py` reads the game path from `tools/game_path.py` instead of G:.
- `tools/mechanics_testbed.py`: helper end marker searched after the start; optional `prefix` of production lines.
  Five helper files updated for the steel block. Nine optional-case helpers still point at old text.
