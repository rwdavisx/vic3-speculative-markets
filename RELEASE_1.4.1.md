# 1.4.1 release state

NOT UPLOADED YET (2026-11-29 03:28 UTC). The user approved the upload ("Upload"); all four `update --execute --public`
calls stopped before any change with "Wrong AppID or unauthenticated Steam session": the Steam client is running but not
signed in (SteamAPI init true, app 529340, BLoggedOn false). Nothing on the Workshop changed. Once Steam is online:
`py -3 -B tools/steam_upload.py update <stable|morgenroete|techres|bpm> --execute --public`, the mod first.

Ready: `mod/` is 1.4.1 (equal to the tested candidate; 1.4.0 kept in `build_scratch/mod_140_backup`). Patches rebuilt
against `mod/` into `runs/release141/` (identical to the tested `runs/patches141`). Archives in `releases/`, staged in
`workshop/upload_staging/`, dry runs OK:

| Item | Version | Archive SHA256 |
|---|---|---|
| Stable 3831434383 | 1.4.1 | 0e29b65f76155c4ebff26a8694212a27f77b7eb4cab3854874d1c1e632a02434 |
| Morgenroete 3839705018 | 1.4.1 | 4635fde63740c2c5118ffc34b237b7a17e2e4864ea7aee4abf7aa8ca677092d5 |
| TechRes 3841713072 | 1.3.1 | f963e94951c87ddaaf640debea335b370ceac64e1b75f136ce109fae95e67c9f |
| BPM 3844392018 | 1.2.1 | 70cebe7732e4b962ce80bb793718cc82ed6b3983aff25b54f7527930433733ef |

Candidate: `build_scratch/fix141d/mod` (generate.py VERSION 1.4.1, `tools/check.py` OK). Patches rebuilt against it into
`runs/patches141/`: `morgenroete/mod` 1.4.1, `techres/mod` 1.3.1, `bpm_c/mod` 1.2.1 (the BPM builder's default BPM path is
an old drive: pass `--bpm "C:/Program Files (x86)/Steam/steamapps/workshop/content/529340/2932134122"`). The three
patches override files this version changes (spec_values, spec_effects, spec_on_actions, the BPM panel), so they must
ship with it. CMF patch unchanged (GUI only).

To release: generate into `mod/`, confirm it equals the candidate, rebuild the patches with `--parent mod` (or confirm
equal), package, stage and upload (ask first). Changelogs: `workshop/changelog_1.4.1.bbcode`,
`compatibility/morgenroete/changelog_1.4.1.bbcode`, `compatibility/techres/changelog_1.3.1.bbcode`,
`compatibility/bpm/changelog_1.2.1.bbcode`.

## Contents since 1.4.0
Player reports
- Panic and credit crunch throughput cuts no longer hit government buildings (an equal
  `building_group_bg_government_throughput_add` on spec_panic, spec_credit_crunch, spec_credit_crunch_v2).
- Exchange contests: the monthly relations loss is off (RIVALS_REL_DRIFT 0); the one-time -10 stays.

Loopholes (user approved 2026-11-28)
- Debt Service past Normal's ceiling is charged whatever the stance (leverage.CARRY_ANY, tuning CARRY_ANY_STANCE, default
  1; engine reads it). Was Loose only, so Loose then Normal carried the leverage free.
- The Pledge halves a panic's trust loss only when the pledged rescue can be paid (centres.PLEDGE_KEPT; engine uses
  pledge_kept).
- Press Campaign answers: the paid answer wins back the whole nominal hit (RIVALS_PRESS_COUNTER 1, was 0.6), Keep Calm
  0.3 x (1 + their Standing), was 1.2 x; asserted below the paid answer.

Fixes found in review
- Encourage lifts at Eager (word >= 5) as well as at sev >= 2 (engine too).
- A suspended Bank Act sets spec_suspended; the tab's halved-penalty texts read spec_eased_value.
- Leverage warning quotes the Credit Network's resting point, as the Banking tab.
- MAX_TRAITS_CONDITION define removed. 1.3.1 saves map spec_temper to a persona. Goods stances box hidden where none
  were rolled. AI pile-on cap tests `count >=`.
- Text: panic line top 54.4, network cut whole from 9.8 months and both shrink rates, bailout 19%, excess to Bad Debts
  1 per 7.5, Bad Debts stop line, trust rule, Futures Pit, capital flight in contests, Speculator trait.

## Checks run
- Engine self-check: 186 tunable constants match.
- Targets, 1000 worlds, seeds 31/77: 53 and 54 of 66 (1.4.0: 56 and 57). New narrow misses: loses_pct(run10-hold6) 48.6
  [50,65], growth_core(ai_bold-run10t) -0.11 [-0.1,0.05], growth_core(ai_speculator-run12t) -0.10/-0.11,
  panics_per_century(passive@hv/passive) 1.23 [1.25,1.6]. Lowering CARRY_HI to 4%, 3.5% or 3% did worse (51 to 53), so it
  stays 4.5%. Not retuned: left for the next tuned update.
- Headless, Jan-Jul 1836 (build_scratch/patchtest, *_141d): SM alone, CMF, Morgenroete, Tech & Res, and a 1.3.1 save,
  all 153 load lint lines, 0 script errors in our files. BPM order: 0 records naming our files across all six rotated
  logs (15,864 records against 15,390 for 1.4.0, the difference in BPM's own cabinet scripts).
- 15-year headless game (1836-1851) on the first fix build (government buildings only): 0 runtime errors in our files.

## Not done
- Not seen in a game window: the old-save temperament mapping, the hidden Goods box, the Bank Act display, the three
  loophole rules in play. No game reached a panic in the short tests.
- Translations: the changed strings are English or an older wording in the other ten languages (about 250 strings per
  language were already missing before this version).
- Deferred to a tuned update: late Restrain as a cheap rescue, "spread thin" counting incoming contests, the AI's
  Loose rule against the 6-month lock, the Credit Network shrinking faster in calm than with Bad Debts, the Lending
  Limit cliff at Lending Standards 0.6, a light market's donor outside its own market.
- Possible performance cost of the Long Depression (a player reports stutter in the 1870s-1890s): not measured.
