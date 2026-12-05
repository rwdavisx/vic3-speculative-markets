# The Exchange, replanned (2026-12-02)

This plan replaces the "scope L" proposal. It keeps most of that proposal's parts but gives each one a job that only a stock exchange could have, so the result has the depth of a power bloc without being one. All numbers are a first draft and none is approved. Nothing here has been built or tested in game.

Words used throughout. The **Charter** is the Exchange's identity. **Trust** is its meter. **Renown** is its scarce currency. **Specialities** are the ten Paths to Renown, now with levels I to III. The **Hall** is the Exchange's building, with five levels. The **Board** is the list of quoted goods. The **Livery** is the Exchange's emblem, colours and pediment figure.

---

## 1. The core loop

The player decides how much of the Exchange's good name to stake on speculation. Quoting a good on the Board puts Trust on the line for that good's boom: a boom that ends in a correction pays Trust and Renown, and one that ends in a collapse or a panic takes both away. Renown buys the lasting things (Speciality levels, a new Charter), but the same Renown can be burned in a crisis to save the Exchange's name, so every point is a choice between growing and insuring. Trust no longer only moves by shocks: it drifts toward a resting point set by how the country lends (credit policy, leverage, Bad Debts, banking reforms), so a reckless country can ride booms for a while but its Trust keeps sliding back down. The Charter decides which of these bets pay double and which hurt double.

Why this is not a power bloc: a bloc's cohesion only drifts, its mandates only buy principles, and nothing the bloc owns is ever at risk. Here the meter takes hits and heals, the currency doubles as insurance, and the player can see on the bar exactly how much Trust the current booms could cost.

---

## 2. The systems

### 2.1 Charter (the identity)

**What the player sees.** A round medallion on the left of the panel with the Charter's icon, its name, one line of period flavour and its effects. The banner behind the Exchange's name is the Charter's painting.

**What they choose.** One of five Charters. Three are today's charters under clearer names, and two are new.

