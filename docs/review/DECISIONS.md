# Decisions from the review

Each entry: What / Why (owner's words) / Source item / Kind (tune, change, remove, new) / Status (agreed, spec'd, implemented).

## D-001 Replan the Exchange to power-bloc depth
- What: adopt docs/review/EXCHANGE_REPLAN.md (Charters, Trust resting point, Renown, Speciality levels I-III, Board, Hall, instruments for all, heritage houses, Livery designer popup). Replaces the scope-L proposal. Draft numbers still need approval as old -> new.
- Why: "this is the level of customization im looking for around exchanges ... we want a novel experience for exchanges specifically, we arent just recreating power blocks".
- Source: review of area 1 onward (REVIEW.md 1-7). Kind: change. Status: agreed 2026-12-02.

## D-002 Trust drifts to a resting point
- What: credit policy stops adding flat Trust each month; Trust drifts 1 a month toward a resting point (credit policy, leverage, Bad Debts, reforms, Hall...), shocks still hit at once, bar shows the resting point and Trust at stake. Tuner refit required.
- Source: EXCHANGE_REPLAN 2.2. Kind: change. Status: agreed 2026-12-02.

## D-003 Board slots come from the Hall
- What: quote slots 0-4 by Hall level (was 0-3 by Standing).
- Source: REVIEW 5.1, EXCHANGE_REPLAN 2.5. Kind: change. Status: agreed 2026-12-02.

## D-004 Five Charters in the first release
- What: Merchants' Bourse, Bankers' Exchange, Share Market, Curb Market, Free Port Exchange.
- Source: EXCHANGE_REPLAN 2.1. Kind: new. Status: agreed 2026-12-02.

## D-005 No 3D figure, no monument
- What: drop the pediment figure and the monument building; the Hall paintings carry the visuals.
- Source: EXCHANGE_REPLAN 2.5, 2.9. Kind: remove. Status: agreed 2026-12-02.

