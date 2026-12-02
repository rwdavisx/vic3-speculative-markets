# 1.4.3 release state

UPLOADED 2026-12-01 03:00 UTC as a stable hotfix (user's choice), with the matching Beta. Public, each verified by a
post-upload query; receipts in `workshop/upload_receipts/`.

| Item | Version | Archive SHA256 |
|---|---|---|
| Stable 3831434383 | 1.4.3 | 1df7d37de3b38fccb9d140c8c0f9329e25590a37832b3931f3a200371e82bea6 |
| Morgenroete 3839705018 | 1.4.3 | 0f0c82c219841095f675a475bf3ba08b8598f6468e7b8d93712051ea6d698052 |
| TechRes 3841713072 | 1.3.3 | b536da1f382bed5643ef518742beb06e68c862fda1f5141392ba1843f24afa71 |
| BPM 3844392018 | 1.2.3 | f352562fb72f460941e4de211601e21b54e3579595aff29781a65e632da9e0b6 |
| Beta 3839275304 | 1.4.3-beta.1 | see `beta/release_143/releases/` manifest |

CMF patch rebuilt against 1.4.3 and CMF 1.68.1: byte-identical to 1.0.4, not uploaded.

## Contents since 1.4.2
Regenerated against Victoria 3 1.15.3 (was 1.15.2). No script or balance change of our own.
- `zzz_spec_interest_tiers.txt` (rivals.py interest_tier, REPLACE copies of vanilla's Engaged to Hegemonic tiers) now
  carries 1.15.3's `neighbor_involvement` (300 / 600 / 1200). The 1.15.2 copies left it at its default 0.
- Other vanilla-derived files follow 1.15.3: Krupp in the arms company list (spec_on_actions), the electricity
  placement weight in `00_spec_pmr_fallback.txt`, `outliner_pinnable_types.gui`.
- Neither Morgenroete, Tech & Res nor BPM touches interest tiers.

## Checks run
- `tools/check.py` on `mod/`: OK, game 1.15.3, built against 1.15.3.
- Morgenroete and Tech & Res baseline/extended checks: OK. BPM built without errors.
- Not launched in a game. Not verified in play that neighbor involvement now applies.

## Note
Every vanilla game update needs a regenerate: REPLACE copies of vanilla blocks (interest tiers and the other
vanilla-derived files) freeze the game version they were built against.