| Charter | What it does to speculation | Signature Specialities (can reach level III) | Barred Speciality |
|---|---|---|---|
| Merchants' Bourse (today's Commodity Exchange) | A quoted good's boom moves Trust twice as much instead of one and a half times, both ways. One more Board slot. | Price Setter, Futures Pit | Lender to Nations |
| Bankers' Exchange (today's Money Market) | The credit ceiling is higher. Each point of Bad Debts pulls the Trust resting point down further. | Lender to Nations, Sound Lending | Railway Mania |
| Share Market (today's Share Market) | Blue Chip climbs faster. A Bubble Burst costs more Trust. | Home of Great Companies, Railway Mania | Sound Lending |
| Curb Market (new) | Bear Raids and Press Campaigns hit harder. Leverage counts for more in the Trust resting point, so both the reward and the slide are steeper. | Busy Floor, Deep Pockets | Safe Harbor |
| Free Port Exchange (new) | Receives more capital flight. Goods we import can be quoted at half the usual trade share. | Open Door, Safe Harbor | Deep Pockets |

Every other Speciality is open to a Charter but stops at level II.

**The tradeoff.** Each Charter doubles one kind of win and one kind of loss. Changing Charter costs 2 Renown and a quarter of current Trust, and is locked for 10 years (today it costs a quarter of Trust and the same lock). Specialities above the new Charter's limit drop to that limit, and a barred one is removed.

**How it is built.** A country variable `spec_exch_known` already holds the charter (1 to 3); extend it to 5. The effects are the existing hook multipliers switched on the variable. The medallion is vanilla's `round_frame_dec` with five stacked icons shown by `visible`. The banner is five stacked paintings behind vanilla's fade mask. The choice is a scripted GUI per Charter, in a card window copied from `principle_selection_window.gui`.

**Vanilla counterpart and the difference.** Power bloc identity. A bloc's identity mostly gates which principle groups exist. Ours changes the size of the bets (what a boom pays and costs) and sets level limits rather than hiding Specialities, so the player always sees all ten and knows what the Charter is costing them.

### 2.2 Trust (the cohesion-like meter)

**What the player sees.** A wide bar from 0 to 120 in four bands (Distrusted, Doubted, Respected, Trusted, as today). Three things are drawn on it. The gold fill is current Trust. A small marker shows the **resting point**, where Trust is drifting to. A red end to the fill shows **Trust at stake**: how much would be lost today if every boom on the Board collapsed. The tooltip gives the value, the monthly drift, the full breakdown of the resting point, and what each band gives.

**What they choose.** Nothing directly; this is the scoreboard for every other choice. Credit policy, leverage, Bad Debts, banking reforms, the Hall and the Charter move the resting point. Quoting hot goods grows the red part.

**The tradeoff.** High leverage and loose credit earn money now and lower the resting point. Nothing is capped: the resting point falls by a fixed amount for every point of leverage above the safe line and every point of Bad Debts, so recklessness scales (as the owner asked). Shocks (collapse, panic, a repudiated loan) still hit current Trust at once, as today; afterwards Trust heals toward the resting point rather than staying where it fell.

**How it is built.** Current Trust stays in its existing country variable. The resting point is a script value with one `desc` line per cause, shown with `GetScriptValueDesc`, the same way vanilla shows cohesion's "due to" list. The monthly pulse moves Trust toward it by at most 1. Trust at stake is a second script value summed over the quoted goods. The bar is two vanilla horizontal progress bars stacked (red underneath at current Trust, gold on top at current minus at stake), four fixed band segments with vanilla's cohesion overlay texture, and a marker icon whose position comes from the resting point. Band effects stay as the existing `spec_trust_N` modifiers.

**Vanilla counterpart and the difference.** Cohesion. Cohesion only drifts and never takes a hit. Trust takes hits, shows the scar and the healing, and shows what is at stake before the hit lands. It also keeps four bands and a top of 120, so it does not read as a recoloured cohesion bar.

**Balance note.** This replaces today's rule where the credit stance adds a flat amount of Trust each month (+2 Strict down to -1 Reckless). That is a balance change and the tuner has to be refit for it. See section 5.

### 2.3 Renown (the currency)

**What the player sees.** A ring in the middle of the panel that fills toward the next point, with the count banked (at most 3) beside a new Renown icon. The tooltip lists what fills it each month and the last few gains and losses.

**What they choose.** What to spend each point on. Taking a Speciality costs 1. Raising one a level costs 1. Swapping one out costs 1 and locks that slot for a year. A new Charter costs 2. **Call on Our Name** costs 1: used during a panic or when a quoted good collapses, it halves that event's Trust loss and steadies Market Confidence. It has a 5-year cooldown.

**The tradeoff.** Spend Renown to grow, or hold one back as insurance. A full bank of 3 earns nothing more, so hoarding has a cost too. The ring also empties: a quoted good's collapse takes progress away, so careless quoting slows growth.

**How it is built.** Two country variables, the bank and the ring's progress out of 100. The monthly gain is a script value with `desc` lines. The ring is vanilla's `round_progress_default` in the power bloc ring frame. Each spend is a scripted GUI that checks the bank.

**Vanilla counterpart and the difference.** Mandates. Mandates come only from time and rank and only buy principles. Renown comes mostly from how booms end, can be lost, and can be burned in an emergency.

### 2.4 Specialities with levels I to III

**What the player sees.** Up to four slots in a row, each a brass plaque with the Speciality's icon in vanilla's tier frame (I, II or III), its place in the yearly world contest (first, second, third or unplaced), and an arrow when a level can be bought. Empty slots show a plus; locked slots show a lock and the Standing that opens them.

**What they choose.** Which of the ten Specialities to hold (slots stay at one plus one per Standing step, as today) and how far to raise each.

**The tradeoff.** A level raises the Speciality's gains and its costs together. Level I gives half of today's hook effects, level II gives today's, and level III gives one and a half times, including the cost side. The yearly contest stays: the country modifiers still depend on our place among all Exchanges holding the same Speciality, and a higher level adds to our score in that contest. So a level is a commitment to compete, not a flat bonus.

**How it is built.** One variable per Speciality for its level, beside the existing `spec_has_<key>` and `spec_lead_<key>`. The generator multiplies `NAME_FX` by the level. Slot widgets copy vanilla's slot states (active, new, empty, locked) from `power_bloc_panel.gui` with `principle_tier_1/2/3.dds` and `upgrade_arrow.dds`. The picker is a card grid copied from `principle_selection_window.gui`, each card showing all three levels.

**Vanilla counterpart and the difference.** Principles. A principle's level is a fixed bonus. A Speciality's level scales a gain and a cost and feeds a contest against rival Exchanges, so level III in a crowded field can be worth less than level II in an empty one.

**Optional later.** One unique Speciality per Charter (five new ones). Left out of the core because each needs a new mechanic and a new icon.

### 2.5 The Hall (the building)

**What the player sees.** A five-step track: Coffee House, Exchange Hall, Bourse, Grand Bourse, Palace of Commerce. The current step shows its painting and what it gives; the next shows what it needs and a Raise button. While building, a bar fills over a year. The large picture at the top of the Exchange panel is the current Hall's painting.

**What they choose.** When to pay to raise the Hall, and where the seat is.

**The tradeoff.** The Hall gives room rather than power. Each level above the first gives one Board slot (so quote slots now come from the Hall, not from Standing), and each level raises the Trust resting point a little. It costs a lump sum scaled to income, and needs Financial District levels in the seat's state and a Standing. Moving the seat (item 4.2 today) drops the Hall one level, because the old building is left behind.

**How it is built.** A country variable for the level and one for build progress; a scripted GUI for the button; the cost is a one-off treasury charge. The track uses institution-style level pips. The five paintings are stacked icons shown by `visible`.

**Vanilla counterpart and the difference.** Institutions' five levels in look only. There is no power bloc counterpart; a bloc owns no building. Standing is how the world ranks us; the Hall is what we paid for. Splitting slots between the two means a rich small country and a large careless one grow differently.

**Optional later, the monument.** At Grand Bourse, the government may build a real monument building in the seat's state through the normal construction queue; the Palace of Commerce level requires it. It is a new `building_type` in `bg_monuments` with `potential` on a state variable set for the seat. It needs a map model, and we cannot make one: it would reuse a vanilla monument's mesh, which may look wrong. This is an open question in section 6.

### 2.6 The Board (quoted goods)

**What the player sees.** A row of tiles like a quotation board. Each tile has the good's icon, its Investor Interest level in words, twelve small bars of its recent history, and the Trust it stands to gain or lose. Empty slots show a plus that opens the list of goods we could quote.

**What they choose.** Which goods to quote, and when to drop one.

**The tradeoff.** Unchanged from today (items 5.2 to 5.5): a quoted boom moves Trust one and a half times as much, and dropping a hot good costs Trust. New: a quoted boom that ends in a correction also fills the Renown ring, and a collapse empties some of it.

**How it is built.** Existing quote variables and scripted GUIs. The small bars reuse the monthly Investor Interest history already kept for the goods panel chart (item 6). The stake per tile is the same script value that draws the red part of the Trust bar.

**Vanilla counterpart and the difference.** None. This is the region of the panel that most makes it an exchange.

### 2.7 Famous Instruments

**What the player sees.** One instrument shown in vanilla's prestige-good frame and ribbon, with its name ("Consols", "Chicago Grain Futures") and its effects written out beside it, not hidden in a tooltip. It is bright while honoured and dimmed, with the reason, while suspended.

**What they choose.** At International Standing any Exchange picks one of eight types: Consols, Railroad Bonds, Grain Futures, Colonial Shares, Bills of Exchange, Mining Scrip, Cotton Futures or Sovereign Loans. An Exchange seated in a historical house's state may instead take that house's named version, which is a little stronger.

**The tradeoff.** Each type needs something kept up (a quoted good, a Charter, a Speciality, or the gold standard for Consols) and is **suspended whenever Trust falls below Respected**. So the instrument is a reward that a panic can switch off, which gives the player another reason to defend Trust. Changing type costs 1 Renown.

**How it is built.** A variable for the type; a scripted trigger for "honoured"; the existing prestige and two-hook effects moved under that trigger. Eight stacked icons.

**Vanilla counterpart and the difference.** Prestige goods in look. Ours can be lost and regained with Trust.

### 2.8 Houses

The 37 historical houses stay, with a smaller job. A house is now a **heritage**: a ready-made name, emblem, colours, pediment figure, lore line and named instrument for an Exchange seated in its state. Today the house overwrites the Exchange's identity whenever the seat changes (items 1.4 and 4.3). That has to change, because it would wipe the player's own design. Instead, when the seat enters a house's state the player gets a button, "Take up the heritage of the Amsterdam Beurs", which applies the house's whole Livery in one click; anything they then change stays changed. An Exchange that never customises still looks like its house, so the AI and a player who ignores the designer both get the historical result.

Vanilla has no counterpart. The nearest is a formable country's name and flag.

### 2.9 The Livery (name, emblem, colours, figure)

This is where the owner asked for the most. The engine sets hard limits: no typed names, no saved colour picker, no painted map, no composed statue. Within them, the plan is to give more combinations than the limits suggest by splitting each thing into parts.

**Name.** Two parts chosen separately with arrows: the form (14 styles today: Stock Exchange, Bourse, Börse, Royal Exchange of ...) and the place (the seat's city, the country, the state, or the house's landmark such as Wall Street or Change Alley). That gives about 56 names per Exchange, each correct in the country's language. A die picks at random. It is built with two index variables and `GetCustom` custom localization, as today. Rival toasts and the Exchanges tab must use the same name (item 10.3).

**Emblem.** Today the emblem is one painted picture out of 103. It becomes a medallion of three layers, each picked on its own: the **ground** (a flat disc in the first Livery colour), the **charge** (any of the 103 existing paintings, drawn on the ground), and the **ring** (plain, rope, laurel or toothed, in a metal). The metal is not chosen: it is bronze, silver or gold by Hall level, so a glance at any Exchange's emblem shows how grand it is. It is built with stacked icons shown by `visible`, the ground and ring tinted with `color`. Whether the existing paintings sit well on a tinted disc depends on how they were painted (see section 6).

**Colours.** Two Livery colours picked from a palette of 16 swatches in the style of vanilla's `color_option`. They tint the emblem's ground, a stripe under the Exchange's name, the fill of the Board tiles, and the Exchange's row in the Exchanges tab. It is built with two index variables; each tinted widget is generated once per palette colour and shown by `visible`.

**Pediment figure.** The statue counterpart. One of about eight fixed vanilla statue models (globe, lion, angel, armillary, prancing horse, bourgeois gentleman, dragon, elephant) shown in 3D in the designer and small in the panel banner. It is built with vanilla's `vfx` widget and a literal `entity_instance` per figure, shown by `visible`. It cannot be rotated by the mouse or combined with pedestals; a slow fixed turn is the most we can offer. These models ship with the power bloc DLC's files, so it needs checking on a game without that DLC.

**The tradeoff.** None; Livery is cosmetic, as in vanilla. The one mechanical tie is the ring's metal, which the player earns rather than picks.

**Vanilla counterpart and the difference.** The power bloc customisation window. Ours has heritage presets, a name in two parts, and an emblem whose metal shows the Hall.

---

## 3. Screen layout

### 3.1 The Exchange panel (a tab of the Finance window)

From top to bottom:

1. **Banner.** Full width. The Hall's painting on the right half and the Charter's painting on the left, joined by vanilla's fade mask. The emblem medallion at the left with the name in vanilla's header font, the house's lore line under it, and the Livery stripe. A pencil (`framed_customize_button`) opens the designer. On the right, the Standing badge and our rank among all Exchanges, and the pediment figure small.
2. **Trust bar.** Full width, as in 2.2. Vanilla's cohesion bar overlay and band dividers, our four band names under it.
3. **Charter and Specialities.** The Charter medallion on the left (`round_frame_dec`, 120 px). The Renown ring in the middle (`round_progress_default` in `powerbloc_progressbar_frame.dds`) with the banked count and the Call on Our Name button under it. The four Speciality plaques in a row to the right, with tier frames and upgrade arrows.
4. **The Board.** A row of up to five tiles on `entry_bg_fancy`, tinted with the Livery colour.
5. **Hall and Instrument.** Two boxes side by side. The Hall's five-step track with its Raise button on the left; the instrument in the prestige-good frame on the right.
6. **Seat line.** The seat's state, its Financial District levels, and the Move button (today's list of five states).