## D-007 The Exchange sits at the market capital
- What: the seat is the market capital. Moving it (from the customization popup's state browser) calls set_market_capital, costs the Exchange's move price (-25% Trust, 10-year lock, as today) and adds vanilla's moved_market_capital_recently (-10% throughput). Subjects in another's market keep the old seat rule. The tab's seat list goes; the popup's Seat tab replaces it.
- Why: "I think we should tie exchange location to market capital location.. the vanilla feature.. the seat of the exchange list for market capital location sucks"; cost: "Trust cost + vanilla".
- Source: polish pass 2026-12-02. Kind: change. Status: implemented 2026-12-02 (D-007 move not yet run in game).

## D-008 Speciality frames show our place on the path
- What: a speciality's frame shows our place on that Path to Renown last year: plain outside the top three, I third, II second, III first. Matches the effect steps already in PURSUE_FX (x1/x2/x3/x4, first-place bonus). Visual only.
- Why: "the specialties dont make sense with icon levels because there is only one level. the only thing that changes is your 1st, 2nd, 3rd, or less position".
- Source: polish pass 2026-12-02. Kind: change. Status: implemented 2026-12-02.

## D-006 Emblem: keep paintings whole
- What: the 103 paintings are finished seals with their own ground and rim, so no tinted ground layer; tint only an outer ring (metal by Hall) and the Livery stripe. (Claude's check of art/raw, Fable's fallback; confirm when step 6 starts.)
- Source: EXCHANGE_REPLAN 6.3. Kind: change. Status: proposed.

## D-009 Finance opens on an Overview tab
- What: a new first tab, Overview, built like vanilla's power bloc overview: banner, Trust, Charter and Specialities move there from the Trading Floor, plus one summary row each for Speculation, Banking and Exchanges. The Trading Floor keeps the Board, Paths to Renown and Companies.
- Why: "I think we should have an overview tab as the first tab in our finance panel. and it should be similarish to the power block overview ... more of a summary view of the rest of the tabs".
- Source: owner request 2026-12-02. Kind: change. Status: implemented 2026-12-02 (exchanges.overview, market_tab.tabs); not yet checked in game.
- Note: the seat of the Exchange is set only in the "Our Exchange" popup's Seat tab, not on the Overview ("the seat of the exchange part should be bundled into the exchange setup / customization").

## D-010 The Exchanges list names Exchanges
- What: the Exchanges tab rows show each Exchange's own name and emblem; the country goes into the tooltip.
- Why: "rework the exchanges tab with the names of the exchanges instead of country name.. and drop the country flag and just keep the exchange icons".
- Source: owner request 2026-12-02. Kind: change. Status: implemented 2026-12-02 (centres.py rows, column head, tooltips); not yet checked in game.

## D-011 Exchanges on the map
- What: emblem and name of every Exchange drawn over its seat state on our journal map view, like vanilla's power bloc leader markers. Probe first: build only if a small override works; if it needs a copy of vanilla's whole gui/map_markers.gui, ask again.
- Why: "extend our speculation map mode to add on map icons and names of all the exchanges.. like how power blocks work".
- Source: owner request 2026-12-02. Kind: new. Status: agreed 2026-12-02 (probe first). Probe files sit in the dev live folder only (gfx/map/map_modes/spec_probe_map_modes.txt, gui/spec_probe_markers.gui); they need a game restart to answer.
- 2026-12-03: the probe showed a marker cannot be overridden from another file. Owner: "Yes, copy it". Built: generate.py ships patched copies of vanilla's gui/map_markers.gui (city_marker carries the emblem and, nearer in, the name; vanilla's city names hidden on our map) and gfx/map/map_modes/map_modes.txt (the journal entry map mode draws city_marker). First try used state_effect_marker: the engine makes those only for states with an effect, so nothing drew (probe 2026-12-03). The seat state holds var:spec_exch_here (monthly, lapses after 40 days). Both copies must be rechecked after every game update; the patches assert their anchors. Status: implemented; needs a game restart to see. 2026-12-05 (owner: icons "visible from full zoom out", "add country names back"): the map mode names countries; market_marker never drew on our map (the engine makes it for the goods map modes), so each country's diplomacy marker carries its Exchange past close zoom, seen in game out to the far zoom line (900). Past it the engine makes no country or state marker but power bloc leaders' (probe), so nothing shows at the last zoom steps.

## D-017 Power bloc rank badges in the Exchanges list
- What: each listed Exchange's place sits on vanilla's power bloc rank badge (gold 1st, silver 2nd, bronze 3rd, plain after) instead of a bare number.
- Why: "in the exchanges tab can we swap the basic numbers to have the power block looking ranks? they just look nicer".
- Source: owner request 2026-12-03. Kind: change. Status: implemented and seen in game 2026-12-03 (centres.badge).

## D-012 Exchanges are founded, and cost bureaucracy
- What: an Exchange must be founded (needs Banking and a Financial District in the seat state). Upkeep is bureaucracy by Standing: -50 Provincial, -150 National, -300 International, -500 World Centre (owner 2026-12-02: "should be significantly more.. look at what other things generally cost"; was -10/-25/-50/-75). That is 1/3/6/10 Government Administration levels at +50 each; every country's base is +100. Fourteen exist at the 1836 start: London, Paris, Amsterdam, Brussels, New York, Berlin, Frankfurt, Hamburg, Vienna, St Petersburg, Madrid, Lisbon, Copenhagen, Osaka (Dojima). The AI founds only with that much spare bureaucracy. A country may close its Exchange (upkeep ends; Trust, charter and specialities reset); founding again waits 5 years. The AI never closes. Tuner needs a has-Exchange flag, a refit and its four trust targets revisited.
- Why: "making exchanges an investment / establishment cost like how power blocks work ... at start date of the game we can establish whatever realistically existed then"; cost: "a persistent cost like diplo for power block.. but not diplo obviously and make sense in context of exchange".
- Numbers (new, for approval): AI founds with 25% a year once it can and has bureaucracy >= 50 spare (the Provincial upkeep). Founding sets Trust to half of Calm and Standing to Provincial.
- Source: owner request 2026-12-02. Kind: new. Status: implemented 2026-12-02 (tools/founding.py, hooks in centres.py); needs a new 1836 game to check. Older saves keep every Exchange they have (one-time migrate).
- Upkeep is a usage line now (country_bureaucracy_cost_add), not generation: "the beurocracy cost is classified as timed modifier and under total generation of beurocracy instead of usage section in the tooltip" (2026-12-02).

