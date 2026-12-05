# 1.5 polish pass (2026-12-05)

Six reviewers read the 1.5 diff (since 113b0f8), one skeptic checked each finding, one fixer per file applied the
confirmed ones. Then: every touched module's self-check passes, the dev build passes check.py, the shown English
text has no colon, semicolon or dash, the dev game's error log has no new lines and the Overview renders.
Not checked in game: the individual fixes below. Translations of new and changed keys wait for the release pass.

## exchanges.py

- 1+11 (applied once, fix 1's multi-line form): month() now has an if block after the house chain that removes spec_exch_style when it is 1 and the house has no landmark (NOT = { HAS_LAND })
- 2: month() trims surplus quotes before the spec_quoted rebuild, inside the QUOTE_ON conditional. It runs while var:spec_quote_n > var:hall.SLOTS, starting from the end of GOODS with instrument goods last, and keeps any good that has spec_issue_<g>
- 3: AI_W removed. Line 25 comment and line 28 now read QUOTE_W = round(QUOTE_SHARE / _FULL, 3). ai_quote's `one` takes a test argument. Instrument goods keep spec_weight_<g> >= QUOTE_W. Each AI sets local spec_ai_quote_min = spec_mv_total * AI_QUOTE_W (0.08) and tests spec_mv_<g> >= local_var:spec_ai_quote_min
- 4+14 (applied once, fix 14's form): added QUOTE_W_FP = round(QUOTE_W * FREEPORT_SHARE, 3). TRADED uses it, and its output is unchanged. In spec_quote_free the single traded tooltip is now trigger_if (charter 5, spec_quote_traded_fp_tt, >= 0.167) / trigger_else (spec_quote_traded_tt, >= 0.333). New loc key spec_quote_traded_fp_tt renders 'It makes up at least #v 0.5%#! of our market's trade'
- 5+13 (applied once): SPEC_H_BOARD_TT now says 'counts #v {times}#!', so a Merchants' Bourse shows x2
- 6+10 (applied once): the building arrows' no-house wrap sets value = {first}. Generated output checked: Next past 12 goes to 1, Prev past 1 goes to 12
- 7+18 (applied once, merged): SPEC_BOARD_NONE = '#weak Our Board quotes its first good once our [concept_spec_exchange] reaches #v National#! Standing.#!'. This takes 'Board' from fix 7 and the concept link from fix 18
- 8: the ai_quote guard comment now reads '# no trade measured yet (no spec_mv_total): every spec_weight_<g> is 0, so skip the Exchange outright'. The limit is unchanged
- 9: custom_loc.one takes fallback= (a single untriggered entry), and lore passes 'SPEC_HOUSE_LORE_G'. Checked: 37 house entries plus 1 fallback, no spec_xs_reg
- 12: SPEC_DESIGN_CHARTER_TT now says '... on the $SPEC_FIN_TAB_OVERVIEW$ tab.' (that key exists, "Overview")
- 15: the left name arrow in _name_row's move lambda now uses SPEC_DESIGN_NAME_PREV_TT, and the field button still uses SPEC_DESIGN_NAME_TT. Added loc SPEC_DESIGN_NAME_PREV_TT: 'Click for the name before this one. Before the first it returns to its own.'
- 16: SPEC_DESIGN_OPEN_TT now reads 'name, emblem, building and seat.' and SPEC_DESIGN_TAB_ID_TT reads 'The name, emblem and building of our {E_}'
- 17: SPEC_DESIGN_BUILDING_TT now reads 'The building painted on our Exchange's banner', SPEC_HALL_NONE reads 'Counting House' (not one of the hall.NAMES), and SPEC_DESIGN_BUILDING_ALL_TT reads 'Show every building we could paint on our banner'
- 19: docstrings only, for conf_chart, hero, _grid, _option, _options, popup_type and overview, worded as specified
- 20: overview() now uses `elif exch.EARN:` with the comment, in place of `if exch.EARN and not hall.ON:`. I loaded the HEAD version of the module beside the edited one: with the default switches overview(900) gives identical output

Left for later:
- Regenerating output and checking error.log (fixes 1, 3, 6, 9, 10, 12, 16, 17, 20): The task forbids running generate.py, check.py, builds or the game. I checked the generator output in Python instead, without writing to the mod folders. Still needed: regenerate, then check error.log for Div/0 and unknown-trigger errors in the AI yearly block (spec_mv_<g> >= local_var:spec_ai_quote_min). Nothing is verified in game.
- Translations for new and changed keys (spec_quote_traded_fp_tt, SPEC_DESIGN_NAME_PREV_TT, SPEC_BOARD_NONE, SPEC_DESIGN_* and SPEC_HALL_NONE text): tools/i18n is off limits. These wait for the release translation pass.
- Fix 3 changes AI behaviour (balance note, no number changed): Fixing AI_QUOTE_W makes the AI threshold its intended 8% of trade, where it was effectively 3% before. AIs will now quote fewer goods. If the owner wants the old reach, this is a balance change: EXCH_AI_QUOTE_W 0.08 -> 0.03 in tuning.json, plus the docstrings. Not done.

## centres.py

- 1 boom_end: built the gate once (OR spec_weight >= share / has spec_quote_<g> when QUOTE_ON) and used it in both limits; the issue-cleanup if is unchanged
- 2 _seat_mod_off: removes spec_exch_here from the state the seat leaves, inside the var:spec_exch_seat_mod block. The generated effects show this in spec_exch_clear, _seat, _seat_mc and the reseat paths
- 3 _exch_clear: clear_variable_list = spec_quoted when exchanges.QUOTE_ON
- 4 self-check: SPEC_MAP_STAGE_ picks excluded (journal.py); centres.py self-check now passes
- 5 _seat_mc: has_variable = spec_exch_chosen added to the charge limit, plus the docstring tweak
- 6 spec_can_exch_move: trigger_if on OWN_MC with spec_exch_move_war_tt (is_at_war = no) and spec_exch_move_play_tt (is_diplomatic_play_committed_participant = no). seat_loc: why = valid.replace('IsValid','BuildTooltip'); SPEC_SEAT_WAIT now shows the scripted GUI's own tooltip; the two new loc keys added
- 7 names_ring.head(1): small('SPEC_SLOT_HEAD_1', tt='SPEC_SLOT_HEAD_TT_1')
- 8 SPEC_CHARTER_CHANGE_n: added the {drops} AddLocalizationIf on spec_plv_k > 2.5 for specialities the charter neither signs nor bars; SPEC_CHARTER_DROPS_<k> defined when LEVELS_ON
- 9 concept_spec_trust_desc and concept_spec_exchange_desc: text about the resting point when REST_ON
- 10 SPEC_EXCH_G_TRUST_TT: names the cost of moving our Exchange (MOVE_TRUST) when MOVE_ON; rest_why names a grander [concept_spec_hall] when hall.rest_part()
- 11 SPEC_CHARTER_TRUST_CHANGE: '#N 25%#! of our Trust', with figures out of 100 (|0) to match SPEC_EXCH_TRUST
- 12 _exch_clear keep list: plv added (removes spec_plv_<key> for all 10 paths)
- 13 deleted seat_block(); removed SPEC_H_SEAT, SPEC_H_SEAT_TT, SPEC_H_SEAT_RIGHT, SPEC_SEAT_NOW, SPEC_SEAT_NOW_MC, SPEC_SEAT_NOW_TT and SPEC_SEAT_CHANGE; return now opens on SPEC_SEAT_ALSO_MC; seat comment (1.5, popup's Seat tab) and _seat_cands docstring updated; self-check gui no longer calls seat_block
- 14 deleted names_block, score_segs, SCORE_V, trust_levels and standing_block; removed SPEC_CHARTER_PICK, SPEC_PURSUE_STOP, SPEC_SLOT_NUM_1..4, SPEC_SLOT_PICK(_CANCEL)(_TT), SPEC_H_CHARTER; _exch_loc: removed is_stand/pct/credit/moved/links/nxt/earn, links_loc reduced to spec_exch_industry(_desc), removed SPEC_RING_SCORE, SPEC_EXCH_TRUST_LV_DIM_*, SPEC_TRUST_REVIEW_DELTA, SPEC_EXCH_NEXT_*, SPEC_H_EXCH(_TT), SPEC_EFFECT_EXCH*, SPEC_EXCH_PLACE, SPEC_EXCH_FX_*; dropped the unused score/rank params (def and call); self-check gui = section + pledge_row + known_block + charter_card + names_ring + charter_popup_type + contest_block + rival_block, and the asserts edited as specified
- 15 removed the stale FX_COLUMN comment, FX_COLUMN, _fx_words, has/stat locals and the SPEC_NAME_FX/FXDIM/STATUS keys and their two comments; FX_SHORT comment reworded; self-check assert at the old 4880 reduced to spec_sgui_pursue_<k>
- 16 _pursue_triggers: the dead charter custom_tooltip branch dropped (trigger output byte-identical), loop unpacks k, *_; _eligible docstring; row(k) without open_/bright charter wrap; SPEC_NAME_NEED_n/NEEDS_n, the SPEC_NAME_NEEDS AddLocalizationIf and spec_pursue_charter_tt_1..3 removed; comment at the old 2398 trimmed; loop unpacks k, title, _
- 17 module docstring tail rewritten (resting point, five charters); comment at the old 622-623; _charter_effects docstring; the old 4859 comment; panic model comment and the dead KNOWN_LOSS == 0.75 branch removed (KNOWN_LOSS constant kept)
- 18 _exch_clear: removes spec_renown and spec_renown_ring (renown.ON) and spec_hall, spec_hall_build and spec_board_slots (hall.ON); spec_hall_seen is not removed
- Checked with a script: HEAD and edited centres.py give the same values(), sguis(), events(), MODIFIER and ON_ACTIONS. effects() differs only by the spec_exch_here removals, the spec_plv/renown/hall removals, clear_variable_list = spec_quoted and has_variable = spec_exch_chosen. triggers() differs only by the war/play trigger_if. Loc lost 85 dead keys and gained SPEC_CHARTER_DROPS_<k> x10 and spec_exch_move_war_tt/play_tt. Changed loc values are SPEC_CHARTER_CHANGE_1..5, SPEC_CHARTER_TRUST_CHANGE, SPEC_EXCH_G_TRUST_TT, SPEC_SEAT_WAIT, concept_spec_trust_desc and concept_spec_exchange_desc. No removed key is referenced by any other generator in tools/ (only tools/i18n holds old translations). CRLF line endings kept

Left for later:
- 2 exchanges.py lines 278-279 comment update: This edit is in tools/exchanges.py, which this task does not own
- 13.6 delete exchanges.OPEN_SEAT (exchanges.py:1434): This edit is in tools/exchanges.py. OPEN_SEAT has no users now that seat_block is gone, and the exchanges self-check still passes
- 18 optional SPEC_CLOSE_BTN_TT wording (founding.py:327): This edit is in tools/founding.py, which this task does not own
- 1 follow-up: player's boom-end toast still gated on TOAST_SHARE (generate.py:1264): The fix itself marks this as a follow-up outside it, and it is in generate.py
- 7 related gap: head tooltip for slots 2 to 4 (SPEC_SLOT_LOCK_TT_{i-1}): The fix did not apply it: the 'Locked Speciality' header would be wrong on an open slot, so the owner needs to decide
- 16.5 rewrite of the 'effects always show' comment: Fix 15.7 deletes the same two comment lines along with the SPEC_NAME_FX/STATUS lines they described. Applied once as the deletion, since the code they annotated is gone
- 17.4 '1.4.3' -> '1.5' seat comment: Duplicate of 13.4. Applied once with 13.4's fuller wording (the popup's Seat tab, exchanges.popup_type)
- Regenerate / quick_test.py / translations of new and changed keys: The task says not to run generate.py, builds or the game. The new keys (SPEC_CHARTER_DROPS_*, spec_exch_move_war_tt, spec_exch_move_play_tt) and the changed texts (SPEC_SEAT_WAIT, SPEC_CHARTER_TRUST_CHANGE, concept descs, SPEC_EXCH_G_TRUST_TT) need the release translation pass. tools/i18n is off limits and still holds translations of the removed keys
- Stale mention of names_block in names_ring's docstring (centres.py:1659): No fix lists it. Left as is (comment only)

## foreign_loans.py

- 1 [bug] Breaking the loan treaty now counts as repudiation. Added an on_break hook to the ARTICLE that sets spec_sd_broke (60 days) on a withdrawing borrower whose spec_sd_lender is the other party. spec_sd_monthly_ledger now checks first for 'treaty gone and spec_sd_broke' and runs spec_sd_repudiate, and the old lost branch became an else_if with the comment updated. spec_sd_clear_loan now removes spec_sd_broke.
- 2 [text] Wrapped the conditions in spec_sd_may_borrow and spec_sd_can_lend in custom_tooltip blocks (spec_sd_no_loan_tt, spec_sd_rating_tt, spec_sd_free_to_lend_tt, spec_sd_reserves_tt) and added the 4 loc keys after SPEC_SD_ACCEPT_RISK. They render as 'at least 40 out of 100', 'fewer than 5 loans out' and 'at least 50% of the loan'.
- 3 [text] Added b_size and b_rate after the borrower/lender line. The first sentence of spec_loans.1.d now gives the amount, the rate and the TERM years.
- 4 [text] spec_sd_dlc_now now checks foreign_investment OR mp1_treaties. Added a nested rights(key) helper using AddLocalizationIf/GreaterThan_CFixedPoint, the same pattern hero.py and rivals.py use. The rights sentence now depends on the DLC check in spec_seek_loan_tt (which now ends at 'years.'), spec_loans.1.d, spec_loans.2.d and spec_loans_3b_tt. Added the SPEC_SD_RIGHTS_SEEK, _LEND, _OFFER and _LOSE keys.
- 5 [bug] Option a of event spec_loans.2 is now 'take'. It rechecks spec_sd_may_borrow and spec_sd_can_lend = { BORROWER = root } on scope:spec_sd_lender. Otherwise it runs the refuse cleanup, indented one level deeper.
- 6 [bug] The rating is now set clamped in one step. Repayment uses add = 10 max = 100 and default (spec_sd_on_default) uses add = -15 min = 0.
- 7 [text] Added an 'own' AddLocalizationIf on spec_centre_trust (only if centres.ON) to the end of spec_loans_3b_tt. New key SPEC_SD_REPUDIATE_TRUST renders as 'Our [concept_spec_exchange] loses #N 50%#! of its [concept_spec_trust].'
- 8 [polish] (foreign_loans.py part) Added the module-level helper _tell_lender(key, cond). Event 2 option a adds _tell_lender('spec_loan_taken', ' root.var:spec_sd_lender ?= this') after take. Option b adds _tell_lender('spec_loan_declined') after refuse.
- 9 [text] spec_offer_loan_tt now reads 'what our [concept_investment_pool] lent counts toward ... we write that sum off as Bad Debts and lose {trust}'. spec_loans.1.d now reads 'what our investors lent counts toward'.
- 10 [text] Added tp_yes and tp_no to both action tuples and widened the loop unpacking. The loop now writes the 4 _proposal_third_party_accepted/declined _name/_desc keys for spec_offer_loan and spec_seek_loan. No effects_desc was added.
- 11 [polish] Added 'max = var:spec_sd_pool_cash' to spec_sd_pool_left after min = 0.
- 12 [polish] Deleted the dead RATING_DESC constant. The two blank lines before def _log are kept.

Left for later:
- 8 [polish] Part 2: add spec_loan_taken / spec_loan_declined to the loan NOTES block in tools/notify.py and update the line 72 comment: This edit belongs in tools/notify.py, which is outside my one-file scope. Dependency: generated spec_loans.2 now posts these two keys. Neither is in notify.py yet (grep found no matches), so notify.py must get these entries before the next regenerate, or the notifications will be undefined.

## notify.py

- Fix 1: loan toasts in NOTES. spec_loan_repaid body is now "[concept_spec_market_confidence] rises." plus AddLocalizationIf on spec_centre_trust with SPEC_LOAN_TRUST_UP. spec_loan_missed now says "When the default ends, it must keep paying or repudiate the debt." spec_loan_repudiated and spec_loan_lost append AddLocalizationIf on spec_centre_trust with SPEC_LOAN_TRUST_DOWN. spec_loan_lost now joins its first two sentences with ', and what'.
- Fix 1: loc() now defines SPEC_LOAN_TRUST_UP and SPEC_LOAN_TRUST_DOWN unconditionally, right after the SPEC_BURST_BAD block.
- Fix 2: replaced the module docstring with the new one covering all of the mod's toasts.
- Fix 2: added 'import founding' after 'import centres'. founding.py imports only tuning, so there is no import cycle.
- Fix 2: spec_exch_up adds ' It costs more [concept_bureaucracy].' only when founding.ON. With founding on (the shipped default) the generated text is unchanged, confirmed via notify.loc().

Left for later:
- Fix 1: tools/foreign_loans.py loc() changes (delete line 1006, line 1011 tooltip ending with AddLocalizationIf on SPEC_SD_TRUST_TT, add the SPEC_SD_TRUST_TT key): These edits are in another file, and this task covers only tools/notify.py.
- Fix 1: regenerate and check the generated loc contains the three new keys: I was told not to run generate.py or any build. notify.loc() output already contains SPEC_LOAN_TRUST_UP and SPEC_LOAN_TRUST_DOWN. SPEC_SD_TRUST_TT depends on the foreign_loans.py edit.

## hall.py

- 1. triggers(): added `has_variable = spec_hall` after `has_variable = spec_centre_trust` in spec_can_hall_raise. The AI raise in month() and the player's plus button are now blocked until the second pass sets the Hall's real level.
- 2. SPEC_HALL_RAISE_TT: 'months to raise a #v {_name(nxt)}#!' changed to 'months to raise our #v {_name(nxt)}#!'.
- 3. needs() and spec_hall_fd_N_tt now read 'a [Financial District] of level #v N#! or more in our seat (...)' and 'Our seat has a [Financial District] of level #v N#! or more (...)'.
- 4. (hall.py part) SPEC_HALL_RISING_TT: the hard-coded 'months.' is replaced by the SelectLocalization picking SPEC_HALL_MONTHS or SPEC_HALL_MONTH, with the inner quotes escaped as on SPEC_HALL_RISING_N.
- 5. Deleted the dead SPEC_H_HALL and SPEC_HALL_NAME loc lines and added the needed leading `+` on the concept_spec_hall and SPEC_HALL_RISING_N lines. Kept `lv`. The __main__ assert is now `assert "SPEC_HALL_MONTHS" in loc()`. Grep shows no other references outside i18n.
- 6. Docstring: removed the stale ' No paintings yet.' sentence, so it ends 'finished."""'.
- 7. SPEC_H_HALL_TT: the move sentence now reads 'Should our Exchange move its seat, the old building stays behind with any work the masons have begun, and our Hall falls a level.'

Left for later:
- 4. Same SPEC_HALL_MONTH/MONTHS change in tools/exchanges.py:650 (SPEC_BOARD_RISING): That line is in exchanges.py, and I only own hall.py. Another agent needs to make the same replacement there.
- Regenerate output (fixes 1-5): The task says not to run generate.py, check.py or any build, so the generated mod files still have the old text and trigger.
- Optional follow-up from fix 7: SPEC_SEAT_MOVE_TT (centres.py:4136-4137) does not warn about the Hall: It is in centres.py, not my file, and the task marks it as not part of the fix.

## icons.py

- 1. Added ("renown", "generic_icons/prestige", "a gilded laurel wreath around a small gold medal") to the concept_ SLOTS.update list after the "exchange" entry. icons.path('concept_renown') now returns gfx/interface/icons/generic_icons/prestige.dds, and that vanilla file exists. The explicit CONCEPT_ICON "renown" entry was left as it was.
- 2. Moved the blue chip comment from above charter_commodity to just above SLOTS["blue_chip"], and replaced the stale two-line Hall strip comment with the hall.track description. Only comments changed.

Left for later:
- Regenerate and check gui/spec_texticons.gui for texture = "None": The task says not to run generate.py or any build. The fix is in the source and path('concept_renown') no longer returns None, but the generated gui/spec_texticons.gui and the concept_spec_renown texture have not been checked. That check needs a regeneration.

## renown.py

- 1. Removed the dead spec_renown_bar script value. Dropped `+ bar_value()` from values() and deleted the bar_value() function. Also removed the unused SPEC_H_RENOWN loc key, so loc() now starts with concept_spec_renown. Before editing, a grep of tools/ and the repo (mod/ and beta/ excluded) found no other references to either key.
- 2. Updated the docstring. Line 3 now says points buy a speciality, a speciality's next level or a new charter. The ponytail note now says the AI pays for its specialities and their levels as the player does (centres._pursue_ai), but its charter moves (centres._charter_balance) cost it no Renown. I checked this against the code. centres.py:1283 and :1340 call renown.spend. _charter_balance calls spec_charter_to_N with no spend, and _renown_cost spends only on the buttons.
- 3. Fixed SPEC_H_RENOWN_TT so the level price uses COST_LEVEL. It now reads 'A speciality costs us #v {COST_SPECIALITY}#! Renown to take up and #v {COST_LEVEL}#! to raise a level, and a new charter'. That renders as 'A speciality costs us 1 Renown to take up and 1 to raise a level, and a new charter 2.' The new text has no colons, semicolons or dashes.

Left for later:
- Regenerate after fixes 1 and 3: The workflow task says not to run generate.py or any build. The generated mod/ output still holds spec_renown_bar, SPEC_H_RENOWN and the old tooltip wording until the orchestrator regenerates.

## founding.py

- 1. [text] Removed the unused `up` row of bare numbers. SPEC_FOUND_BTN_TT now reuses $SPEC_FOUND_UPKEEP$, the prose upkeep line, followed by the unchanged BuildTooltip line. alert_spec_found_alert_desc now reads "We have researched $banking$, built a $building_financial_district$ and have the spare [concept_bureaucracy] to found an {E}." The vanilla loc key `banking` ("Banking") exists in inventions_l_english.yml:584.
- 2. [polish] Replaced the module docstring. It now names Banking, the private markets law, and a Financial District in our capital or in our market's capital if we own it. This is a comment-only change.

Left for later:
- Regenerate (fix 1): The task forbids running generate.py or any build, so the generated loc output has not been refreshed yet. Fix 2 is comment-only and needs no rebuild.

## market_tab.py

- 1. Normal credit now has its own no-room line. Added split_room, no_room, normal_cap and loose_all after the no_credit defaults in loc(). SPEC_POLICY_LOWER now uses {no_room}, which picks SPEC_CREDIT_NO_ROOM under Loose and the new SPEC_CREDIT_NO_ROOM_NORMAL otherwise. That key is added in the net_loc block, which only exists when NORMAL_SHARE < 1, and renders as "Not lending past #v 70%#! of the Lending Limit under [Normal]". SPEC_STANCE_NORMAL_TT now says they lend only up to 70% of our Lending Limit, [spec_normal_limit] months. SPEC_STANCE_LOOSE_TT now adds ", all the way to our Lending Limit".
- 2. SPEC_CREDIT_LENDING_LOCKED now shows spec_lend_limit instead of spec_credit_limit. leverage.py always defines spec_lend_limit.
- 3. SPEC_LEV_LIMIT normal_line now starts with "Only": "... months. Only [Loose] credit lends all the way."
- 4. Added VIEWING = "spec_exch_viewing" and CHARTER = "spec_charter_pick" below DESIGN. They match exchanges.VIEWING and centres.CHARTER_POP. CLOSE now clears both before ClosePanel. The tab buttons' {n}_button_click also clears both after DESIGN.
- 5. Added abroad = AddLocalizationIf(spec_sd_lev > 0.05, 'SPEC_PL_LEV_ABROAD') at the top of loc() next to pl_rows. SPEC_PL_LEV shows it inside the months bracket. New key SPEC_PL_LEV_ABROAD " counting our loans to other governments" sits in the same leverage.ON block. needs_loc extra["PL"] (line 815) now shows spec_lev_risk with the same note.

Left for later:
- Fix 4 side-bar buttons (generate.py:2671): This is in tools/generate.py, which is not my file. The side-bar lambda there needs to clear market_tab.VIEWING and market_tab.CHARTER after the DESIGN clear. Both constants now exist in market_tab.py. Until generate.py is changed, opening a vanilla panel from the side bar leaves a view or charter popup flag set.
- Fix 4 optional: generate.py:2744 literal 'spec_exch_viewing' -> market_tab.VIEWING: This is in tools/generate.py, not my file. It is optional cleanup only.
- Fix 1 optional: spec_credit_normal_desc (generate.py:2504) cap sentence: This is in tools/generate.py, not my file. The decision-button text there still does not mention the 70% share.
- Regenerate and in-game checks (fixes 2, 3, 4): The task forbids running generate.py, builds and the game. Output is not regenerated. Still to check in-game: popups no longer reappear after a tab switch or Finance close/reopen.

## generate.py

- 2. Stance previews ignore the Depression's halved credit: generate.py:678 now appends `if = { limit = { var:spec_ld ?= 2 } multiply = depression.HALF_CREDIT }` after `capped` in `preview`. This is the same step depression.LESS_CREDIT applies in spec_monthly after the caps, so spec_credit_preview and spec_credit_preview_loose now both halve during the Depression phase. Lines 679-680 are unchanged.

Left for later:
- 1. Normal Credit button tooltip never mentions NORMAL_SHARE (SPEC_STANCE_NORMAL_TT / SPEC_STANCE_LOOSE_TT): The fix belongs in tools/market_tab.py, lines 2622-2623, which this worker does not own. The finding says to leave generate.py:2504/2506 alone because that loc is dead. The same goes for the related lowercase 'only' at market_tab.py:2209 and the SPEC_CREDIT_NO_ROOM wording at market_tab.py:2611.

## levers.py

- 1. line 744: replaced the stale 'multiply = 25' assertion with `assert "multiply = 25\n" not in v and "multiply = 5\n\tround = yes\n\tmultiply = 10\n" in v  # grain's 500 is capped at DEFAULT_TAX_COST`; the 1.5 Great Issue assertions further down now run and pass

## concepts.py

- Fix 1: line 188 concept_spec_foreign_panic_desc now lists 'heavy trade, a government loan between them, or one owning part of the other's economy.' (one-line change, nothing else touched)

Left for later:
- Fix 1 follow-up: regenerate the mod afterwards: The task rules forbid running generate.py or any build, so the mod was not regenerated. Run generate.py later so the change reaches the shipped localization.
- exchanges.py and hall.py self-checks: Not needed. Neither file imports concepts.py (grep found no imports).

## depression.py

- 1. Concept text now reads 'investment rights, loans between governments, heavy trade and foreign ownership'. The docstring says 'market, subject and government loan ties always'. The SPREAD_MIN comment says 'investment 0.6 and loan 0.7 always'. The docstring's generate.py hooks now include 'LESS_CREDIT after this month's credit'. I confirmed that depression.LESS_CREDIT exists and that generate.py line 1558 uses it.
- 2. The spec_ld_deepens toast now begins its second sentence with 'Output, investment, construction and trade will stay weak until the world recovers.'
- 3. span() moved unchanged from above loc() to just after PHASES. The spec_ld_lifts toast is now an f-string with {span(RECOVERY_MONTHS)}. It renders as '...will return over the coming #v 2#! years.'

Left for later:
- Regenerate output: The task says not to run generate.py. The concept_spec_long_depression_desc loc and the two toast strings in the generated output will change on the next regenerate.
- Self-checks of exchanges.py and hall.py: Not needed. Neither file imports depression. Only generate.py, hero.py, values_table.py and tuner/engine.py do.

## rivals.py

- Fix 1 part 1: replaced the two-line comment above flush (old lines 902-903) with '# the toast names the rival by spec_exch_full on spec_note_src (exchanges.custom_loc)'
- Fix 1 part 2: deleted the dead if/else block that saved spec_note_state (seat, else capital) in the flush every_in_list; body is now variable / save_scope_as = spec_note_src / prev = { post_notification = spec_rival_{k} }. spec_note_state no longer appears in tools/rivals.py

Left for later:
- Fix 1 part 3: tools/rival_notification_testbed.py line 19 (spec_test_{kind}_seats on scope:spec_note_state): Not my file; I own only tools/rivals.py. It is now the only reference to spec_note_state under tools/. This test-only scope will be unset until the line is removed.
- Fix 1 part 4: tests/mechanics/rival_notifications.txt seat setup, clear_variable_list and seat checks: Not my file. The seat checks (lines 53-55, 73-75, 86-88) will fail until they are removed. Run that case only if the owner asks for tests.
- Regenerate dev or beta output: The task forbids running generate.py or any build.

## interest_list.py

- Fix 1 edit 1: line 640 comment now reads `if g:  # the lever flags by name too` (the stale Great Issue mention is gone)
- Fix 1 edit 2: deleted the alias line ` SPEC_IL_SORT_LEVER_TT: "$SPEC_IL_SORT_LEVER_BASE_TT$"` (was line 1074)
- Fix 1 edit 3: renamed the key SPEC_IL_SORT_LEVER_BASE_TT to SPEC_IL_SORT_LEVER_TT (was line 1077). Its text and the next line are unchanged, and line 889's tooltip = "SPEC_IL_SORT_LEVER_TT" still matches

Left for later:
- Regenerate localization and keys.json: The task says not to run generate.py or any build, and tools/i18n is off limits. The generated loc, keys.json (which still lists SPEC_IL_SORT_LEVER_BASE_TT at line 2729) and the Morgenroete copy will drop the old key at the next regenerate, i18n build and patch rebuild. The translation still matches by text id c05d02a98d.
- hall.py self-check fails: This failure is not caused by my edits. hall.py does not import interest_list and has no SPEC_IL_ references. It has uncommitted changes in the working tree from someone else (git status shows M hall.py), and its own assert at line 390, `"SPEC_HALL_MONTHS" in loc()`, fails. A likely cause is the `+ f'...'` concatenation on line 354, which looks like it cuts off the following string literals. I left it alone because hall.py is not my file.

## Done by hand after the pass

- notify.py: notifications for spec_loan_taken and spec_loan_declined, which foreign_loans.py now posts
- generate.py: the side bar's Finance buttons also close the other-Exchange view and the charter popup
- exchanges.py: SPEC_BOARD_RISING says month or months, as the Hall's tooltip does

## Balance proposals

- foreign_loans.py:936 AI accepts loans it does not need when relations are Amicable. DIPLOMATIC_ACCEPTANCE_BASE in _action: -10 -> -25. Amicable alone then gives -5. Need (+50) or a safe lender (+40) still carries acceptance. Applied at the owner's request 2026-12-05 (D-030).

## Refuted by the skeptics

- exchanges.py:406 AI Provincial Exchanges never quote even when their Hall gives them places. The Standing gate is deliberate, and the proposed fix would change nothing in practice. tuning.json sets PROVINCIAL_LIGHT to 1. Under it, generate.py's spec_market_light makes every AI with Standing below 1 (Provincial) run a light market. A light market skips all per-good work: market reads, goods words, booms and goods weights.

When a market goes light, spec_goods_clear removes everything goods_vars() lists, and that includes spec_mv_total. The comment at generate.py:1099 says it directly: "a light market has no goods weights (spec_mv_total)". The same clear-out takes the per-good reads that ai_quote's limits use, spec_weight_<g> and spec_word_<g>.

So the suggested limit (`is_player = no has_variable = spec_exch_stand has_variable = spec_mv_total var:spec_mv_total > 0`) would still leave out every Provincial AI. Quoting a good in a market that has no booms or goods words would do nothing anyway.

The Hall is not wasted for a Provincial AI either. Each level above the first still raises where Trust rests (hall.rest_part, REST). Where the AI gets places it cannot fill, that follows from the per-good work being cut on purpose for performance. It is not a bug in the quote gate. The docstring ("National Standing or better") matches what the code does.
- exchanges.py:600 The Famous Instrument is no longer shown anywhere, and its loc is dead. The facts are right. Commit 6647434 took SPEC_HOUSE_INSTR_LINE and SPEC_HOUSE_INSTR_TT out of the GUI. Nothing in the repo references SPEC_HOUSE_INSTR_LINE/ON/OFF/TT, spec_exch_instr or spec_exch_instr_tt except tools/exchanges.py lines 456 and 600-604. But this was a recorded owner decision, not an oversight. docs/review/DECISIONS.md D-024 (owner, 2026-12-03) says: "The Famous Instrument line left the banner; the mechanic itself is unchanged pending the owner's call." The owner's quoted reason was: "we need a different section for the special ability/perk.. honestly maybe we just remove that whole mechanic". Both proposed fixes make that open call for the owner. Putting the instrument back in the hero-name tooltip designs the "different section" the owner asked for. Deleting the loc assumes the mechanic will be cut. The voice problems ("while the country is on the Gold Standard", "quoted on its floor") are only in loc that no GUI shows, so no player sees them now. They should be fixed with whatever the owner decides, not on their own. Leaving the dead loc in place does no harm.
- exchanges.py:601 The Famous Instrument appears nowhere in the 1.5 GUI; its loc keys are dead. The facts check out, but this is a decision the owner left open on purpose, not an oversight. In the generators, SPEC_HOUSE_INSTR_LINE/_ON/_OFF/_TT (tools/exchanges.py:601-604) and the custom loc spec_exch_instr/spec_exch_instr_tt (line 456) are no longer used by any .gui or loc. Commit 6647434 removed the hero widget that used `tooltip = "SPEC_HOUSE_INSTR_TT"` and `text = "SPEC_HOUSE_INSTR_LINE"`. docs/review/DECISIONS.md D-024 records that change: "The Famous Instrument line left the banner; the mechanic itself is unchanged pending the owner's call". It cites the owner's own words: "we need a different section for the special ability/perk.. honestly maybe we just remove that whole mechanic". docs/review/REVIEW.md items 1.5-1.9 are also still open. Neither proposed fix fits. Putting the instrument back in SPEC_HERO_EMBLEM_TT places it where the owner never asked; the owner asked for a separate section, which would be a new feature. Deleting the keys decides the owner's open call for them, and it would also strand a mechanic that still runs, the spec_exch_instrument modifier plus the tail() hook multipliers. Unused loc keys and custom loc cause no errors and cost nothing. The mechanic is also not fully hidden: the +10 prestige appears under "Famous Instrument" in vanilla's prestige breakdown, because the modifier has a name and an icon. Only the two hook multipliers are invisible.
- exchanges.py:743 OPEN_DESIGN still clears the Close confirmation the popup used to hold. The finding's facts are right, but the behaviour is harmless and arguably what we want. `OPEN_DESIGN` (tools/exchanges.py:743) does still clear `spec_exch_closing`. The Close confirmation now sits in `founding.close_row`, the Overview's foot (tools/exchanges.py:2058). The designer opens from the pencil on the same Overview hero (line 825) and from `OPEN_SEAT` (centres.py:4092). Opening it cancels a pending destructive confirmation, so after the popup closes the button shows plain "Close" again instead of Yes/No. Nothing is lost and nothing fires by mistake. Nothing else clears `CLOSING` except the row's own Yes/No buttons, not a tab switch or closing Finance. So this clear is one of the few points where a stale pending confirmation gets reset. Removing it would leave the Yes/No armed for longer, which is the less safe choice. The repeated string is style only and out of scope. `close_row` likewise hardcodes 'spec_exch_design' instead of using `DESIGN`. No defect to fix.
- centres.py:4521 Old monthly-trust lines still written under the resting point. Players never see either part. TRUST_REST_ON is not set in tuning.json, so REST_ON defaults to 1, and the tooltip uses rest_now/rest_why (centres.py 4496, 4504). Extra SPEC_TRUST_M_* and SPEC_TRUST_M_CUT keys are harmless orphan loc: nothing references them, and Victoria 3 does not complain about unused keys. The Money Market sentence at 4510 is only in the non-REST fallback, which is switched off. Other switched-off fallbacks keep the same old charter text too: NAMES_ON/EARN at 4555 and 4690-4696, and _choice_loc at 4728. Removing just this one is a style-only cleanup of an unused path, not a fix to anything shown. Taking the English keys out would also leave the translated copies (tools/i18n, off limits) without a source for no player-facing gain.