The Paths to Renown table, the charter cards and the speciality arrows leave the designer page and live here, because they are play, not decoration.

### 3.2 The designer window

A `default_popup` in the shape of vanilla's power bloc customisation window, opened by the pencil.

- **Left third, the preview.** The banner exactly as it will look, the emblem large, and the pediment figure in 3D under it.
- **Right two thirds, the options**, each a row in vanilla's `customization_option` style (previous and next arrows, a grid on click):
  - the name's form, the name's place, and the die;
  - the emblem's charge (grid with tabs: houses, nations, regions, symbols), and its ring;
  - the first and second Livery colours, as two rows of 16 swatches;
  - the pediment figure.
- **Bottom.** "Take up the heritage of ..." when the seat is in a house's state, and "Restore the default". Choices apply as they are clicked; there is no confirm step, because a scripted GUI writes at once.

---

## 4. Keep, rework or cut (REVIEW.md items)

| Item | Verdict | Note |
|---|---|---|
| 1.1, 1.3 | Keep | Houses and lore lines become the heritage presets. |
| 1.2 | Rework | The city name becomes the default of the two-part name. |
| 1.4, 4.3 | Rework | A seat change offers the house's heritage; it no longer overwrites. |
| 1.5, 1.7 | Keep | Historical instruments become the named versions of the eight types. |
| 1.6 | Rework | Effects stay but are suspended below Respected Trust. |
| 1.8 | Cut | Every Exchange can hold an instrument. |
| 1.9 | Rework | Prestige-good frame; effects written beside it. |
| 2.1 to 2.4 | Keep | All 103 paintings become the charge layer. |
| 2.5 | Rework | The emblem sits on the banner beside the Hall's painting. |
| 3.1 | Rework | The designer becomes a popup, not a page. |
| 3.2 | Rework | Name in two parts. |
| 3.3 | Keep | Gains tabs; joins the ring and colours. |
| 3.4, 3.5 | Rework | Move to the main panel; charters become five; specialities gain levels. |
| 3.6 | Keep | Still cosmetic, except the ring's metal. |
| 4.1, 4.2, 4.4 | Keep | Moving now also drops the Hall a level. |
| 5.1 | Rework | Board slots come from the Hall, not Standing. |
| 5.2 to 5.5 | Keep | 5.4 gains the Renown tie. |
| 5.6 | Rework | Small icons become Board tiles. |
| 5.7 | Keep | AI quoting; add a check on Trust at stake. |
| 6, 7 | Keep | The Exchanges tab emblem uses the layered medallion and the Livery stripe. |
| 8, 9 | Outside this plan | 8.6 (loan repaid) also fills the Renown ring. |
| 10.2, 10.3 | Fix in step 1 | Both are needed before the new name parts. |