## D-013 The panel's header names our Exchange
- What: the Finance window takes vanilla's two-line header (default_block_window_two_lines, as the power bloc panel): our Exchange's name on top, "Finance" under it; with no Exchange, "Finance" over the country's name.
- Why: "instead of calling the top of the panel 'finance' you could also redo it like power blocks how it has the name".
- Source: owner request 2026-12-02. Kind: change. Status: implemented 2026-12-02 (exchanges._fin_head, market_tab spec_finance_window).

## D-014 Exchange Score gets its own section; confidence chart on the Overview
- What: under the banner, a gold strip like Trust's: the score large with its monthly move, world rank, and the four Standings as a bar with their names (unreached ones dimmed). Lower on the Overview, the 36-month market confidence chart.
- Why: "the exchange score could be its own unique look and section kind of like trust.. its probably the most important stat on the overview screen"; "put a chart related to the market confidence on the overview page".
- Source: owner request 2026-12-02. Kind: change. Status: implemented 2026-12-02 (exchanges.score_strip, conf_chart).

## D-015 The building on our banner
- What: the banner paints our Exchange's building, chosen in the Our Exchange popup (Building row beside Emblem). "Its Own" is the house's own hall: 37 paintings, one per historic Exchange, the default for any Exchange in a house's seat. Twelve general buildings for everyone else; an Exchange in no house's seat draws one weighted to its capital's region (western Europe: colonnade/royal/canal; Russia: rostral; East Asia: rice; India and Africa: cotton; and so on). The name field is now a button with a hint line, so renaming is visible.
- Why: "use codex to generate new backgrounds ... generate like 12 options to let players and AI choose from when setting up their exchange"; "you should weight certain buildings to certain exchanges.. honestly I think for all of the unique exchanges we have in game we should have a unique exchange building image"; "i dont see where I can edit name of exchange".
- Source: owner requests 2026-12-02. Kind: new. Status: implemented 2026-12-03 (exchanges BUILDINGS, REGION_BUILDINGS, building_default; icons BACKDROPS backdrop_1..12 + hall_<key>; DXT1 banners, 0.3 MB each).

## D-016 Specialities read as an ordered ladder
- What: the four speciality places are numbered columns, each headed by the Standing that opens it (1 always, 2 at National, 3 at International, 4 at World Centre). The last held place is tagged "Lost first" when Standing could fall below it; a line under the row says the last goes first.
- Why: "the order of specialties matters.. so we should lay out the specialties section / change it to help make that apparent to the player.. because if you lose exchange rank.. then you can lose your last added specialty".
- Source: owner request 2026-12-02. Kind: change. Status: implemented 2026-12-03 (centres.names_ring).

