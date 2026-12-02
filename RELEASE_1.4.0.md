# 1.4.0 release state

Published 2026-11-28 18:44 UTC, public, straight to stable at the user's request ("push everything"); not on Beta first.
Every upload verified by Steam query (`update_verified` receipts in `workshop/upload_receipts/`). CMF patch unchanged
(rebuild byte-identical to 1.0.4), not uploaded. Beta (3839275304) stays on 1.3.1-beta.4.

| Item | Version | Archive SHA256 | Receipt |
|---|---|---|---|
| Stable 3831434383 | 1.4.0 | 5470026c330e379f3ced14adbebe0d0573f8dcda0713ff3cb4c607d7bd472a00 | `20261128T184420.174028Z_stable_update_verified_67bb3134` |
| Morgenroete 3839705018 | 1.4.0 | 0257e64d4ce962121c27a90d43ed147f2dc3359ffcb6dffca99992d08b92e2f1 | `20261128T184425.312672Z_morgenroete_update_verified_0517117e` |
| TechRes 3841713072 | 1.3.0 | e1db2b7f23beb1ba32d46b94cbb55349b4cbbd36042f5c8ba815120f65ac17f5 | `20261128T184430.462656Z_techres_update_verified_b386e954` |
| BPM 3844392018 | 1.2.0 | d283de826900ae52dca046a55a528650fd7de31fe1be247f41a5f38724b40b02 | `20261128T184435.323965Z_bpm_update_verified_ce7a92f8` |

Archives in `releases/`; patches built against `mod/` 1.4.0 into `runs/patches140/<patch>`. Changelogs:
`workshop/changelog_1.4.0.bbcode`, `compatibility/morgenroete/changelog_1.4.0.bbcode`,
`compatibility/techres/changelog_1.3.0.bbcode`, `compatibility/bpm/changelog_1.2.0.bbcode`. Workshop description updated
(trimmed to fit 8000 bytes). The 1.3.1 changelog's Lending Limit error is corrected in the 1.4.0 changelog.
The interactive page (https://claude.ai/artifact/RK4Lrf6U1rU7HC8Vx5pDvy) republished with the 1.4.0 rules
(`workshop/how_it_works_140.html`).

Gallery cards `workshop/gallery/v14_credit_network.jpg`, `v14_temperament.jpg`, `v14_performance.jpg` added to the stable
gallery 18:56 UTC with `steam_upload.py update stable --gallery ...` (new option; content untouched), gallery now 14 images,
receipt `20261128T185645.669887Z_stable_update_verified_bc7bf055`. Internal only: `workshop/gallery/internal/v14_targets.jpg`.

## Contents since 1.3.1
- Credit Network (replaces Sound Credit and the leverage throughput reward), Debt Service with a market- and trust-driven
  Price of Credit, Normal credit lends 71% of the Lending Limit, Bad Debts from 2 months of leverage, panic cut by leverage.
- Market mood retuned against logged games after the simulator was fitted to them (build_scratch/conf_gap), euphoria
  above 77 and a slump below 40, staged retune with tidy values (build_scratch/progress stage_1..6.json).
- Financial temperaments: rulers, heirs and interest group leaders (condition trait, MAX_TRAITS_CONDITION 3), the AI
  follows its ruler's.
- Banking tab: Credit Network hero section, rewritten tooltips (no colons, mod-wide sweep), Debt Service concept,
  construction calculator on the Speculation tab, Provincial list fixed in observer mode.
- Performance: PROVINCIAL_LIGHT (Provincial AI markets run light with a donor stand-in) and QUIET_FAST (exact short
  path for quiet goods). Headless 1836-37, three rounds: unmodded 5.22 s/month, 1.4.0 without them 6.56, with them 5.52.
- TRY_INJECT for building tweaks; number-format guard in check.py (6+ decimals, 5+ in comparisons).

## Checks run
- `tools/check.py` OK on `mod/`; `mod/` equals the tested `build_scratch/release140/mod` apart from thumbnail and
  `built_against.txt`.
- Engine self-check: 186 tunable constants match. Unit tests: 15 failures + 13 errors, the known 28.
- Targets, 1000 worlds, seeds 31/77: 56 and 57 of 66; AI 8/8 (before the temperament limit to three roles).
- Parity gates (two logged 30-year games of the retuned build before the speed cuts): 11 of 13.
- Headless patch tests (build_scratch/patchtest, Jan-Jul 1836): SM alone, CMF, Morgenroete, Tech & Res, BPM orders, all
  with 0 script errors in our files and the usual 153 load lint lines; a 1.3.1 save loaded into 1.4.0 ran clean after the
  donor-copy fix (light markets read a donor's month figures only once it has them).
- In game (windowed, debug): Banking tab, Credit Network tooltip and the temperament trait checked as Austria, 1856 save.
- Not run: the simulator does not yet model temperaments following rulers (rule documented in credit_ai.py); no
  30-year game of the final build with the speed cuts and the temperament limit.