From the earlier proposal: the five identities stay with one renamed (Futures Pit clashed with the Speciality of that name; it is now Curb Market). Renown stays and gains Call on Our Name. Levels stay but scale costs as well as gains. The five-level building stays but gives Board slots and no direct speculation bonus. Unique paths and the header painting move to optional.

---

## 5. Draft numbers, art, AI and build order

### 5.1 Numbers (draft, none approved; each is listed old to new where one exists)

**Trust resting point.** Today there is none. New: start at 40, then add or take away as follows.

| Cause | Draft |
|---|---|
| Credit stance (today +2, +1.5, +1, 0, -1 Trust a month) | Strict +25, Cautious +15, Sound +5, Lax -10, Reckless -25 on the resting point |
| Leverage | -4 for each point above 6, with no floor |
| Bad Debts | -3 for each point, with no floor |
| Banking reforms | +6 each |
| Hall | +4 for each level above the first |
| Gold pledge held | +10 |
| Years since the last panic | +1 a year, to +15 |
| Charter | Bankers' Exchange makes Bad Debts -4.5 a point; Curb Market makes leverage -6 a point |

Trust moves toward the resting point by 1 a month. Shocks are unchanged (correction +2, collapse -6, panic -18; one and a half times for a quoted good, twice for a Merchants' Bourse).

**Renown.** The ring holds 100. Each month it gains 1 plus 1 for each Standing step, times 0.5, 0.75, 1 or 1.25 by Trust band. A quoted good's boom ending in a correction gives +15; a collapse takes 20; a panic passed with no Bad Debts gives +10; a repaid foreign loan gives +10. The bank holds 3. The aim is about one Renown every three to four years in mid game.

**Costs.** Speciality, old: a share of Trust and a 5-year lock; new: 1 Renown to take, 1 to raise, 1 to swap with a 1-year lock on the slot. Charter, old: a quarter of Trust and a 10-year lock; new: the same plus 2 Renown. Call on Our Name: 1 Renown, 5-year cooldown, halves the event's Trust loss, +10 Market Confidence.

**Speciality levels.** Hook effects at 0.5, 1 and 1.5 times today's values for levels I, II and III, costs included. Each level adds 10% to our score in that Speciality's yearly contest.

**Hall.**

| Level | Needs | Cost | Gives |
|---|---|---|---|
| Coffee House | nothing | free | 0 Board slots |
| Exchange Hall | 2 Financial District levels in the seat | 8 weeks of income | 1 slot |
| Bourse | 5 levels, National Standing | 12 weeks | 2 slots |
| Grand Bourse | 10 levels, International Standing | 16 weeks | 3 slots |
| Palace of Commerce | 20 levels, World Centre | 20 weeks | 4 slots |

Each level takes 12 months to build. Old: Board slots were 0 to 3 by Standing. New: 0 to 4 by Hall, plus 1 for a Merchants' Bourse.

**Instruments.** Old: houses only, +10 prestige and two hooks, always on. New: everyone; the eight types give +5 prestige and two hooks at 0.75 of the house values, named house versions keep today's values; all are suspended below Respected.

The tuner needs the resting point, Renown income and Board slots by Hall before any of this is tuned.

### 5.2 Art

Painted, to be matched beside vanilla:

| Asset | Count | Vanilla to match | Core or optional |
|---|---|---|---|
| Charter icons | 5 | `central_identity_pillars_icons` | Core |
| Charter banner paintings (wide) | 5 | `power_blocs/backgrounds` | Core |
| Hall paintings | 5 | `illustrations/institutions` | Core |
| Renown icon | 1 | `generic_icons/mandate.dds` | Core |
| Instrument type icons | 8 | `goods_icons/prestige_goods` | Core |
| Emblem rings (plain, rope, laurel, toothed), painted in grey and tinted to the three metals | 4 | `round_frame_dec.dds` | Core |
| Unique Speciality icons | 5 | `principles_icons` | Optional |
| Monument building icon | 1 | `building_icons` | Optional |

The core is 28 paintings and the optional part 6 more, 34 in all. Made without painting: the ground disc, the 16 swatches, the Trust marker and the Board tile (flat shapes from the icon generator). Reused from vanilla with no new art: tier frames, upgrade arrow, lock and plus, the ring frame, the cohesion bar overlay, the prestige-good frame and ribbon, the fade masks and the eight statue models. Kept from today: 103 emblems, 10 Speciality icons, the trading-floor painting (which becomes the Bourse-level Hall painting, so only 4 Hall paintings may be needed).

### 5.3 AI

The AI uses the same variables and scripted effects as the player, called from the existing yearly and monthly pulses.

- **Charter.** Picked once, when the Exchange is founded, from weights on its economy (trade share, investment pool, companies, leverage, imports). It changes only if a different Charter outscores the current one by half and it has 2 Renown.
- **Renown.** It keeps 1 in the bank whenever its leverage is above the safe line or a quoted good is Eager or hotter; otherwise it spends at once, first to fill an empty slot, then to raise a signature Speciality, then any other.
- **Call on Our Name.** Used in a panic if it has Renown and the cooldown is clear.
- **Specialities.** Today's choice logic (crowding and switching weights), with signature ones weighted up and the barred one excluded.
- **Hall.** Raised as soon as the needs are met and the cost is under a quarter of its reserves.
- **Board.** Today's yearly quoting, plus one rule: it does not add a quote while Trust at stake is more than a third of its Trust.
- **Instrument.** The house's if it has one, else the first type whose condition it meets.
- **Livery.** Never chosen. The AI shows its house's heritage, else its nation's emblem with two colours taken from a fixed table by culture group, the figure by Charter.

### 5.4 Build order

Each step can go to beta on its own. Steps 1 to 4 are the core; without them the feature is not the one asked for.

1. **Panel shell and fixes.** New panel layout with today's data in it (banner, Board tiles, Charter medallion with the three existing charters, Speciality row). Fix the name in toasts and the GUI warning. No new numbers, no new art.
2. **Trust resting point.** The script value, the drift, the bar with marker and at-stake part. Refit the tuner. This is the largest balance change and should land alone.
3. **Renown and levels.** The ring, the bank, levels I to III, the new costs, Call on Our Name, AI spending. 1 painting.
4. **Five Charters.** The two new Charters, signature and barred Specialities, the picker window. 10 paintings.
5. **The Hall.** Levels, costs, Board slots moved to the Hall, banner painting by level. 4 or 5 paintings.
6. **Designer popup and Livery.** Two-part name, layered emblem, colours, heritage button. 4 paintings.
7. **Instruments for all.** 8 paintings.
8. **Optional.** The pediment figure, then unique Specialities, then the monument.

---

## 6. Risks and open questions for the owner

1. **Trust becomes a drifting meter.** This is the heart of the plan and also its biggest balance change: the monthly Trust from credit stance is replaced by a resting point. It means a tuner refit and new target charts. Is that acceptable, or should Trust keep today's rules and only gain the marker and at-stake display?
2. **Board slots move from Standing to the Hall.** A Provincial Exchange could then quote a good if it pays for an Exchange Hall. Is that wanted, or should Standing still gate quoting?
3. **The emblem layers depend on the existing paintings.** If the 103 emblems were painted as finished medallions with their own background and rim, they will not sit on a tinted ground and inside a ring without repainting or trimming. This needs a look at the files before step 6; the fallback is to keep each painting whole and tint only an outer ring and the stripe.
4. **Pediment figure and monument reuse vanilla 3D.** The figure needs the power bloc statue files to load for a player without that DLC, and the monument needs a borrowed mesh. Neither is checked. Are they worth a spike, or should both be dropped in favour of the five Hall paintings?
5. **Five Charters or four.** Curb Market and Free Port Exchange are new mechanics and 4 paintings. If the owner prefers a smaller first release, step 4 can ship with Curb Market only.