## D-018 Name plate, score strip, taller banner
- What: the Exchange's name, seat and house instrument sit on vanilla's faded header plate with a gold divider, the market capital icon and a prestige icon. The score strip drops the "#" rank line and the level names (they live in the bar's tooltip); its left icon is the current tier's icon. The banner grows 274 -> 350 px (crop 1112x700) so the building shows above the plate.
- Why: "put somewhat of a vanilla background to the exchange text and embelish its name, seat location, and special ability"; "the exchange score section shouldnt have the # blah blah part and the privincial, national, int, world etc labels"; "now I cant really see the buildings as well ... id like to see more of them".
- Source: owner requests 2026-12-03. Kind: change. Status: implemented 2026-12-03 (exchanges.hero, score_strip; icons.BANNER).

## D-019 Each speciality costs bureaucracy, rising
- What: holding specialities adds to Exchange upkeep: the 1st costs 25, the 2nd 50, the 3rd 75, the 4th 100 (25 / 75 / 150 / 250 in total). New numbers; tuning keys EXCH_SPEC_UPKEEP_1..4. The slot tooltips state each cost.
- Why: "we should make the player pay more beurocracy for each specialty they take.. each one costing a bit more".
- Source: owner request 2026-12-03. Kind: new. Status: implemented 2026-12-03 (founding.SPEC_COST, SPEC_MODS).
- Not possible: the bureaucracy tooltip groups country modifiers under "from <country>"; the engine builds that line, so "Exchange Upkeep" stays nested under it.

## D-020 Commodity Exchange charter icon; seat moves the market capital, said plainly
- What: the Commodity Exchange charter uses a painted brass balance with goods (art/raw/charter_commodity.png), matching vanilla's banking and stock exchange icons. When we hold our market capital, the Seat tab opens with "Our Exchange is our Market Capital", the seat line names it, the move button reads "Move Both Here", and the move and Change Seat tooltips lead with the market capital.
- Why: "the commodity exchange icon is a vanilla square.. i want a custom icon"; "make it more clear that changing the "seat" moves the actual market capital".
- Source: owner requests 2026-12-03. Kind: change. Status: implemented 2026-12-03 (icons SLOTS charter_commodity; centres seat loc).

## D-021 Standing name on the score strip; designer preview is the banner
- What: "Exchange Score" is followed by the Standing held (Provincial / National / International / World Centre), as Trust shows its level. The Our Exchange popup's Identity tab previews with the Overview's own banner (building edge to edge, emblem, name plate; no pencil), with Emblem / Building / Seat / Charter in a 2x2 grid under it. The old portrait card cut the painting off halfway and set the emblem across the seam.
- Why: "to the right of "exchange score" we put the actual name of the level they are at.. like how trust shows what its at"; "the customization window looks weird ... redo the layout of the icon and background".
- Source: owner requests 2026-12-03. Kind: change. Status: implemented and seen in the dev game 2026-12-03 (exchanges.score_strip, _preview, _options).

## D-022 Seat tab rebuilt; emblem stands on the name plate
- What: Seat tab = centred intro, "Current Seat" and "Other Cities" headers (vanilla default_header), our seat in the score strip's gold fade, even 76 px cards (market capital mark in a fixed slot, city over state, figures under, zoom + button at the right), list sized to its cards up to 412 px. Button reads "Move Market Capital" (others' markets: "Move Here"); its tooltip leads with vanilla's own benefits and penalties ([State.GetMarketCapitalEffectsDesc], [Country.GetMoveMarketCapitalEffectsDesc]). Banner: emblem 128 -> 108 stacked on the name plate over a soft generated shadow (icons.SHADOW), one block at the foot of the painting.
- Why: "the padding / layout of everything on the seat tab ... is bad"; "just "move market capital" is fine"; "show the vanilla benefits of moving the capital"; "add like a drop shadow ... behind the exchange icon"; "space the layout of the icon, name, seat, and special perk better ... seems disconnected".
- Source: owner requests 2026-12-03. Kind: change. Status: implemented 2026-12-03; banner seen in game, Seat tab and move tooltip not yet.

## D-023 Banner foot band (supersedes D-022's stacked emblem)
- What: a vanilla header band (default_header_bg, 112 px) across the foot of the banner: emblem 96 at its left, the name in the header font beside it over the gold divider, the Famous Instrument under them (small font, so long ones fit), and "Seated in <city>" by the market capital icon in the bottom-right corner. The building shows in full above the band.
- Why: "put the emblem over the colored background with the name too.. and the seat text can be moved to the bottom right of the container"; the stacked version "just looks bad".
- Source: owner request 2026-12-03. Kind: change. Status: implemented and seen in the dev game 2026-12-03 (exchanges.hero, FOOT_H/FOOT_X).

