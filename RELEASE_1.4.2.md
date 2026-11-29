# 1.4.2 release state

UPLOADED 2026-11-29 20:36 UTC (public, each verified by a post-upload query; receipts in `workshop/upload_receipts/`).

| Item | Version | Archive SHA256 |
|---|---|---|
| Stable 3831434383 | 1.4.2 | 4b2eacccc15a7a93ff57572faf52088f18144f4acab822f9f20e712fc708d398 |
| Beta 3839275304 | 1.4.2-beta.1 | b7f1d551e68db69091848d9421238d82bf28c702faf285a9d8b01d374e9c51bd |
| Morgenroete 3839705018 | 1.4.2 | 1da7972a07f8995f79fffb0561d025471264e9e343ff9e2ae4eb6d39c158b464 |
| TechRes 3841713072 | 1.3.2 | 21338e491c3dd1526a64d1d69374bcfc6a4d1eca39b4341c8d3f6b2beec2c9ec |
| BPM 3844392018 | 1.2.2 | c81c2e59d7c18eb71e7f9267cc18d66b1130ce3900b73c06c6d600abd9ca76dc |

CMF patch rebuilt against 1.4.2 (`runs/release142/cmf`): every file byte-identical to 1.0.4, not uploaded.
Patches built with `--parent mod` into `runs/release142/` against the installed Workshop copies of Morgenroete,
Tech & Res and BPM 2.5. Beta built with `beta/build.py --out beta/release_142 --revision 1` (gameplay bytes match `mod/`).
Changelogs: `workshop/changelog_1.4.2.bbcode` (also the Beta's), `compatibility/morgenroete/changelog_1.4.2.bbcode`,
`compatibility/techres/changelog_1.3.2.bbcode`, `compatibility/bpm/changelog_1.2.2.bbcode`.

## Contents since 1.4.1
- spec_every_tied: one every_country pass over countries with spec_conf (was two passes over all countries); market and
  trade scans also limited to spec_conf. Results unchanged; the stutter gain is not measured.
- Credit Network bar: fixed scale to the shown ceiling, rungs every 10, white target line, red Panic line and pulsing
  loss zone with tooltip; texts rewritten plainly.
- Effects row for booming-only construction, Bad Debts worst case moved into tooltips, Lending Standards number only,
  Market Confidence card nags only past DANGER (8), Leverage bar tint removed, bar slide 6 s -> 0.5 s.
- No balance changes.

## Checks run
- `tools/i18n.py check`: all ten languages 0 missing, 0 broken (251 new strings each, `tools/i18n/<lang>/v142.json`).
- `tools/check.py` on `mod/`: OK. Morgenroete and Tech & Res baseline/extended checks: OK. BPM built without errors.
- UI changes seen by the user in the dev live build. The final 1.4.2 build and the translations were not launched.

## Known translation issues (not blocking)
- French, Chinese and Turkish use "Label : value" lines to match their existing files.
- SPEC_FIN_WORD_2 (Steady) is a noun in French, Spanish and Russian and does not fit its sentence (older string).
- German, Korean, Polish and Turkish coined Credit Network, Debt Service, Carrying Cost and Price of Credit.
- Polish: undeclined inserts read stiffly, for example "przez {4} lat" for 2 to 4 years.
