# Exchange redesign (scope L) — working state

Branch `claude/consolidated` (base e013897). Proposal: C:/Users/rwdav/AppData/Roaming/Claude/side-session-notes/local_534889c9-ff49-4125-ac70-7fcc76c4502c/exchange_rich_design_proposal.md
User chose L on 2026-12-02: identities, Renown + path levels I-III, 5-level building, instruments for all, visual pass.

## Rules
- New numbers go to the user as old -> new for approval before tuning.
- Each new painting is compared beside vanilla before the user sees it. Paint in batches of at most 4 and check a contact sheet; only `-Model gpt-6.1-terra` works.
- Translations wait for release. Tooltips use vanilla sentences, never "Label: value".

## Engine limits (handover from the flavour session)
- A GUI texture can't come from loc or GetCustom. Per-variant art means stacked icons with `visible` conditions (see exchanges.emblem(), about 103 icons).
- The player can't type a name; names come from STYLES / LANDMARKS / LANG presets.
- Financial Districts have no throughput modifier. The seat bonus uses SoL (54cd202).
- The designer is a page of the Finance window, shown while the `spec_exch_design` var-system flag is set. `spec_exch_grid` and `spec_exch_seats` toggle its pickers. Each emblem cell has its own sgui (spec_sgui_exch_emblem_N).
- Emblem indexes are fixed (houses 1-37, regional 38-43, symbols 44-49, nations 50-103). Append new ones only.
- Not verified in game: the designer and overview look, and their clicks.
- Open: rival toasts (rivals.py around line 902) say "<city> Exchange"; they should use $SPEC_EXCH_NAME$.

## Replan (2026-12-02, supersedes scope L)
Plan: docs/review/EXCHANGE_REPLAN.md (Fable). Decisions D-001..D-006 in docs/review/DECISIONS.md: Trust drift, Board slots by Hall, five Charters, no 3D figure/monument. Build order in EXCHANGE_REPLAN 5.4; draft numbers still need approval old -> new.

## Polish pass (2026-12-02 evening; owner: "a lot of low quality AI slop", wants premium)
Done: tab rebuilt on vanilla's overview layout (banner + rank badge + pencil, Trust in cohesion_bar frame, Charter
medallion card, Specialities 2x2 around a Standing ring, centred default_header). Banner painting: picture_rival_banner.dds
(icons.py crop). Vanilla reference: Fable review (this session) + power_bloc_formation_panel.gui 831-1257 (customization popup).

Typed name: IMPOSSIBLE. PdxGuiEditboxGetText returns CUTF8String; nothing in vanilla/CK3/Imperator/HOI4/Workshop
reads editbox text into script. Fallback = name styles (arrows) + die. Probe code removed.

Built (all in generators; verified in the dev game 2026-12-02 unless marked):
- "Our Exchange" popup (exchanges.popup_type, default_popup): tabs Identity / Seat. Identity = name row, preview card,
  Emblem customization_option + grid, Seat button, Charter read-only. Seat = market capital browser (FD, pop,
  infrastructure, GDP, zoom, Move Here). Opened by the hero pencil and the tab's "Change Seat".
- Seat = market capital when we own it (centres._seat_mc / _mc_switch over 765 state regions; cost = charter Trust
  cost + vanilla moved_market_capital_recently for MC_YEARS=5). Subjects in another's market keep the old rule.
  NOT VERIFIED: Move Here execution (no Financial District candidates early in a game).
- Tab: banner per held charter (picture_charter_1..3_banner, fallback picture_rival); Trust strip (icon left, level,
  value, segmented bar); Charter hero card + "Grant a Charter"/"Change Charter" -> charter popup (centres.charter_popup_type)
  with three cards; Specialities frame = our place (principle tier 3/2/1 / plain), x and arrows on hover; Board tiles
  "+ Quote a Good" and an empty-state line at Provincial; Paths compact (effects column removed).
- Paintings: art/raw/picture_charter_1..3.png (gpt-6.1-terra via art/paint.ps1); #3 repainted without flags.

Open: France's default emblem is the pagoda ("Merchants' Hall"), pre-existing; seat browser empty until a state has a
Financial District. Loans Between Powers errors fixed in foreign_loans.py (lender block guarded); not re-seen in game.
Nothing committed.

## Overview, names, founding (2026-12-02 late; D-009..D-012)
Built (generators; check.py clean; synced to rivals_live; NONE checked in game yet):
- Overview tab first (exchanges.overview): identity (banner, Trust, Charter, Specialities) + "Our Markets" rows, one per
  tab, click opens it. Trading Floor = Board + Paths + Companies (exchanges.floor). Seat only in the popup's Seat tab.
- Exchanges tab rows: Exchange name (SPEC_EXCH_NAME) + emblem; country in tooltip.
- tools/founding.py: found/close, bureaucracy upkeep 50/150/300/500 by Standing, 5-year wait, 14 starters on
  on_game_started, AI 25%/yr with bureaucracy >= 50, one-time migrate keeps older saves' Exchanges.
- Map probe (D-011): rivals_live only, NOT in generators -> next sync deletes it. Needs a restart.
To check (new 1836 game): Overview rows/clicks, names in the Exchanges tab, starters, Found card + tooltip, upkeep
modifier, close confirm + 5-year wait, map probe (default map near zoom + JE map mode), error.log.
Caveats: USA/JAP names follow the seat (may not read New York / Dojima); tuner engine.py:995 assumes every economy has an
Exchange (needs flag + refit + trust targets); AI 25%/yr is new, unapproved.

## Header, score, buildings, ladder (2026-12-03; D-013..D-016)
Built (check.py clean; synced to rivals_live; NOT checked in game):
- Two-line header with our Exchange's name (D-013). Score strip under the banner + confidence chart on the Overview (D-014).
- Upkeep 50/150/300/500 as country_bureaucracy_cost_add (a usage line).
- Buildings (D-015): art/raw backdrop_1..12 + hall_<37 keys>; banners DXT1. spec_exch_building unset = Its Own (house hall);
  monthly building_default draws a region-weighted general building for Exchanges in no house's seat. Picker arrows wrap
  through Its Own only when the Exchange has a house. Name field is a button + hint line.
- Specialities ladder (D-016): numbered columns, Standing heads, "Lost first" tag, order hint.
Map icons (D-011, 2026-12-03): patched copies of vanilla map_markers.gui + map_modes.txt (exchanges.map_markers,
map_modes); need a restart, then a month for var:spec_exch_here. Recheck both after game updates; BPM/CMF overlap unchecked. A dev save started under the old
STARTER/random draw keeps that building; cycle the picker to Its Own to see the house's hall. Unused loc SPEC_RING_SCORE left in centres.py.

## Polish round 2 (2026-12-03; D-018..D-021)
Synced to rivals_live. Seen in game: Seat tab wording + "Move Both Here", Standing name on the score strip, Identity tab
banner preview + 2x2 options. Not seen yet: taller banner on the Overview after resync, speciality upkeep (needs a
restart), charter_commodity icon in the charter cards. Map markers still draw nothing in the JE map mode (next: test the
default map mode after a restart; fallback mm_market_areas). Bureaucracy tooltip "from <country>" grouping is engine-built.