## D-024 Banner: whole painting, seat under the name with a map finder; instrument off the banner
- What: the painting keeps its own shape (540x340) above the band instead of under it. The band holds the emblem, the name, the gold divider and "Seated in <city>" followed by the map finder button (zooms to the seat; tooltip names it as the seat and, when held, our market capital). The Famous Instrument line left the banner; the mechanic itself is unchanged pending the owner's call.
- Why: "adjust the layout of the background building picture so you can see the whole picture"; "put the location under the name"; "get rid of the icon to left of "seated in" and put the finder button ... to the right of the location"; "we need a different section for the special ability/perk.. honestly maybe we just remove that whole mechanic".
- Source: owner requests 2026-12-03. Kind: change. Status: implemented 2026-12-03; painting + band seen in game, finder not yet.

## D-025 Exchange map icons when zoomed out
- What: the engine makes city markers only close in, so further out the market marker (one per market, on its capital) draws the Exchange seated there. Close in, the city marker draws it as before. An Exchange seated away from its market's capital (a subject's) shows close in only.
- Why: "the map icons work ... you just have to zoom in close.. we need to make it so they show when zoomed out".
- Source: owner request 2026-12-03. Kind: change. Status: implemented 2026-12-03 (exchanges.map_markers, map_modes); needs a game restart; not seen yet.

## D-026 Click an Exchange to view it
- What: clicking a row in the Exchanges tab opens a read-only view of that Exchange (its banner, score strip and Trust strip) with a button to open the country's panel. Right click still gives vanilla's country menu.
- Why: "when you click on an exchange in the exchanges tab of another country it actually opens up their exchange to look at".
- Source: owner request 2026-12-03. Kind: new. Status: implemented 2026-12-03 (exchanges.view_popup_type, centres.VIEW_CLICK, spec_sgui_exch_view); needs a game restart for the scripted GUI; not seen yet.

## D-027 Per-good Investor Interest history removed
- What: the monthly 36-month Investor Interest record for every good (spec_sh<n>_<good>, about 1,800 checked moves a month per player) and its chart in the goods panel are gone. Saves keep the old variables, unused.
- Why: "we also need to get rid of the per good speculation history tracking because it killed performance".
- Source: owner request 2026-12-03. Kind: remove. Status: implemented 2026-12-03 (goods_panel.patch; generate monthly and loc).

## D-028 One loan request per player per round
- What: every borrower looks for a lender on the same half-yearly pulse; a player now receives at most one request a round (spec_sd_asked, 30 days). AI lenders are unchanged, and the AI branch no longer admits players.
- Why: "i get spammed with loan events all at once".
- Source: owner request 2026-12-03. Kind: change. Status: implemented 2026-12-03 (foreign_loans spec_sd_look_for_lender); not seen in game.

## D-029 The AI quotes goods from 8% of its trade
- What: the 1.5 polish pass fixed a unit slip that set the AI's bar for quoting a good at about 3% of its trade; it is now the intended 8% (EXCH_AI_QUOTE_W 0.08), so AI Exchanges quote fewer goods.
- Why: asked to keep the intended 8% or restore 3%, the owner said "Yes" to keeping it.
- Source: POLISH_1.5.md (exchanges.py fix 3), owner 2026-12-05. Kind: change. Status: implemented 2026-12-05 (2079396); not measured in AI games.

## D-030 The AI takes a loan only when it needs one
- What: DIPLOMATIC_ACCEPTANCE_BASE -10 -> -25 in foreign_loans._action (the polish pass's proposal). Amicable relations (+20) alone now leave -5; need (+50) or a safe lender (+40) still carries acceptance.
- Why: "I mean do the loan fix" (correcting "don't loan fix").
- Source: POLISH_1.5.md (balance, foreign_loans.py:936), owner 2026-12-05. Kind: tune. Status: implemented 2026-12-05; not seen in game.
