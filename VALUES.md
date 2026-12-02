# Every value in the mod

Written by `tools/inventory.py report`; don't edit it. Each value was changed on its own, the mod rebuilt and compared, and the simulator rerun. **Simulated**: the simulator's results change with it. **Game only**: it changes the game's rules, and no simulator run changed. **Display**: only texts, the interface or messages use it. **In the mod's settings file**: a player can change it in common/script_values/00_spec_config.txt (tools/config_file.py); the others only here, in the generators.

| | Values |
|---|---|
| game only | 319 |
| simulated | 263 |
| display | 125 |
| no effect | 29 |
| guarded | 3 |

## set inside a function

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `AI_LOOSE` | 35 | Market Confidence below which an AI may encourage calm goods, before its temperament | spec_ai_loose_at | game only | yes |
| `EXCH_RIVAL_FLIGHT` | 1.5 | Multiplier on capital flight from a rival Exchange's country | spec_capital_flight | game only | yes |

## bluechips

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `BC_CAP` | 8 | Blue Chips that count toward their effects | spec_bc_counted, spec_rv_bc_me | game only | yes |
| `BC_SHELTER` | 0.04 | Share of confidence losses to collapses and foreign panics that each Blue Chip absorbs | spec_bc_shelter | game only | yes |
| `BC_DIVIDEND` | 0.5 | Exchange trust a year from each Blue Chip | spec_rank_centres | game only | yes |
| `BC_FALL_TRUST` | 2 | Trust lost when a company loses Blue Chip status | spec_update_companies | game only | yes |
| `BC_FALL_CONF` | 3 | confidence lost then | spec_update_companies | game only |  |
| `BC_BELL_TRUST` | 2 | Trust from ringing the bell for a new Blue Chip | spec_bluechip.1 | game only | yes |
| `BC_SHARES` | 2 | Months of pool income raised by issuing new shares | spec_bc_shares | game only | yes |
| `BC_FRAGILE` | 5 |  | spec_bluechip.1 | game only |  |
| `BC_PROP_GDP` | 0.003 | Cost of propping up a Blue Chip, share of GDP | spec_bc_prop_cost | game only | yes |
| `BC_PROP_MONTHS` | 12 |  | spec_bluechip.2 | game only |  |
| `BC_COTY_TRUST` | 3 | Trust from Company of the Year | spec_rank_centres | game only | yes |
| `BC_COTY_PRESTIGE` | 0.05 |  | spec_coty | game only |  |
| `BC_INDEX` | [['state_capitalists_investment_pool_contribution_add', 0.00 | beta.12 second pass (the user: still lacklustre): the Blue Chip Index, a country modifier per blue chip counted, and each one counted moves every Exchange contest's bar PULL our way (rivals.spec_rv_ro | spec_bc_index | game only |  |
| `BC_PULL` | 0.03 | How far each Blue Chip moves every Exchange contest our way | spec_rv_bc_it, spec_rv_bc_me | game only | yes |
| `bluechips.PULL_MONTH` | 0.025 | in a contest's points (0 to 100) a month, over its 60 (rivals.STEP) |  | display |  |
| `BC_RATTLE_DAYS` | 365 | Days a Blue Chip stays fragile after a Bear Raid lands | spec_rv_raided | game only | yes |
| `bluechips.CALM` | 120 | centres.CALM, trust's ceiling; checked in __main__ | spec_bluechip.1, spec_rank_centres | game only |  |
| `bluechips.LOG` | False | generate.py --log: a SPECTR line for every trust change, any country | spec_bluechip.1, spec_charter_to_1, spec_charter_to_2, spec_charter_to_3 and 9 more | game only |  |

## calc

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `calc.SHOWN_FROM` | 0.05 | a line shows from this size either way (it reads 0.1 at one decimal) |  | display |  |

## centres

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `centres.PLACES` | 5 |  | spec_centre_mult, spec_exch_limit, spec_rank_centres | simulated |  |
| `CENTRE_MONTHS` | 6 | Months of investment pool income that count as an Exchange's own capital | spec_xs_own, spec_xs_reach | game only | yes |
| `CENTRE_CALM` | 120 | Full Exchange trust. The game counts trust from 0 to this | spec_centre_calm_mult, spec_exch_mood, spec_exch_recover, spec_monthly and 4 more | simulated |  |
| `CENTRE_STEP` | 0.02 | prestige for each place from the bottom: 5 steps for the first. It also cut loan interest by as much until 1.2, which with vanilla's -50% for Great Powers and the mod's other cuts took loans past -100 | spec_financial_centre | game only |  |
| `centres.ROW_H` | 40 | vanilla's ranked country rows (map_list_panel_item; was 35) |  | display |  |
| `EXCHANGE_ON` | 1 | centres.ON; its text is in centres.loc | REPLACE:interest_tier_engaged, REPLACE:interest_tier_hegemonic, REPLACE:interest_tier_influential, REPLACE:interest_tier_pervasive and 423 more | simulated |  |
| `EXCH_NATIONAL` | 15 | Score, as a percent of the top three's, needed for National Standing | spec_rank_centres | game only |  |
| `EXCH_HOLD` | 2 | a National market keeps its Standing until this far under the line | spec_rank_centres | game only |  |
| `EXCH_HYPE` | {1: 1.05, 2: 1.1, 3: 1.15} | Investor reaction to prices, by Standing (1 National to 3 World Centre) | spec_exch_hype | game only | yes |
| `EXCH_FLIGHT` | {1: 1, 2: 2, 3: 2} | Capital flight received, by Standing (1 National to 3 World Centre) | spec_exch_flight | game only | yes |
| `EXCH_PRESTIGE` | 0.02 | above Provincial and unlisted: the listed places have their own modifier | spec_exch_national | game only |  |
| `centres.MAIN_SHARE` | 0.01 | a good with this share of the market's trade: its boom's end moves trust and gets a toast (generate.TOAST_SHARE) | spec_monthly | simulated |  |
| `EXCH_TRUST_END` | {1: 2, 2: -6, 3: -18} | Trust gained or lost when a boom ends (1 Correction, 2 Bust, 3 Collapse) | spec_monthly | simulated |  |
| `EXCH_KNOWN_HYPE` | 1.1 | Commodity Exchange charter: multiplier on booms | spec_exch_hype | game only | yes |
| `EXCH_KNOWN_LOSS` | 0.75 | Deposit Banks charter: share of each loss of trust taken | spec_exch_loss | game only | yes |
| `EXCH_KNOWN_CREDIT` | 1.1 | Stock Exchange charter: multiplier on bank lending | spec_exch_credit | game only | yes |
| `EXCH_WORLD_PLACES` | 3 | Places at the top that make a World Centre | spec_rank_centres | game only | yes |
| `EXCH_WORLD_FX` | [['country_influence_mult', 0.1]] | was also -5% loan interest | spec_exch_world | game only |  |
| `EXCH_WORLD_SHELTER` | 0.7 | Share of a foreign panic's loss that a World Centre takes | spec_world_shelter | game only | yes |
| `EXCH_BRAKE_ON` | 1 | Phase 1 (plan_levers.md): the score leaves out Outstanding Credit, and a place adds to the credit limit | spec_credit_limit, spec_exch_limit, spec_pb_base_limit | game only |  |
| `centres.BRAKE` | 1 | Phase 1 (plan_levers.md): the score leaves out Outstanding Credit, and a place adds to the credit limit | spec_credit_limit, spec_exch_limit, spec_pb_base_limit | game only |  |
| `EXCH_LIMIT_STEP` | 1 | Months of Lending Limit for each place from the bottom of the top five (first place gets five times this) | spec_exch_limit | simulated | yes |
| `EXCH_CAP_PER` | 1000 | Pounds of six months' pool income in one unit of capital | spec_xs_own, spec_xs_reach | game only | yes |
| `EXCH_SIZE_X` | 10 | Score for each unit of the root of capital | spec_rank_centres | game only | yes |
| `EXCH_SIZE_ROOT` | 4 | 2: the square root of capital; 4: its fourth root (beta.12), so the largest pool (Britain's, ~9x France's by 1855) leads by under 2x on capital alone instead of 3x | spec_rank_centres | game only |  |
| `EXCH_SMOOTH` | 0.1 | Share of the gap to this month's pool income that its average closes each month | spec_rank_centres | game only | yes |
| `EXCH_REACH` | 0.25 | Share of smaller tied countries' capital our Exchange draws on | spec_xs_reach | game only | yes |
| `EXCH_WEALTH` | [0.75, 1.5] | Least and most the wealth-per-head multiplier can be | spec_rank_centres | game only | yes |
| `EXCH_FD_CAP` | 50 | Financial District levels that count toward the score | spec_xs_fdm | game only | yes |
| `EXCH_FD_STEP` | 0.01 | Score for each Financial District level, as a share | spec_xs_fdm | game only | yes |
| `EXCH_CO_CAP` | 10 | Companies headquartered here that count toward the score | spec_xs_com | game only | yes |
| `EXCH_CO_STEP` | 0.03 | Score for each company headquartered here, as a share | spec_xs_com | game only | yes |
| `EXCH_RANK` | {'great_power': 1.15, 'major_power': 1.05} | Score multiplier by country rank | spec_xs_rank | game only | yes |
| `EXCH_REG_NATIONAL` | 35 | Score, as a percent of the region's leader's, that also gives National Standing | spec_rank_centres | game only |  |
| `EXCH_REG_HOLD` | 5 | and how far under that it keeps it | spec_rank_centres | game only |  |
| `centres.SQ_STEPS` | 10 | Newton's steps for a square root: there is none in script | spec_rank_centres | game only |  |
| `EXCH_TECHS` | {'banking': 0.05, 'stock_exchange': 0.05, 'central_banking': | Score for each finance technology, as a share | spec_xs_tech | game only | yes |
| `EXCH_ECON` | {'laissez_faire': 1.15, 'interventionism': 1.05, 'agrarianis | Score multiplier by Economic System | spec_xs_econ | game only | yes |
| `EXCH_PLEDGE_ON` | 1 |  | spec_can_pledge, spec_can_pledge_leave, spec_exch_clear, spec_exch_flight and 12 more | game only |  |
| `centres.PLEDGE_ON` | 1 |  | spec_can_pledge, spec_can_pledge_leave, spec_exch_clear, spec_exch_flight and 12 more | game only |  |
| `EXCH_PLEDGE_PANIC` | 0.5 | Share of a panic's usual trust loss while pledged | spec_exch_panic_cut | simulated | yes |
| `EXCH_PANIC_CUT` | (0.2, 0.3) | Share of trust a panic takes at its start: with no leverage, then what the ruin line adds | spec_exch_panic_cut | simulated | yes |
| `centres.PANIC_CUT` | (0.2, 0.3) | a panic's trust loss at its start: PANIC_CUT[0] at no leverage, up to PANIC_CUT[0] + PANIC_CUT[1] at the ruin line | spec_exch_panic_cut | simulated |  |
| `centres.CAUGHT_CUT` | 0.5 | share of that a panic caught from abroad (spec_caught) costs | spec_exch_panic_cut | game only |  |
| `centres.PANIC_OVER_CUT` | 0.5 | share of the trust left a panic takes as it ends, if it ran its full course unrescued (PANIC_OVER) | spec_end_panic | simulated |  |
| `centres.TRUST_MONTH` | 1.2 | one point of the 0-100 trust the bar shows (was a flat 1, 0.83 points) | spec_rank_centres | simulated |  |
| `TRUST_CAUTIOUS` | 1.5 | each by name, for the tuner's parity check | spec_rank_centres | simulated |  |
| `TRUST_LAX` | 0 | each by name, for the tuner's parity check |  | display |  |
| `TRUST_RECKLESS` | 0 | Trust gained or lost each calm month under Reckless Lending Standards | spec_rank_centres | simulated |  |
| `TRUST_SOUND` | 1 | each by name, for the tuner's parity check | spec_rank_centres | simulated |  |
| `TRUST_STRICT` | 2 | each by name, for the tuner's parity check | spec_rank_centres | simulated |  |
| `centres.TRUST_BY_LAX` | (2, 1.5, 1, 0, 0) | each by name, for the tuner's parity check | spec_rank_centres | simulated |  |
| `EXCH_PLEDGE_FLIGHT` | 1.5 | Multiplier on capital flight received while pledged | spec_exch_flight | game only | yes |
| `EXCH_PLEDGE_COST` | 0.75 | Share of a rescue's usual cost paid while pledged | spec_pledge_cost | simulated | yes |
| `EXCH_PLEDGE_NOTICE` | 24 | Months of notice to withdraw a rescue pledge | spec_pledge_withdraw | simulated | yes |
| `EXCH_PLEDGE_DEBT` | 0.5 | Most debt, as a share of the credit limit, that allows a rescue pledge | spec_can_pledge | game only | yes |
| `EXCH_PLEDGE_BREAK` | {'conf': 15, 'legit': 10} | a default breaks it: confidence, legitimacy (5 years) | spec_pledge_broken, spec_rank_centres | game only |  |
| `centres.PLEDGE_BROKEN_MONTHS` | 60 | the Broken Pledge modifier's months | spec_rank_centres | game only |  |
| `AI_PLEDGE_DEBT` | 0.3 | Share of its credit limit owed, below which an AI makes a rescue pledge | spec_rank_centres | game only | yes |
| `AI_PLEDGE_LEAVE` | 0.4 | Share of its credit limit owed, above which an AI gives notice on the pledge | spec_rank_centres | game only | yes |
| `AI_PLEDGE_CHANCE` | 100 |  | spec_rank_centres | simulated |  |
| `centres.PLEDGE_LOG` | False | generate.py --log: a SPECPL line when the AI makes or leaves it, and at a pledged panic's start | spec_rank_centres, spec_start_panic | game only |  |
| `EXCH_EARN_ON` | 1 | Phase 4: what the Exchange is known for is earned once a year by building, not chosen in spec_exchange.1 | REPLACE:interest_tier_engaged, REPLACE:interest_tier_hegemonic, REPLACE:interest_tier_influential, REPLACE:interest_tier_pervasive and 366 more | game only |  |
| `centres.EARN` | 1 | Phase 4: what the Exchange is known for is earned once a year by building, not chosen in spec_exchange.1 | REPLACE:interest_tier_engaged, REPLACE:interest_tier_hegemonic, REPLACE:interest_tier_influential, REPLACE:interest_tier_pervasive and 366 more | game only |  |
| `EXCH_EARN_TC` | 20 | Commodity Exchange: Trade Center levels needed | spec_earn_tc | game only | yes |
| `EXCH_EARN_SOUND` | 120 | Deposit Banks: quiet months under sound Lending Standards needed | spec_earn_snd | game only | yes |
| `EXCH_EARN_CO` | 4 | Share Market: prosperous companies needed | spec_earn_co | game only | yes |
| `EXCH_EARN_PROSPER` | 50 | Share Market: prosperity a company needs to count | spec_log_kco | game only | yes |
| `EXCH_CO_STRENGTH` | 20 | Company prosperity worth one point of Company Strength | spec_log_kstr | game only | yes |
| `EXCH_LINKS_ON` | 1 |  | spec_conf_recover, spec_exch_lean, spec_exch_mood, spec_exch_recover and 3 more | simulated |  |
| `centres.LINKS` | 1 |  | spec_conf_recover, spec_exch_lean, spec_exch_mood, spec_exch_recover and 3 more | simulated |  |
| `EXCH_LINK_MOOD` | 1 | Market Mood swings: x1.5 with no trust to x0.5 at full trust | spec_exch_mood | simulated |  |
| `EXCH_LINK_RECOVER` | 1 | How much trust changes the drift of confidence back to rest. 0 turns it off | spec_exch_recover | simulated |  |
| `EXCH_LINK_CRUNCH` | 1 | Exchange trust lost each month under Bad Debts | spec_rank_centres | simulated |  |
| `centres.CRUNCH` | 1 | Bad Debts are leverage.py's | spec_rank_centres | simulated |  |
| `EXCH_LINK_PROSPER` | 0.2 | Market Mood a month for each Share Market point past its mark | spec_exch_lean | game only | yes |
| `EXCH_LINK_IND` | 0 | Industrialists' political strength per Standing (Q2: ships at 0) | spec_exch_clear, spec_pledge_broken, spec_rank_centres | game only |  |
| `EXCH_NAMES_ON` | 1 | The charter and the names (plan step 5/6): the state grants the Exchange a charter (var:spec_exch_known, the AI's is still earned by _earn); once a year the world's three leaders in each field may tak | REPLACE:interest_tier_engaged, REPLACE:interest_tier_hegemonic, REPLACE:interest_tier_influential, REPLACE:interest_tier_pervasive and 364 more | game only |  |
| `centres.NAMES_ON` | 1 | The charter and the names (plan step 5/6): the state grants the Exchange a charter (var:spec_exch_known, the AI's is still earned by _earn); once a year the world's three leaders in each field may tak | REPLACE:interest_tier_engaged, REPLACE:interest_tier_hegemonic, REPLACE:interest_tier_influential, REPLACE:interest_tier_pervasive and 364 more | game only |  |
| `EXCH_CHARTER_COST` | 0.25 | share of trust a change of charter costs (the first is free; 2026-11-22: 0.5 -> 0.25) | spec_charter_to_1, spec_charter_to_2, spec_charter_to_3 | game only |  |
| `EXCH_CHARTER_LOCK` | 10 | years before the charter can change again | spec_charter_to_1, spec_charter_to_2, spec_charter_to_3 | game only |  |
| `centres.NAMES` | [('price', 'Price Setter', 1), ('harbour', 'Safe Harbor', 2) | key, title, the charter it needs (0: any); the hand-out prefers them in this order |  | guarded |  |
| `EXCH_NAME_FX` | {'price': {'press': 1.35, 'hype': 1.15, 'loss': 1.2}, 'futur | beta.12: each path a trade-off: at least one cost against its gains feared and watched; a slip costs it dearly hedged: softer busts, slower booms, less lent safe, and its banks cautious rich, tied to  | spec_exch_credit, spec_exch_flight, spec_exch_hype, spec_exch_loss and 12 more | game only |  |
| `centres.NAME_FX` | {'price': {'press': 1.35, 'hype': 1.15, 'loss': 1.2}, 'futur | beta.12: each path a trade-off: at least one cost against its gains feared and watched; a slip costs it dearly hedged: softer busts, slower booms, less lent safe, and its banks cautious rich, tied to  | spec_exch_credit, spec_exch_flight, spec_exch_hype, spec_exch_loss and 12 more | game only |  |
| `EXCH_PURSUE_COST` | 0.9 | the state may pursue names (var:spec_pu_<key>, its place in the order chosen), one more than its Exchange's Standing; each is held PURSUE_LOCK years once chosen, and builds up over PURSUE_MONTHS (var: | spec_name_companies, spec_name_door, spec_name_floor, spec_name_futures and 6 more | game only |  |
| `centres.TIE_EDGE` | 0.001 | spec_rank_<key>: per place held, far under any real difference in a tally, so it only breaks ties (3 decimals: the engine's limit) | spec_rank_companies, spec_rank_door, spec_rank_floor, spec_rank_futures and 6 more | game only |  |
| `centres.AI_CROWD` | 0.25 | the AI's choice of speciality: its measure / (1 + this x Exchanges already pursuing the path), so they spread | spec_rank_centres | game only |  |
| `centres.AI_SWITCH` | 2 | yearly, an AI with every slot full swaps its weakest unlocked speciality for a path measuring this many times better | spec_rank_centres | game only |  |
| `EXCH_PURSUE_MONTHS` | 12 |  | spec_rank_centres | game only |  |
| `EXCH_PURSUE_LOCK` | 5 | years a pursuit is held once chosen | spec_pursue_to_companies, spec_pursue_to_door, spec_pursue_to_floor, spec_pursue_to_futures and 6 more | game only |  |
| `centres.PURSUE_BASE` | 1 | specialities at Provincial Standing, one more per Standing above (spec_pursue_slots) | spec_pursue_slots | game only |  |
| `centres.PURSUE_TOP` | 4 | as a World Centre |  | display |  |
| `EXCH_PURSUE_FX` | {'floor': [['state_trade_capacity_mult', 0.03], ['building_t | [grows with our place, first place only, *costs]. beta.12: each path themed to what it is won by; every path carries a cost, and its costs grow with the place too (COST_SCALE), so leading a path stirs | spec_pursue_companies_0, spec_pursue_companies_1, spec_pursue_companies_2, spec_pursue_companies_3 and 36 more | game only |  |
| `centres.PURSUE_FX` | {'floor': [['state_trade_capacity_mult', 0.03], ['building_t | [grows with our place, first place only, *costs]. beta.12: each path themed to what it is won by; every path carries a cost, and its costs grow with the place too (COST_SCALE), so leading a path stirs | spec_pursue_companies_0, spec_pursue_companies_1, spec_pursue_companies_2, spec_pursue_companies_3 and 36 more | game only |  |
| `CENTRE_TRUST_FX` | [[['country_loan_interest_rate_mult', 0.1]], [['country_loan | Trusted was also -5% loan interest until 1.2 | spec_trust_0, spec_trust_1, spec_trust_3 | game only |  |
| `TRUST_ALLOC_STEP` | 0 | added on top, each 0 by default so the released effects stand: private construction allocation by level (-2, -1, +1, +2 steps), the Industrialists' approval when Distrusted, prestige at Trusted. Trust | spec_exch_clear, spec_rank_centres, spec_trust_0, spec_trust_1 and 1 more | simulated |  |
| `TRUST_IND_DISTRUST` | 0 | added on top, each 0 by default so the released effects stand: private construction allocation by level (-2, -1, +1, +2 steps), the Industrialists' approval when Distrusted, prestige at Trusted. Trust | spec_trust_0 | game only |  |
| `TRUST_PRESTIGE` | 0.05 |  | spec_trust_3 | game only |  |
| `centres.CHARTER_ROOM` | 3 | places each charter path hands out: the AI spreads its charters to fill them | spec_rank_centres | game only |  |
| `EXCH_COST_SCALE` | [1, 1, 1.5, 2] | a path's costs by place: unranked, 3rd, 2nd, 1st. 1.25 for third rounded to uneven steps (2/3/3/4, 4/5/6/8) | spec_pursue_door_0, spec_pursue_door_1, spec_pursue_door_2, spec_pursue_door_3 and 14 more | game only |  |
| `centres.APPROVAL_COST` | [1, 1, 1, 2] | approval in whole points: -1, -1, -1, -2 for a -1 cost | spec_pursue_companies_0, spec_pursue_companies_1, spec_pursue_companies_2, spec_pursue_companies_3 and 16 more | game only |  |
| `centres.FX_WORDS` | {'hype': ('Investor Reaction', 0), 'flight': ('[concept_spec | levers in the rest of the mod (NX_HOOKS) |  | display |  |
| `centres.FX_COLUMN` | {'hype': ('Investor Reaction', 0), 'flight': ('Capital fligh |  |  | display |  |
| `EXCH_RIVAL_ON` | 1 | Rival exchanges (rivals.py, design_rivals.md): named rivals each Exchange chooses, separate from vanilla rivalries | REPLACE:interest_tier_engaged, REPLACE:interest_tier_hegemonic, REPLACE:interest_tier_influential, REPLACE:interest_tier_pervasive and 156 more | game only |  |
| `centres.RIVAL_ON` | 1 | Rival exchanges (rivals.py, design_rivals.md): named rivals each Exchange chooses, separate from vanilla rivalries | REPLACE:interest_tier_engaged, REPLACE:interest_tier_hegemonic, REPLACE:interest_tier_influential, REPLACE:interest_tier_pervasive and 156 more | game only |  |
| `EXCH_SEAT_MARGIN` | 2 | Extra Financial District levels another state needs to take the Exchange's seat | spec_rank_centres | game only | yes |
| `centres.BUTTONS` | 1 | the Exchange's buttons: triggers and scripted guis | spec_can_charter_1, spec_can_charter_2, spec_can_charter_3, spec_can_pledge and 86 more | game only |  |
| `centres.SHOWN` | 40 | ponytail: rows for 40 National markets; more go unlisted, raise if a game reaches it | spec_rank_centres | game only |  |
| `centres.HEADS` | [(0, 40, 'gfx/interface/buttons/sort_button_icons/sort_icon_ | the place numbers' own head |  | display |  |
| `centres.ROW_TINT` | 0.3 | a row's wash in its Standing's colour, a step under the tier band's 0.45: rows are vanilla's opaque default_button now, and 0.18 read muddy over it (2026-11-19) |  | display |  |
| `centres.TIER_GAP` | 10 |  |  | display |  |
| `centres.CARDS` | [(1, 'building_icons/building_trade_center'), (2, 'invention |  |  | display |  |

## charts

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `charts.LEV_PAD` | 8 | room above the chart for its top figure, which sits half above its line |  | display |  |
| `charts.LEV_H` | 130 | Leverage History is taller than the other charts: its scale runs to 13 months |  | display |  |
| `charts.CHART_MIN` | 0.001 | boom lending spreads thinly: 4% of loans in booms can be under 1% in every good, so the pie keeps slices of 0.1% | spec_monthly | game only |  |
| `charts.TOP_N` | 4 | Largest individual loans, followed by Other goods if a balance remains. | spec_monthly | game only |  |
| `charts.CUTS` | [1.5, 2.5, 3.5, 4.5, 5.5] | as market_tab's SPEC_INTEREST |  | display |  |
| `charts.LIST_W` | 300 | the chart on the left, its list (TOP_N rows and Other goods) on the right |  | display |  |
| `charts.PIE` | 150 | the chart on the left, its list (TOP_N rows and Other goods) on the right |  | display |  |
| `charts.ROW_H` | 24 | the chart on the left, its list (TOP_N rows and Other goods) on the right |  | display |  |
| `charts.PANIC_W` | 56 | Leverage History's panic thresholds, right of the columns |  | display |  |
| `charts.AXIS_W` | 26 | Leverage History's month figures, left of the columns |  | display |  |

## companies

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `INTEREST_THROUGHPUT` | {1: -10, 2: -5, 3: 0, 4: 2, 5: 4, 6: 6} | Throughput percent for a good's producers, by interest level (1 Fleeing to 6 Feverish) | spec_investor_<good>_1, spec_investor_<good>_2, spec_investor_<good>_4, spec_investor_<good>_5 and 3 more | game only |  |
| `COMPANY_BUST` | -0.1 | after a good's boom collapses, for BUST_DAYS | spec_bp_<good> | game only |  |
| `BLUE_PROSPER` | 70 | Prosperity a company needs to become a Blue Chip | spec_update_companies | game only | yes |
| `BLUE_MONTHS` | 12 | Months above the line that earn Blue Chip status | spec_update_companies | game only | yes |
| `BLUE_LOSE` | 3 | Months below the line that lose Blue Chip status | spec_update_companies | game only | yes |
| `BLUE_BONUS` | 2 | Company Strength each Blue Chip adds | spec_log_kstr | game only | yes |
| `companies.BUST_DAYS` | 365 |  | spec_monthly | game only |  |
| `companies.UNWIND` | {3: (1, 365), 2: (0.5, 180), 1: (0.25, 90)} | severity of the boom's end (generate.UNWINDS) -> share of COMPANY_BUST, days | spec_company_tie_1, spec_company_tie_2, spec_monthly | game only |  |
| `companies.TIE_PER_TECH` | 0.25 | each tech multiplies both by this much more | INJECT:corporate_charters, INJECT:corporate_management, spec_company_tie | game only |  |
| `companies.PANIC_COMPANY` | -0.05 | company throughput bonus in a panic; vanilla's base is +0.1, a rescue halves this | spec_panic | game only |  |
| `companies.FD_MANIA` | 3 | Standard of Living of Financial District employees; a rescue halves the panic's | spec_conf_mania | game only |  |
| `companies.FD_PANIC` | -2 | Standard of Living of Financial District employees; a rescue halves the panic's | spec_panic | game only |  |
| `companies.FD_BANDS` | {'panic': -3, 'wary': -1, 'buoyant': 1, 'mania': 3} | by confidence band (2026-11-21: Shaken -3, Wary -1, Buoyant +1, Mania +3); a panic's FD_PANIC adds to Shaken's | spec_conf_buoyant, spec_conf_mania, spec_conf_panic, spec_conf_panic_held and 1 more | game only |  |
| `companies.BT_SLOTS` | 3 | the most goods one building type makes (automotive industry) |  | display |  |
| `companies.SWEEP` | 3 | months between building passes when no tier changed, for buildings built since | spec_update_companies | game only |  |

## company_section

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `company_section.LEVER` | 10 |  |  | display |  |
| `company_section.CHIP_ICON` | 34 |  |  | display |  |
| `company_section.CHIP_W` | 40 |  |  | display |  |
| `company_section.GAP` | 4 |  |  | display |  |
| `company_section.ROW_H` | 62 | the name, the prosperity line and its bar (2026-11-22: was 56) |  | display |  |
| `company_section.COLS` | {'name': (0, 270), 'strength': (270, 60), 'goods': (330, 210 | the table's columns (x, width): Company, Prosperity, Status, Goods; heads() draws their heads (2026-11-22: one table, as the Exchange rankings, in place of free-laid rows under rule headings) 2026-11- |  | display |  |
| `company_section.HEADS` | [(0, 270, 'SPEC_CO_COL_NAME', 'left', 'SPEC_CO_COL_NAME_TT') |  |  | display |  |

## credit_ai

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `credit_ai.IG_APPROVAL` | 2 | vanilla's strong law stance; under the opposite stance the same modifier applies at -1 | spec_loose_credit, spec_tight_credit | game only |  |
| `credit_ai.PREFS` | {'industrialists': 1, 'intelligentsia': -1} | interest group -> preferred stance | spec_ai_lean, spec_update_credit_igs | game only |  |
| `TEMPER_SHIFT` | 8 | Confidence points a Bold or Cautious AI moves its thresholds | spec_ai_lean | simulated | yes |
| `AI_MARGIN` | 10 | Confidence above the Panic Threshold at which an AI goes Tight | spec_monthly | simulated | yes |
| `AI_MARGIN_BACK` | 16 | Confidence above the Panic Threshold at which an AI leaves Tight. Keep it above spec_cfg_ai_margin | spec_monthly | simulated | yes |
| `AI_MARGIN_LOOSE` | 15 | Confidence above the Panic Threshold at which an AI may go Loose | spec_monthly | simulated | yes |
| `AI_LOOSE_ROOM` | 0.5 | Months of leverage below its limit at which an AI may go Loose | spec_ai_loose_lev | simulated | yes |
| `AI_MARGIN_FROM` | 4 | Months of leverage from which an AI watches that margin | spec_monthly | simulated | yes |
| `AI_MARGIN_LEAN` | 0.6 | How much an AI's temperament and interest groups move the margin it sees | spec_ai_margin | simulated | yes |
| `IG_SHIFT` | 4 | and each preferring interest group in government | spec_ai_lean | simulated |  |
| `RESCUE_CHANCE` | {-1: 15, 0: 30, 1: 50} | percent a month, once the panic has more than the rescue's months left | spec_ai_rescue_roll | simulated |  |
| `RESCUE_SCALE` | 1.0 | the three chances moved as one (tuning.scaled) | spec_ai_rescue_roll | game only |  |
| `credit_ai.RESCUE_CHANCE` | {-1: 15, 0: 30, 1: 50} |  | spec_ai_rescue_roll | game only |  |
| `TEMPER_TILT` | 0 | temperament weights: base, then additions by ruler trait, heir trait and economic system law. TEMPER_TILT moves base weight from Cautious to Bold (negative: the other way) | spec_ai_temper | simulated |  |
| `credit_ai.TEMPERS` | {-1: (30, [('ruler ?= { has_trait = cautious }', 30), ('heir |  | spec_ai_temper | simulated |  |

## cycle

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `CYCLE_ON` | 1 |  | spec_bb_agriculture, spec_bb_extraction, spec_bb_heavy_industry, spec_bb_infrastructure and 43 more | game only |  |
| `LAX_START` | 0.5 | Lending Standards at the start of a game, 0 Strict to 1 Reckless | spec_monthly | simulated | yes |
| `LAX_QUIET_YEARS` | 20 | years without a panic or a loss from strict to reckless | spec_monthly | simulated |  |
| `LAX_PER_CONF` | 0.0065 | lost per point of confidence a boom's ending costs | spec_monthly | simulated |  |
| `LAX_RESCUE` | 0 | gained when the government rescues the banks: 0 since 2026-11-24 (was 0.25). A crisis never leaves banks laxer than it found them: a rescue shrinks the lesson (LAX_PANIC_RESCUED), and Bad Debts sober  | spec_bailout, spec_do_suspend, spec_rescue | simulated |  |
| `LAX_PANIC` | 0.4 | the share of spec_lax lost when a panic ends without a rescue (was a flat 0.4) | spec_end_panic | simulated |  |
| `LAX_PANIC_RESCUED` | 0.5 | the part of that lesson rescued banks still learn (2026-11-24; was none) | spec_end_panic | simulated |  |
| `LAX_SOBER_YEARS` | 20 | while Bad Debts last, spec_lax falls 1 / this a year; twice that under Tight (2026-11-24; it held still) | spec_monthly | simulated |  |
| `cycle.SOBER_STEP` | 0.004166666666666667 |  | spec_monthly | simulated |  |
| `cycle.LAX_SCALE` | 2 | the drift is x LAX_SCALE x (1 - spec_lax), a boom's ending x LAX_SCALE x spec_lax: x1 at Sound (0.5) | spec_monthly | simulated |  |
| `LAX_CREDIT` | 0.35 | How far Lending Standards move the credit banks lend | spec_lax_credit | simulated | yes |
| `LAX_PULL` | 0.5 | How far Lending Standards move the share of credit lent into booms | spec_lax_pull | simulated | yes |
| `LAX_COST` | 0.5 | How far Lending Standards move the cost of a rescue | spec_lax_cost | simulated | yes |
| `LAX_RECALL` | 0.3 | How far Lending Standards move the credit a panic recalls | spec_lax_recall | simulated | yes |
| `LAX_BADSTOP` | 0.5 | How far Lending Standards move the Bad Debts that stop lending: 0.5 is half at Strict, half more at Reckless | spec_lax_badstop | simulated | yes |
| `cycle.LAX_CUTS` | [0.2, 0.4, 0.6, 0.8] |  | spec_exch_limit, spec_monthly, spec_rank_centres | simulated |  |
| `cycle.SOUND_MID` | 0.5 |  | spec_monthly | simulated |  |
| `BB_STEP` | 0.15 | Construction efficiency an industry gains when all its goods are Eager (twice this when all are Feverish) | spec_boom_build_agriculture, spec_boom_build_extraction, spec_boom_build_heavy_industry, spec_boom_build_infrastructure and 5 more | simulated |  |
| `cycle.BB_FULL` | 0.03 | an industry smaller than this share of our trade gains less, in proportion | spec_bb_mv_agriculture, spec_bb_mv_extraction, spec_bb_mv_heavy_industry, spec_bb_mv_infrastructure and 4 more | game only |  |
| `OVER_PER` | 0.5 | How much harder a boom ends for each doubling of supply since it began | spec_over_mult_<good> | game only | yes |
| `cycle.OVER_SHOWN` | 0.05 |  | spec_monthly | game only |  |
| `cycle.BURN_LEVEL` | 3 | a state is hit where one of the good's buildings is at least this big | spec_monthly | game only |  |

## depression

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `EARLIEST_YEAR` | 1868 | 1845 started it in 1845 once Great Powers could panic; the real one began in 1873 | spec_ld_tick | simulated |  |
| `EARLIEST_SPREAD` | 10 | a fixed 1870 started 3 of 11 in 1870 itself, which reads as scripted | spec_ld_tick | simulated |  |
| `SECOND_CHANCE` | 50 | Percent of games in which a second Long Depression can follow | spec_ld_next_phase | game only | yes |
| `depression.WINDOW_DAYS` | 365 | countries whose panic began this recently join when it starts | spec_start_panic | simulated |  |
| `depression.MAX_PER_GAME` | 2 |  | spec_ld_tick | game only |  |
| `depression.COOLDOWN_YEARS` | 25 | after the Recovery ends before another can start | spec_ld_next_phase | simulated |  |
| `depression.CRASH_MONTHS` | 4 |  | spec_ld_start | simulated |  |
| `SPREAD_MIN` | 0.5 | Strength of tie that draws a country into the Long Depression | spec_ld_tied_join | game only | yes |
| `DEPRESSION_MAX` | 60 | Most months the Long Depression's middle phase lasts | spec_ld_next_phase | game only | yes |
| `depression.RECOVERY_MONTHS` | 12 |  | spec_ld_next_phase | simulated |  |
| `LD_PRESSURE` | {1: -4, 2: -0.6, 3: 1} | Confidence a month in the Long Depression, by phase (1 crash, 2 depression, 3 recovery) | spec_ld_pressure | simulated | yes |
| `WORLD_DRIFT` | 2 | world recovery a month in the Depression, out of 100. An affected country gets an event about every 20 months (EVENT_CHANCE, then EVENT_GAP). Measured in 0.9 (drift 2, others 0.5): some 130 countries  | spec_ld_tick | game only |  |
| `depression.OWN_DRIFT` | 1 | a country's own recovery a month in the Depression | spec_ld_own_drift | game only |  |
| `LD_WORLD` | {'up': (3, 0.1), 'big': (6, 0.2), 'down': (-3, -0.1)} | world recovery from a choice: Great Power, other | spec_depression.1, spec_depression.2, spec_depression.3, spec_depression.4 and 1 more | game only |  |
| `depression.WORLD` | {'up': (3, 0.1), 'big': (6, 0.2), 'down': (-3, -0.1)} | world recovery from a choice: Great Power, other | spec_depression.1, spec_depression.2, spec_depression.3, spec_depression.4 and 1 more | game only |  |
| `depression.TARIFF_HIT` | 4 | confidence a tied partner loses to our tariffs, before the tie weight and the two GDPs | spec_ld_tariff_hit | game only |  |
| `depression.EVENT_CHANCE` | 10 | percent a month that an affected country in the Depression gets one of events 2 to 7 | spec_ld_country_pulse | game only |  |
| `depression.EVENT_GAP` | 300 | days after one before the next | spec_depression.2, spec_depression.3, spec_depression.4, spec_depression.5 and 2 more | game only |  |
| `depression.MODS` | {'spec_ld_crash': ('coins_negative', {'state_capitalists_inv | phase modifier -> vanilla icon, modifier lines | spec_ld_crash, spec_ld_depression | game only |  |
| `depression.IG_MODS` | [('spec_ld_austerity', 'coins_negative', -2, 'Austerity'), ( | timed interest group modifiers: key, icon, approval, name | spec_ld_austerity, spec_ld_dear_money, spec_ld_debased, spec_ld_deposits_frozen and 17 more | game only |  |

## diplomacy

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `diplomacy.PLAY_TURMOIL` | 0.5 | confidence lost a month in an active diplomatic play while not at war | spec_monthly | game only |  |
| `diplomacy.WAR_BASE` | 0.35 | confidence any war costs a month, however it is going | spec_monthly, spec_war_month | game only |  |
| `diplomacy.WAR_ALL_MAX` | 0.5 | all of a country's wars together, a month | spec_monthly | game only |  |
| `diplomacy.WAR_ALL_MIN` | -4 | all of a country's wars together, a month | spec_monthly | game only |  |
| `diplomacy.WAR_RISK_ARMY` | 0.75 | War Risk's estimate of a play's war, a month: WAR_BASE plus each weight times the enemy side's share of both sides' armies (navies), squared, so an even fight is the average war and an overwhelming fo | spec_monthly | game only |  |
| `diplomacy.WAR_RISK_NAVY` | 0.25 | War Risk's estimate of a play's war, a month: WAR_BASE plus each weight times the enemy side's share of both sides' armies (navies), squared, so an even fight is the average war and an overwhelming fo | spec_monthly | game only |  |
| `diplomacy.WAR_GDP_FREE` | 0.1 | a war's length costs nothing before this, nor a GDP drop up to this | spec_wc_gdp | game only |  |
| `diplomacy.WAR_GRACE_MONTHS` | 12 | a war's length costs nothing before this, nor a GDP drop up to this | spec_wc_length | game only |  |
| `diplomacy.WAR_STAKES_FULL` | 0.25 | a war end counts in full once this share of our forces was lost | spec_war_stakes | game only |  |
| `diplomacy.WAR_ROWS` | {'casualties': ('[concept_casualties] (#v [{r}\|%0]#! of our  | this month's losses, not the running total: the news moves the market, and confidence recovers as it always does v [{t}\|%0]#! in all)", v [{r}\|0]#! months)", 'add = "scope:war.war_duration_months"', f | spec_wc_battles, spec_wc_blockade, spec_wc_casualties, spec_wc_devastation and 6 more | game only |  |
| `diplomacy.WAR_WORST` | -3.0 |  |  | display |  |
| `diplomacy.WAR_BEST` | 0.15 |  |  | display |  |
| `diplomacy.WAR_SLOTS` | (1, 2, 3) | wars named in the tooltip; the rest are summed | spec_monthly, spec_shut_down, spec_war_capitulated, spec_war_drawn and 2 more | game only |  |
| `diplomacy.WAR_END` | {'won': (4, 1), 'lost': (-8, -2), 'drawn': (-1, -1)} | at full stakes: with a war goal enforced, without | spec_war_capitulated, spec_war_drawn, spec_war_lost, spec_war_won | game only |  |
| `diplomacy.WAR_STAKES_MIN` | 0.25 | a war end's share of WAR_END when almost nobody died; a quarter of our forces lost is all of it | spec_war_stakes | game only |  |
| `diplomacy.SOURCES` | 3 | foreign panics named in the Abroad chip's tooltip in a month | spec_capital_flight, spec_catch_panic, spec_monthly, spec_shut_down | game only |  |
| `diplomacy.FLIGHT_GAIN` | 2 | confidence a safe Great Power gains when a panic starts, before scaling by the two GDPs | spec_capital_flight | game only |  |
| `diplomacy.FLIGHT_FROM` | 40 | only at Steady or better | spec_capital_flight | game only |  |

## economy

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `economy.GROWTH_KEEP` | 0.92 | the GDP average keeps this share a month: about a year's memory | spec_monthly | simulated |  |
| `economy.GROWTH_K` | 10 | confidence a month per 100% of GDP above its average (5% a year reads about +0.5) | spec_monthly | simulated |  |
| `economy.GROWTH_MAX` | 0.6 |  | spec_monthly | simulated |  |
| `economy.GROWTH_NORMAL` | 0.02 | growth reads against this normal rate: vanilla's typical country grows about 2% a year (20 to 31% a decade), and reading against 0 gave every country +0.18 a month, about 4 points of confidence above  | spec_monthly | simulated |  |
| `economy.BUSINESS` | [('>=', 10, 0.4), ('>=', 5, 0.2), ('<=', -10, -0.4), ('<=',  | Industrialists' approval; even both ways: -0.6 and -0.3 below gave -0.1 to -0.16 a month as approval fell late game | spec_monthly | game only |  |
| `economy.DEFAULT_FROM` | 0.8 | Default Risk shows from this share of the credit limit borrowed | spec_monthly | game only |  |
| `economy.DEFAULT_COST` | 5 | what default costs a month (generate.monthly's turmoil) | spec_monthly | game only |  |
| `economy.REVOLUTION_COST` | 2 | and a revolution | spec_monthly | game only |  |
| `economy.PLAYS` | 3 | plays named in the War Risk tooltip | spec_monthly, spec_shut_down | game only |  |
| `economy.BROKE_WEEKS` | 20 | the warning starts this many weeks from bankruptcy at the current deficit, as vanilla's war support | spec_broke_cost, spec_nearly_broke | game only |  |
| `economy.BROKE_COST` | 3 | confidence a month at the last moment, rising from 0 at BROKE_WEEKS; default itself costs DEFAULT_COST | spec_broke_cost | game only |  |

## exposure

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `EXP_PULL` | 2 | Share of new lending that booming goods draw, for each share of trade they make up | spec_boom_share | simulated | yes |
| `EXP_SHARE_MAX` | 0.6 | Most of a month's lending that goes into booms | spec_boom_share | simulated | yes |
| `EXP_PER_MONTH` | 0.1 | How much harder a boom ends for each month of income lent into it | spec_exp_mult_<good> | simulated | yes |
| `EXP_MULT_MAX` | 1.5 | Most that bank lending into a boom makes its end harder, as a multiplier | spec_exp_mult_<good> | game only | yes |
| `exposure.RESTRAINED` | 0.5 | a restrained good's pull: harder to raise money for it, not forbidden | spec_pull_<good> | simulated |  |
| `exposure.HEAT_FROM` | 1 | Calm's middle and the start of Feverish (generate.PEAK_FOR_CRASH) | spec_lend_heat_<good> | simulated |  |
| `exposure.HEAT_FULL` | 6 | Calm's middle and the start of Feverish (generate.PEAK_FOR_CRASH) | spec_lend_heat_<good> | simulated |  |
| `exposure.SHOWN` | 0.01 | shares below this are left out of the chart and the tooltips | spec_monthly | game only |  |

## generate

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `FAST` | 0.15 | How quickly the short price average follows prices, 0 to 1 | spec_fast_next_<good> | simulated |  |
| `generate.SLOW` | 0.05 |  | spec_slow_next_<good> | simulated |  |
| `WORD_BUFFER` | 0.04 | a good changes interest word only once its hype is past the cut by this share of the cut (for cuts below 1, the same on the 1/x side), else it keeps last month's word, so a good sitting on a cut does  | spec_monthly | simulated |  |
| `HYPE_GAIN` | 60 | How strongly a price trend moves investor interest | spec_trend_<good> | simulated | yes |
| `HYPE_MAX` | 20 | Highest investor interest, as a multiplier (the lowest is 1 over it) | spec_hype_next_<good>, spec_hype_raw_<good>, spec_ui_good | simulated |  |
| `generate.HYPE_MIN` | 0.05 |  | spec_hype_next_<good>, spec_hype_raw_<good>, spec_ui_good | game only |  |
| `CONF_START` | 50 | Market Confidence at rest. It drifts back here | spec_ai_unloose_at, spec_conf_recover, spec_crash_scale, spec_monthly and 1 more | simulated |  |
| `CONF_RECOVER` | 0.2 | Share of the way back to rest that confidence drifts each month | spec_conf_recover | simulated |  |
| `MOOD_SHOCK` | 0.75 | Size of each month's random change in Market Mood | spec_monthly, spec_mood_roll | simulated |  |
| `MOOD_SHALLOW` | 0.5 | share of the mood a country with no Financial Districts feels (spec_depth at its least) | spec_mood_scale | simulated |  |
| `PANIC_SHALLOW` | 14 | How much lower the panic line is for a country with no Financial Districts | spec_shallow_panic | simulated | yes |
| `BAND_GAIN` | {'wary': 0.8, 'buoyant': 1.15, 'mania': 1.3} | Multiplier on interest in rising prices, by confidence tier | spec_band_gain | simulated | yes |
| `MOOD_KEEP` | 0.95 | Share of last month's Market Mood that carries over | spec_monthly | simulated | yes |
| `HOT_HYPE` | 3 | Investor interest at which a good counts as booming | spec_monthly, spec_sev_next_<good>, spec_story.2, spec_story.8 and 1 more | simulated |  |
| `RISING_HYPE` | 2 | Investor interest at which a good reads Keen | spec_monthly, spec_sev_next_<good>, spec_ui_good | simulated |  |
| `generate.COOLING_HYPE` | 0.5 | and Doubtful below this, the mirror of Keen; Calm sits between | spec_monthly, spec_ui_good | simulated |  |
| `CONF_PER_HOT` | 6.0 | Confidence a month from each booming good at full weight, before technology | spec_monthly | simulated | yes |
| `FIN_BOOM_BASE` | 2.1 | Size of booms before finance technologies | INJECT:investment_banks, INJECT:stock_exchange, spec_fin_boom | simulated |  |
| `generate.FIN_BOOM` | {'stock_exchange': 0.245, 'investment_banks': 0.28} | added to it by each: +35% and +40% of the base (0.15 each left Mania at 1.5 to 3.5% of months after 1846) | INJECT:investment_banks, INJECT:stock_exchange, spec_fin_boom | simulated |  |
| `generate.FIN_RISK` | {'mutual_funds': 0.85} | boom-ending losses x this: funds spread the risk | INJECT:mutual_funds, spec_fin_risk | simulated |  |
| `generate.FIN_LEVERAGE` | ('modern_financial_instruments', 1.1) | booms and boom-ending losses both x this | INJECT:modern_financial_instruments, spec_fin_boom, spec_fin_risk | simulated |  |
| `generate.MACRO` | ('macroeconomics', 1.5) | the drift back to CONF_START and a country's own Long Depression recovery, x this | INJECT:macroeconomics, spec_macro | simulated |  |
| `generate.FLIGHT_BASE` | 0.5 | capital flight into a calm Great Power (diplomacy.FLIGHT_GAIN) x this base, plus each tech's share: money moves with trade, and moves fastest under common exchange standards. Most countries start with | INJECT:international_exchange_standards, INJECT:international_trade, spec_flight_mult | game only |  |
| `generate.FLIGHT_TECHS` | {'international_trade': 0.5, 'international_exchange_standar |  | INJECT:international_exchange_standards, INJECT:international_trade, spec_flight_mult | game only |  |
| `generate.UNSTANDARD` | ('currency_standards', 1.25) | foreign panic losses x this without a standard currency: investors trust no paper they cannot price. Most countries start with Currency Standards, so the tuned contagion holds for them | INJECT:currency_standards, spec_foreign_loss_mult | game only |  |
| `BURST_BELOW` | 60 | Market Confidence below which a bubble bursts | spec_monthly, spec_xs_cool_0, spec_xs_cool_1, spec_xs_pop | simulated | yes |
| `HEAT_FROM` | 80 | Market Confidence above which each month adds to the bubble (Historical volatility) | spec_heat_from | simulated | yes |
| `RESTRAIN_DEFLATE` | 0.9 | Share of a restrained boom's excess kept each month | spec_peak_next_<good> | simulated |  |
| `HEAT_COOL` | 0.98 | Share of the bubble kept each month that confidence is too low to grow it and too high to burst it | spec_xs_cool_0, spec_xs_cool_1 | simulated |  |
| `HEAT_COOL_TIGHT` | 0.95 | The same under a Tight credit policy | spec_xs_cool_1 | simulated |  |
| `BURST_PER_HEAT` | 0.2 | Confidence lost for each point of a bubble that bursts (Historical volatility) | spec_burst_per_heat | simulated | yes |
| `generate.IMPACT` | {'flavor': 0.4, 'standard': 1, 'strong': 1.6} | the Market Volatility game rule: Historical uses the values above; Heightened those of tune5 (bubbles from 72 at 0.25 x heat, booms x1.25), which gave the 40 largest economies 6.1 panics per 100 count | spec_impact | game only |  |
| `generate.VOLATILITY` | {'historical': {'heat': 80, 'per': 0.2, 'boom': 1}, 'heighte |  | spec_boom_rule, spec_burst_per_heat, spec_heat_from | simulated |  |
| `generate.CONF_BOOM_MAX` | 3 |  | spec_monthly | simulated |  |
| `PEAK_FOR_CRASH` | 6 | Peak interest a good needs before its end can be a Collapse | spec_monthly, spec_sev_next_<good>, spec_ui_good | simulated |  |
| `generate.CRASH_BELOW` | 0.167 | Fleeing, the mirror of Feverish | spec_monthly, spec_ui_good | simulated |  |
| `CONF_PER_CRASH_HYPE` | 7 | Confidence a Collapse costs for each point of interest above normal at its peak | spec_risk_raw_<good> | simulated | yes |
| `BUST_PER_HYPE` | 1.5 | Confidence a Bust costs for each point of interest above normal at its peak | spec_risk_raw_<good> | simulated | yes |
| `CORRECTION_PER_HYPE` | 1.25 | Confidence a Correction costs for each point of interest above normal at its peak | spec_restrain_cost_<good>, spec_risk_raw_<good> | simulated | yes |
| `generate.UNWINDS` | [(3, 6, 0.167, 7, 12), (2, 3, 0.5, 1.5, 6), (1, 2, 0.5, 1.25 | Collapse: Feverish to Fleeing Bust: Eager to Doubtful Correction: Keen to Doubtful |  | guarded |  |
| `LAND_DEEP` | 0.1 | How far a price must fall below where its boom began for a Collapse | spec_land_<good> | simulated | yes |
| `generate.GLUT_HYPE` | 0.4 | a glut sets interest to this, Doubtful: the overbuilt industry waits out its stock | spec_hype_next_<good> | game only |  |
| `generate.GLUT_MONTHS` | {3: 12, 2: 6, 1: 3} | for the loc |  | display |  |
| `CONF_CRASH_MAX` | 35 | Most confidence that booms' ends take in a month | spec_exposure_next, spec_monthly, spec_risk_next_<good> | simulated |  |
| `generate.EXPOSURE_FULL` | 0.03 | a good with this share of the market's trade counts fully toward confidence | spec_monthly, spec_weight_<good> | simulated |  |
| `generate.TOAST_SHARE` | 0.01 | boom-end and Feverish toasts only for goods with this share of the market's trade (measured: 3 to 6 endings a year without it) | spec_monthly | game only |  |
| `TIGHT_PULL` | 0.1 | Share of confidence above spec_cfg_tight_from that a Tight credit policy takes each month | spec_tight_pull | simulated | yes |
| `generate.TIGHT_FROM` | 60 | tight credit pulls confidence down by this share of its height above TIGHT_FROM each month (at 85, -2.5). It was a cap at 75: the AI tightening at the Mania line then ended the largest economies' mani | spec_tight_pull | simulated |  |
| `generate.TIGHT_PULL` | 0.1 | tight credit pulls confidence down by this share of its height above TIGHT_FROM each month (at 85, -2.5). It was a cap at 75: the AI tightening at the Mania line then ended the largest economies' mani | spec_tight_pull | simulated |  |
| `MANIA` | 80 | Market Confidence at which a Mania starts. Keep it on a tier's edge | spec_band_gain, spec_monthly, spec_rate_risk_src, spec_rv_raided and 4 more | simulated | yes |
| `PANIC` | 25 | Market Confidence below which a panic starts, with no leverage past the safe line | spec_panic_at, spec_start_panic | simulated |  |
| `generate.MANIA` | 80 | PANIC 25 (was 20): at 20 the 40 largest panicked 3.2 times per 100 country years in three worlds, under the target of about 4, and the 10 largest hardly ever; 25 with CONTAGION 20 gave 3.7 to 5.7 (tun | spec_band_gain, spec_monthly, spec_rate_risk_src, spec_stage and 3 more | simulated |  |
| `generate.MANIA_RESET` | 65 | PANIC 25 (was 20): at 20 the 40 largest panicked 3.2 times per 100 country years in three worlds, under the target of about 4, and the 10 largest hardly ever; 25 with CONTAGION 20 gave 3.7 to 5.7 (tun | spec_monthly | simulated |  |
| `generate.PANIC` | 25 | PANIC 25 (was 20): at 20 the 40 largest panicked 3.2 times per 100 country years in three worlds, under the target of about 4, and the 10 largest hardly ever; 25 with CONTAGION 20 gave 3.7 to 5.7 (tun | spec_panic_at, spec_start_panic | simulated |  |
| `generate.PANIC_NEAR` | 30 | a player is warned when confidence first falls below this | spec_near_at | game only |  |
| `WARY` | 35 | AI loosens credit below this (40 had it Loose 43% of the time, feeding panics) | spec_ai_loose_at | simulated |  |
| `generate.TIER_STEPS` | {'panic': -2, 'wary': -1, 'steady': 0, 'buoyant': 1, 'mania' | investment by Capitalists, Aristocrats and Shopkeepers in each confidence band (market_tab.TIERS); Steady has none each table is one step times the tier's place, so the ladder stays symmetric: Panic < | spec_conf_buoyant, spec_conf_mania, spec_conf_panic, spec_conf_panic_held and 2 more | simulated |  |
| `BAND_INVEST_STEP` | 0.1 |  | spec_conf_buoyant, spec_conf_mania, spec_conf_panic, spec_conf_wary | simulated |  |
| `generate.BAND_INVEST` | {'panic': -0.2, 'wary': -0.1, 'steady': 0, 'buoyant': 0.1, ' |  | spec_conf_buoyant, spec_conf_mania, spec_conf_panic, spec_conf_steady and 1 more | game only |  |
| `BAND_RATE_STEP` | 0.1 | the loan interest rate: dearer in fear, vanilla's otherwise (1.2: the cheaper Steady, Buoyant and Mania rates stacked past -100% with the other cuts; centres.LOAN_NOTE) | spec_conf_panic, spec_conf_panic_held, spec_conf_wary | game only |  |
| `generate.BAND_RATE` | {'panic': 0.2, 'wary': 0.1} |  | spec_conf_panic, spec_conf_panic_held, spec_conf_wary | game only |  |
| `BAND_TRADE_STEP` | 0.05 | trade volume: merchants ship more in a boom | spec_conf_buoyant, spec_conf_mania, spec_conf_panic, spec_conf_panic_held and 1 more | game only |  |
| `generate.BAND_TRADE` | {'panic': -0.1, 'wary': -0.05, 'buoyant': 0.05, 'mania': 0.1 |  | spec_conf_buoyant, spec_conf_mania, spec_conf_panic, spec_conf_panic_held and 1 more | game only |  |
| `PANIC_DAYS` | 90 | 6.5 months, rounded up by law: 4 to 8 months, 7 at x1; no cap, so a reckless stack (Laissez-Faire, Classical Gold, Currency School, weak legitimacy) runs 16, and about 30 at ruinous leverage (PANIC_LE | spec_panic_months | simulated |  |
| `PANIC_ENDS_AT` | 40 | Market Confidence at which a panic ends early | spec_monthly | simulated | yes |
| `generate.PANIC_MIN_MONTHS` | 2 | but never sooner than this | spec_monthly | simulated |  |
| `generate.PANIC_COOLDOWN` | 12 | months after a panic ends before another can start | spec_end_panic, spec_story.5 | simulated |  |
| `generate.PANIC_LEV_LEN` | 0.1 | leverage (leverage.py) makes a panic worse, both fixed as it starts: PANIC_LEV_LEN longer a month of leverage past leverage.SAFE, to leverage.RUIN (x1.9), and a deeper cut to private construction, fro | spec_panic_lev_len | simulated |  |
| `generate.CRUNCH_FLOOR` | 0.5 |  | spec_panic_cut_if | simulated |  |
| `CREDIT_FROM` | 50 | Market Confidence above which banks lend | spec_ai_unloose_at, spec_credit, spec_monthly | simulated |  |
| `CREDIT_SHARE` | 1.5 | New lending a month at full confidence, in months of pool income, before its caps | spec_credit | simulated | yes |
| `CREDIT_FLOW_MAX` | 0.15 | Most that confidence lends in a month, in months of pool income, before laws, technology and policy | spec_credit | simulated | yes |
| `CREDIT_CEILING` | 0.6 | Most that banks lend in a month, in months of pool income | spec_credit_ceiling | simulated | yes |
| `generate.WEEKS_PER_MONTH` | 4.3 | investment_pool_gross_income is weekly | spec_pool_month | simulated |  |
| `CREDIT_RUNOFF` | 0.0095 | Share of Outstanding Credit repaid each month | spec_credit_runoff | simulated | yes |
| `CLAW_FLOOR` | 0.25 | Share of the investment pool a panic may take at low leverage | spec_claw_share | simulated | yes |
| `CREDIT_RUNOFF_TIGHT` | 0.1 | Share of Outstanding Credit repaid each month under a Tight credit policy, as far as the pool can pay | spec_credit_payoff | simulated | yes |
| `CLAWBACK` | 0.75 | Share of Outstanding Credit that a panic recalls | spec_clawback, spec_start_panic | simulated |  |
| `generate.RESCUE_COST` | 0.042 | share of GDP, with Central Banking: -30% of the private 6% (was 0.02: with the discounts it fell to 0.4%) | INJECT:central_banking, spec_rescue_share | simulated |  |
| `generate.RESCUE_FLOOR` | 0.015 | the share after every discount (reform, Lending Standards, pledge) never falls below this | spec_rescue_share | simulated |  |
| `PANIC_THROUGHPUT` | -0.1 | Throughput during a panic | spec_panic | simulated |  |
| `PANIC_TAX` | -0.15 |  | spec_panic | game only |  |
| `PANIC_RELIEF` | 0.04 |  | spec_panic_relief_week | game only |  |
| `PANIC_INVEST` | -0.4 | Investment during a panic | spec_panic | simulated |  |
| `generate.PANIC_APPROVAL` | -2 | the panic's own modifier (spec_panic): the investing classes' investment and their interest groups' approval; and the share of each investing class radicalized as it begins (spec_start_panic) | spec_panic | game only |  |
| `generate.PANIC_INVEST` | -0.4 | the panic's own modifier (spec_panic): the investing classes' investment and their interest groups' approval; and the share of each investing class radicalized as it begins (spec_start_panic) | spec_panic | simulated |  |
| `PANIC_BUILD` | -0.3 | Construction efficiency during a panic | spec_panic | simulated |  |
| `generate.PANIC_RADICALS` | {'capitalists': 0.1, 'aristocrats': 0.05, 'shopkeepers': 0.0 |  | spec_start_panic | game only |  |
| `generate.RESCUE_MONTHS` | 2 |  | INJECT:central_banking, spec_rescue_months | simulated |  |
| `generate.RESCUE_COST_PRIVATE` | 0.06 | Banking alone: private banks club together, dearer and slower | INJECT:central_banking, spec_rescue_share | simulated |  |
| `generate.RESCUE_MONTHS_PRIVATE` | 6 | Banking alone: private banks club together, dearer and slower | INJECT:central_banking, spec_rescue_months | game only |  |
| `generate.RESCUE_REF_MONTHS` | 6 | the share is for a panic with RESCUE_REF_MONTHS left, scaled by the months it actually has left within RESCUE_SCALE: a flat cost made an early rescue of a long panic as cheap as a late one (2026-10-31 | spec_rescue_scale | simulated |  |
| `generate.RESCUE_SCALE` | (1, 2) | the share is for a panic with RESCUE_REF_MONTHS left, scaled by the months it actually has left within RESCUE_SCALE: a flat cost made an early rescue of a long panic as cheap as a late one (2026-10-31 | spec_rescue_scale | game only |  |
| `generate.RESCUE_CONF` | 20 |  | spec_rescue | simulated |  |
| `generate.RESCUE_CUT` | 0.5 | a rescued panic's ongoing penalties, as a share of an unrescued one's | spec_panic_crunch_rescued, spec_rescue | simulated |  |
| `generate.STANCE_HYPE` | {'tight': 0.5, 'loose': 1.3} | credit stance's multiplier on investor reaction (loose: to rising prices only) | spec_stance_hype | simulated |  |
| `LOOSE_CREDIT` | 2.5 | Multiplier on new bank lending under a Loose credit policy | spec_stance_credit | simulated | yes |
| `generate.STANCE_CREDIT` | {'tight': 0, 'loose': 2.5} | credit stance's multiplier on new lending (spec_stance_credit) | spec_stance_credit | simulated |  |
| `generate.MANIA_CAUTION` | 10 | confidence the mania event's warning takes off | spec_markets.1 | simulated |  |
| `generate.MANIA_TAX` | 0.0025 | the mania event's levy: share of GDP raised, confidence lost | spec_speculator_tax | game only |  |
| `generate.MANIA_TAX_CONF` | 5 | the mania event's levy: share of GDP raised, confidence lost | spec_markets.1 | simulated |  |
| `MANIA_AI_RIDE` | 50 | the AI's ai_chance in the mania event (spec_markets.1): ride it, the warning, the levy; each with its temperament's addition | spec_markets.1 | simulated |  |
| `MANIA_AI_RIDE_BOLD` | 30 | the AI's ai_chance in the mania event (spec_markets.1): ride it, the warning, the levy; each with its temperament's addition | spec_markets.1 | simulated |  |
| `MANIA_AI_WARN` | 30 |  | spec_markets.1 | simulated |  |
| `MANIA_AI_WARN_CAUTIOUS` | 30 |  | spec_markets.1 | simulated |  |
| `MANIA_AI_LEVY` | 20 |  | spec_markets.1 | simulated |  |
| `MANIA_AI_LEVY_CAUTIOUS` | 20 |  | spec_markets.1 | simulated |  |
| `generate.MANIA_AI` | {'ride': (50, 1, 30), 'warn': (30, -1, 30), 'levy': (20, -1, |  | spec_markets.1 | game only |  |
| `generate.EVENT_MODIFIERS` | [('spec_boom_riding', 'modifier_coins_positive', 2, 'Riding  | the events' timed interest group modifiers: key, vanilla timed modifier icon, approval, name | spec_bank_bailout, spec_blamed_for_panic, spec_boom_riding, spec_boom_warning and 4 more | game only |  |
| `generate.STANCE_COOLDOWN` | 6 | months before the credit stance can change again | spec_set_stance | simulated |  |
| `CONTAGION` | 20 | Confidence a tied country loses when another panics, before the tie scales it | spec_catch_panic, spec_rate_risk_src | simulated | yes |
| `generate.LINKS` | {'market': 1, 'subject': 0.8, 'investment': 0.6, 'trade': 0. | how close each tie is: the share of CONTAGION a linked country takes, before scaling by the two GDPs | spec_every_tied, spec_find_risk_src, spec_tie_investment, spec_tie_market and 2 more | game only |  |
| `OWNED_FROM` | 0.1 | Share of our GDP owned by another country from which its panics reach us | spec_every_tied, spec_find_risk_src | game only | yes |
| `OWNED_FULL` | 0.3 | ownership tie: from OWNED_FROM of a country's GDP owned by the panicking country, growing to LINKS["owned"] at OWNED_FULL | spec_tie_owned | game only |  |
| `generate.TRADE_RELIANCE` | 0.2 | a market relying this much on trade with the panicking market is linked | spec_every_tied, spec_find_risk_src | game only |  |
| `REACH` | {7: 1, 6: 0.5, 5: 0.5} | How far a panic spreads, by the country's rank (7 Great Power, 6 Major Power, 5 unrecognized Major Power) | spec_reach | game only | yes |
| `REACH_MINOR` | 0.15 | How far a minor country's panic spreads | spec_reach | game only | yes |
| `generate.CAUGHT_DAYS` | 90 | a panic that starts within this many days of a hit of CAUGHT_FROM or more was caught, not home grown: it passes nothing on | spec_monthly | game only |  |
| `generate.CAUGHT_FROM` | 3 | a panic that starts within this many days of a hit of CAUGHT_FROM or more was caught, not home grown: it passes nothing on | spec_monthly | game only |  |
| `generate.LAWS` | [('laissez_faire', 1.5, 1.2), ('interventionism', 0.7, 0.7), | economic system law -> how strongly hype moves investors and how long panics last | INJECT:law_agrarianism, INJECT:law_command_economy, INJECT:law_cooperative_ownership, INJECT:law_extraction_economy and 6 more | simulated |  |
| `generate.STANCES` | [('tight', -1), ('normal', 0), ('loose', 1)] |  | spec_can_stance_loose, spec_can_stance_normal, spec_can_stance_tight, spec_stance_to_loose and 2 more | game only |  |

## goods_panel

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `goods_panel.NAME_H` | 28 | the interest bar's name line |  | display |  |
| `goods_panel.COL_H` | 100 | each column: its title, then its content |  | display |  |
| `goods_panel.MEDAL` | 50 | the Crash Risk column and its medallion |  | display |  |
| `goods_panel.RISK_W` | 80 | the Crash Risk column and its medallion |  | display |  |
| `goods_panel.GAP` | 8 | the interest bar's segments; the space either side of each column divider |  | display |  |
| `goods_panel.SEG` | 30 | the interest bar's segments; the space either side of each column divider |  | display |  |
| `goods_panel.MARGIN` | 16 | the row's side margin |  | display |  |

## hero

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `hero.ICON` | 52 | a ledger row each: the icon, a sentence with the figure in it, the percent at the right |  | display |  |
| `hero.PCT_W` | 84 | a ledger row each: the icon, a sentence with the figure in it, the percent at the right |  | display |  |
| `hero.ROW_H` | 60 | a ledger row each: the icon, a sentence with the figure in it, the percent at the right |  | display |  |
| `hero.BUILD_FLOOR` | 0.05 | vanilla's MIN_CONSTRUCTION_EFFICIENCY |  | display |  |

## ig_stances

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `ig_stances.DEAL` | 0.1 | spec_weight: a share of the market's trade of 0.1 x generate.EXPOSURE_FULL (0.3%) counts as dealing in it | spec_igs_dis_armed_forces, spec_igs_dis_devout, spec_igs_dis_industrialists, spec_igs_dis_intelligentsia and 12 more | game only |  |
| `ig_stances.FAVORED` | 2 | favored goods a group holds | spec_igs_reroll_armed_forces, spec_igs_reroll_devout, spec_igs_reroll_industrialists, spec_igs_reroll_intelligentsia and 5 more | game only |  |
| `ig_stances.DISLIKE_CHANCE` | 50 | % a group opposes one good (2026-11-19: four groups had no opposed pool, so never did) | spec_igs_reroll_armed_forces, spec_igs_reroll_devout, spec_igs_reroll_industrialists, spec_igs_reroll_intelligentsia and 5 more | game only |  |
| `ig_stances.REROLL_CHANCE` | 33 | % a new leader re-rolls one stance | spec_igs_new_leader | game only |  |
| `ig_stances.DROP` | {2: 25, 3: 50} | % a group drops a favored good when it ends in a Bust (2) or Collapse (3) | spec_monthly | game only |  |
| `ig_stances.EAGER` | 5 | generate's interest word for Eager: rising to it is a boom | spec_monthly | game only |  |
| `ig_stances.MODS` | {'spec_igs_boom': (1, 180, 'modifier_coins_positive'), 'spec | a Great Issue (levers.py), as long as it runs (levers.ISSUE_MONTHS) | spec_igs_boom, spec_igs_bust, spec_igs_issue, spec_igs_on_boom_<good> and 1 more | game only |  |
| `ig_stances.LEVERS` | {'encourage': (1, 'spec_igs_backed', 'spec_igs_crossed'), 'r | lever kind (levers.py) -> (the stance it pleases: 1 favored, -1 opposed; modifier for it, modifier for the other) |  | display |  |
| `ig_stances.POOLS` | {'landowners': ('landowners', {'grain': 3, 'sugar': 2, 'toba | the Anti-Corn Law League: manufacturers wanted cheap bread for cheap wages shot and powder  # discipline in the ranks the Swing Riots: threshing machines took the winter's work cabinetmakers, shipowne | spec_igs_dis_armed_forces, spec_igs_dis_devout, spec_igs_dis_industrialists, spec_igs_dis_intelligentsia and 12 more | game only |  |
| `ig_stances.SLOT_W` | 38 | the goods row's Favored and Opposed columns (interest_list.COL['fav'] and ['dis'], after Risk): as vanilla's pop shows the group it leans to (pops_overview.gui), the strongest group holding that stanc |  | display |  |
| `ig_stances.LEAD_ICON` | 30 |  |  | display |  |
| `ig_stances.IDEO_H` | 40 | as the Ideologies grid's items (addcolumn 260, an icon and name 40 high) |  | display |  |
| `ig_stances.IDEO_W` | 260 | as the Ideologies grid's items (addcolumn 260, an icon and name 40 high) |  | display |  |

## interest_board

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `interest_board.MOVE_MIN` | 0.06 | interest must move this much in a month to count as rising or falling (0.02 flagged nearly every good) | spec_ui_good | game only |  |

## interest_list

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `interest_list.ROW_H` | 52 |  |  | display |  |
| `interest_list.PAD` | 12 | the groups favoring and opposing the good (ig_stances.slot) after Risk; the scale gave up the width (segments 32 to 21), the lever column is its strip's width (3 x 32 + set_level_bar_background's 2 x  |  | display |  |
| `interest_list.COLS` | [('goods', 58), ('scale', 216), ('risk', 52), ('fav', 50), ( |  |  | display |  |
| `interest_list.COL` | {'goods': 58, 'scale': 216, 'risk': 52, 'fav': 50, 'dis': 50 |  |  | display |  |
| `interest_list.BAR_H` | 14 | the tier's name over the bar |  | display |  |
| `interest_list.NAME_H` | 18 | the tier's name over the bar |  | display |  |
| `interest_list.NAME_GAP` | 6 | between the name and the bar (2 read as cramped) |  | display |  |
| `interest_list.TOP` | 7 | the name line's top |  | display |  |
| `interest_list.MARK` | 36 | the tier icon, left of the name and bar, as big as the goods icon (ICON) (2026-11-21; was 30) |  | display |  |
| `interest_list.ICON_X` | 4 |  |  | display |  |
| `interest_list.ICON_Y` | 8 |  |  | display |  |
| `interest_list.BAR_X` | 48 |  |  | display |  |
| `interest_list.BAR_Y` | 31 |  |  | display |  |
| `interest_list.NAME_DY` | -1 | the name line, from the icon's corner |  | display |  |
| `interest_list.NAME_X` | 44 | the name line, from the icon's corner |  | display |  |
| `interest_list.GAP` | 3 | one tier's segment, and the divider between two (25 to 24 for the 36 icon) |  | display |  |
| `interest_list.SEG` | 24 | one tier's segment, and the divider between two (25 to 24 for the 36 icon) |  | display |  |
| `interest_list.BAR_W` | 159 |  |  | display |  |
| `interest_list.CRASH_SIZE` | 34 | the cracked coin, over the tier icon in the crash month and the glut |  | display |  |
| `interest_list.TREND_W` | 70 | the Trend header's width, at the right of the Investor Interest header |  | display |  |
| `interest_list.TYPED` | True | the list's overlays come from overlay_types(); sized() draws its own at another size |  | display |  |
| `interest_list.SECTOR_RGB` | {'food': (0.42, 0.56, 0.32), 'plantation': (0.62, 0.54, 0.3) | the sectors' row colours, toned as vanilla's goods categories are (Goods.GetCategoryColor: a muted green, pink, brown and red), each its own hue at about the same strength |  | display |  |
| `interest_list.BAND` | (190, 44) | vanilla's goods_list_item (market_panel.gui): 55 disc, 40 icon, 190x46 band from x 25 |  | display |  |
| `interest_list.DISC` | 50 | vanilla's goods_list_item (market_panel.gui): 55 disc, 40 icon, 190x46 band from x 25 |  | display |  |
| `interest_list.ICON` | 36 | vanilla's goods_list_item (market_panel.gui): 55 disc, 40 icon, 190x46 band from x 25 |  | display |  |
| `interest_list.TINT_ALPHA` | 0.8 | 2026-11-21: darker, greyer and a little see-through, to sit back as vanilla's do |  | display |  |
| `interest_list.TINT_GREY` | 0.3 | 2026-11-21: darker, greyer and a little see-through, to sit back as vanilla's do |  | display |  |
| `interest_list.TINT_TONE` | 0.75 | 2026-11-21: darker, greyer and a little see-through, to sit back as vanilla's do |  | display |  |
| `interest_list.TIER_ICON` | 32 | the interest icons fill their square edge to edge; the sector icons have ~12% padding, so the same box reads larger |  | display |  |

## investor_sentiment

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `investor_sentiment.MONTHS` | 12 |  | spec_grant_fav, spec_grant_shun | simulated |  |
| `investor_sentiment.QUALIFY` | 6 |  | spec_sentiment_monthly, spec_watch_fav, spec_watch_shun | simulated |  |
| `investor_sentiment.MATURE` | 9 |  | spec_sentiment_monthly, spec_watch_fav, spec_watch_shun | simulated |  |
| `investor_sentiment.PREMIUM` | 0.1 |  | spec_sentiment_observe | simulated |  |
| `investor_sentiment.SHARE` | 0.01 |  | spec_sentiment_monthly | simulated |  |
| `investor_sentiment.BONUS` | 0.1 | the base Investor Interest effect of a term (was a flat 0.12); the factors below scale it | spec_term_effect_<good> | simulated |  |
| `investor_sentiment.GAP_FULL` | 0.2 | price this far past base price gives the base effect; 10% half, 40% double | spec_term_gap_<good> | simulated |  |
| `investor_sentiment.FADE_FROM` | 6 | full strength until this many months are left, then it tapers to the term's end | spec_term_fade_<good> | simulated |  |
| `investor_sentiment.EFFECT_TILT` | 0.25 | Market Confidence: at 100 a Favored effect is x1.25 and a Shunned one x0.75, at 0 the reverse | spec_term_conf_<good> | simulated |  |
| `investor_sentiment.SHARE_REF` | 0.02 | a good with this share of market supply by value gets x1; each further 2% adds SHARE_WEIGHT | spec_term_share_<good> | simulated |  |
| `investor_sentiment.SHARE_WEIGHT` | 0.25 |  | spec_term_share_<good> | simulated |  |
| `investor_sentiment.TP_SHARE` | 0.5 | the good's producers get this share of the effect as throughput | spec_term_tp_<good> | simulated |  |
| `investor_sentiment.PASS_WEIGHT` | 4 |  | spec_sentiment_monthly | simulated |  |
| `investor_sentiment.PASS_PER_TERM` | 4 | ponytail: no cap on terms; each running term, Favored or Shunned, adds this many no-pick tickets to both draws | spec_sentiment_monthly | simulated |  |
| `investor_sentiment.TILT` | 0.5 | Market Confidence tilts the draws: at 100 the Favored no-pick weight is x(1 - TILT) and the Shunned x(1 + TILT); at 0 the reverse | spec_sentiment_monthly | simulated |  |
| `investor_sentiment.CONF_MID` | 50 |  | spec_sentiment_monthly | simulated |  |
| `investor_sentiment.SIDES` | (('fav', 1), ('shun', -1)) |  | spec_grant_fav, spec_grant_shun, spec_sentiment_monthly, spec_watch_fav and 1 more | simulated |  |

## journal

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `journal.CONVERT_DEBT` | 0.2 | scaled debt (debt / credit limit) needed to convert | spec_can_convert, spec_monthly | game only |  |
| `journal.CONVERT_RATE` | -0.1 | loan interest while converted, and while the debt stays at CONVERT_DEBT (journal.MONTHLY) | spec_debt_converted | game only |  |
| `journal.CONVERT_CONF` | 5 |  | spec_do_convert | simulated |  |
| `journal.CONVERT_COOLDOWN_YEARS` | 10 |  | spec_do_convert | simulated |  |
| `journal.CONVERT_YEARS` | 5 |  | spec_do_convert | game only |  |
| `journal.CONVERT_FROM` | 60 | Market Confidence needed to convert | spec_can_convert | simulated |  |
| `journal.RELIEF_MONTHS` | 12 |  | spec_do_relief | game only |  |
| `journal.SUSPEND_CONF` | 15 |  | spec_do_suspend | simulated |  |
| `journal.SUSPEND_LEGIT` | -10 |  | spec_act_suspended | game only |  |
| `journal.SUSPEND_MONTHS` | 2 |  | spec_do_suspend, spec_monthly | simulated |  |
| `journal.SUSPEND_YEARS` | 2 |  | spec_do_suspend | game only |  |
| `journal.HAZARD_HEAT` | 1.5 | after a suspension, investors count on the next one (was 1.25) | spec_xs_grow_4 | simulated |  |
| `journal.HAZARD_YEARS` | 10 | after a suspension, investors count on the next one (was 1.25) | spec_do_suspend | simulated |  |
| `journal.INQUIRY_CALM` | 120 | months without a panic before an inquiry can sit outside an aftermath | spec_can_inquire | simulated |  |
| `journal.INQUIRY_AUTHORITY` | -0.1 |  | spec_inquiry_sitting | game only |  |
| `journal.INQUIRY_MONTHS` | 6 |  | spec_do_inquiry | simulated |  |
| `journal.EXCESS_MAX` | 300 | heat whose pop takes all the confidence a pop can find, generate.BURST_BELOW / BURST_PER_HEAT (Historical; Heightened volatility and a Railway Exchange get there sooner). Was 200, where the old -40 ca | je_spec_markets, spec_monthly | game only |  |
| `journal.REFORMS` | {'currency': {'credit': 0.75, 'heat': 0.75, 'panic_len': 1.2 |  | spec_reform_boom, spec_reform_credit, spec_reform_panic_len, spec_reform_rescue and 3 more | simulated |  |
| `journal.SOUND_PRESTIGE` | 10 | Sound Finance was also -5% loan interest until 1.2 (centres.WORLD_FX) | spec_sound_finance | game only |  |
| `journal.SHELVE_CONF` | 3 | Market Confidence when the inquiry is shelved | spec_reform.1 | simulated |  |
| `AI_INQUIRY_CHANCE` | 10 | Percent chance a month that an AI opens a Commission of Inquiry once it can | spec_monthly | simulated | yes |
| `AI_CONVERT_CHANCE` | 10 | Percent chance a month that an AI converts its debt once it can | spec_monthly | simulated | yes |
| `AI_RELIEF_CHANCE` | 20 | Percent chance a month that an AI pays for Relief Works once it can | spec_monthly | game only | yes |
| `REFORM_AI_CURRENCY` | 10 |  | spec_reform.1 | simulated |  |
| `REFORM_AI_FREE` | 10 |  | spec_reform.1 | simulated |  |
| `REFORM_AI_LLR` | 25 |  | spec_reform.1 | simulated |  |
| `REFORM_AI_COMPANY` | 15 |  | spec_reform.1 | simulated |  |
| `REFORM_AI_SHELVE` | 5 |  | spec_reform.1 | simulated |  |
| `REFORM_AI_TEMPER` | 30 |  | spec_reform.1 | simulated |  |
| `journal.REFORM_AI` | {'currency': 10, 'free': 10, 'llr': 25, 'company': 15, 'shel |  | spec_reform.1 | game only |  |
| `journal.LOG` | False | generate.py --log: a SPECJ line for each of the AI's journal actions | spec_monthly, spec_reform.1 | game only |  |
| `journal.IG_MODIFIERS` | [('spec_rentiers_cut', 'modifier_coins_negative', -2, 'Renti | no apostrophe: vanilla quotes modifier names in ADD_MODIFIER tooltips the inquiry shelved (spec_reform.1.e) | spec_dear_money, spec_disclosure_burden, spec_disclosure_welcomed, spec_free_issue and 4 more | game only |  |
| `journal.STAGES` | [(6, 'ld'), (5, 'panic'), (4, 'aftermath'), (3, 'mania'), (2 |  | je_spec_markets | game only |  |
| `journal.GLIDE` | 4 | weekly steps the shown confidence takes to reach each month's figure (market_tab.SHOWN) | je_spec_markets | game only |  |
| `journal.BUBBLE_ALERT` | 10 | the bubble alert shows once a burst would cost this much confidence |  | display |  |

## leverage

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `LEV_ON` | 1 |  | INJECT:central_banking, INJECT:currency_standards, INJECT:international_exchange_standards, INJECT:investment_banks and 54 more | simulated |  |
| `LEV_RUIN` | 12 | Months of leverage where the danger is greatest. Lending Limits stop here too | spec_credit_limit, spec_crunch_stress, spec_exch_panic_cut, spec_lev_boom_mult and 4 more | simulated |  |
| `LEV_SAFE` | 3 | Months of leverage past which panics come sooner and leave Bad Debts | spec_credit_limit, spec_crunch_stress, spec_exch_panic_cut, spec_lev_stress and 4 more | simulated |  |
| `leverage.DANGER` | 8 | the Leverage row turns Dangerous here: a crash from about 6.4 months is Severe, 15 points or more (22 at 8) | spec_claw_share, spec_panic_cut_if | simulated |  |
| `LEV_PANIC_SPAN` | 25 | Points the Panic Threshold rises by the time leverage reaches the ruin line | spec_pl_lev | simulated | yes |
| `LEV_REWARD_INV_FULL` | 0.06 | the smooth reward: set either full value and the bonus follows leverage in tenths of a month up to LEV_RUIN, where it gives TP_FULL of throughput and INV_FULL of the investing classes' pool efficiency | spec_lev_boom | simulated |  |
| `LEV_REWARD_TP_FULL` | 0.24 | the smooth reward: set either full value and the bonus follows leverage in tenths of a month up to LEV_RUIN, where it gives TP_FULL of throughput and INV_FULL of the investing classes' pool efficiency | spec_lev_boom | simulated |  |
| `LEV_REWARD_CURVE` | 1 |  | spec_lev_boom_mult | simulated |  |
| `leverage.SMOOTH` | True |  | spec_lev_boom, spec_lev_boom_mult | game only |  |
| `leverage.TAPERED` | False |  |  | display |  |
| `leverage.HELD_MAX` | 12 | the most the bonus held can be, in months | spec_lev_reward | game only |  |
| `leverage.REWARD_NODES` | (0, 1, 2, 3, 4, 6, 8, 10, 12) |  | spec_lev_boom_mult | simulated |  |
| `LEV_BONUS_FADE` | 1 | Months of the leverage bonus lost each month once leverage falls | spec_lev_bonus_min | simulated | yes |
| `LEV_CRUNCH_RAMP` | 2 | Points of Bad Debts felt more each month, until all are | spec_monthly, spec_start_panic | simulated | yes |
| `LEV_RECORD_BUILD` | 0.0167 | the lasting reward (spec_lev_record): each calm month it closes RECORD_GAIN of the way to RECORD_BUILD of construction efficiency per month of leverage, so it follows the leverage carried over years,  | spec_lev_record_gap | simulated |  |
| `LEV_RECORD_GAIN` | 0.02 | Sound Credit: share of the way to its full size closed each calm month | spec_lev_record_to | simulated | yes |
| `LEV_RECORD_LOSS` | 0.3 | the lasting reward (spec_lev_record): each calm month it closes RECORD_GAIN of the way to RECORD_BUILD of construction efficiency per month of leverage, so it follows the leverage carried over years,  | spec_lev_record_keep | simulated |  |
| `leverage.RECORD_BUILD` | 0.0167 | the lasting reward (spec_lev_record): each calm month it closes RECORD_GAIN of the way to RECORD_BUILD of construction efficiency per month of leverage, so it follows the leverage carried over years,  | spec_lev_record_gap | simulated |  |
| `leverage.RECORD_GAIN` | 0.02 | the lasting reward (spec_lev_record): each calm month it closes RECORD_GAIN of the way to RECORD_BUILD of construction efficiency per month of leverage, so it follows the leverage carried over years,  | spec_lev_record_to | simulated |  |
| `leverage.RECORD_LOSS` | 0.3 | the lasting reward (spec_lev_record): each calm month it closes RECORD_GAIN of the way to RECORD_BUILD of construction efficiency per month of leverage, so it follows the leverage carried over years,  | spec_lev_record_keep | simulated |  |
| `LEV_RECORD_FROM` | 6 | Sound Credit: months of leverage past which each month counts for more | spec_lev_record_gap | simulated | yes |
| `LEV_RECORD_PAST` | 2 | Sound Credit: how much more each month of leverage past spec_cfg_lev_record_from counts | spec_lev_record_gap | simulated | yes |
| `leverage.RECORD` | True |  | spec_lev_record, spec_lev_record_gap, spec_lev_record_keep, spec_lev_record_now and 3 more | game only |  |
| `leverage.RECORD_STEP` | 0.001 | the modifier moves in tenths of a percent, so it changes a few times a year, not every month. Construction, | spec_lev_record, spec_lev_record_gap | simulated |  |
| `LEV_CRUNCH_FADE` | 0.35 | Bad Debts cleared each month | spec_crunch_fade | simulated | yes |
| `LEV_CRUNCH_MAX` | 20 | Bad Debts left by a panic at the ruin line | spec_crunch_bite_sv, spec_crunch_if, spec_crunch_sv, spec_monthly | simulated | yes |
| `LEV_CRUNCH_FADE_TIGHT` | 1.5 | Bad Debts cleared each month under a Tight credit policy | spec_crunch_fade | simulated | yes |
| `LEV_BAD_STOP` | 11 | Bad Debts that stop all bank lending, before Lending Standards | spec_crunch_stop | simulated | yes |
| `LEV_CRUNCH_THROUGHPUT` | 0.03 | throughput lost per point of Bad Debts | spec_credit_crunch_v2, spec_crunch_bite_sv, spec_crunch_sv, spec_monthly | simulated |  |
| `LEV_CRUNCH_BUILD` | 0.05 | construction efficiency lost per point | spec_credit_crunch_v2 | simulated |  |
| `LEV_CRUNCH_INVEST` | 0.035 | investment lost per point; tuning.json sets 0.035 (worst Bad Debts, 20, costs 70%) | spec_credit_crunch_v2 | simulated |  |
| `leverage.LEGACY_THROUGHPUT` | 0.004 |  | spec_credit_crunch, spec_crunch_bite_sv, spec_crunch_sv, spec_monthly | simulated |  |
| `leverage.POINT_SCALE` | 0.13333 | the script keeps 5 decimals | spec_crunch_bite_sv, spec_crunch_sv, spec_monthly | game only |  |
| `LEV_LAND_LOST` | 0.1 |  | spec_monthly | game only |  |
| `LEV_RELIEF_MONTHS` | 60 | Months over which the relief after losing land fades | spec_lev_bad, spec_monthly | game only | yes |
| `LEV_INCOME_SMOOTH` | 0.15 | Share of a new month in the income average that leverage is measured by | spec_lev_avg_next | simulated | yes |
| `LEV_INCOME_FLOOR` | 0.006 | Least pool income counted for leverage, share of GDP a month | spec_lev_floor | simulated | yes |
| `AI_LEV_LIMIT` | {'-1': 8, '0': 9.5, '1': 11.5} | Months of leverage at which an AI goes Tight. By temperament (-1 Cautious, 0 Balanced, 1 Bold) | spec_ai_lev_limit | simulated | yes |
| `AI_FEVER` | {'0': 10, '1': 50} | Percent chance, once a Mania, that it carries an AI away: it won't tighten until the Mania passes or a panic comes. By temperament (0 Balanced, 1 Bold) | spec_monthly | simulated | yes |
| `AI_FEVER_SCALE` | 1.0 | the AI's tables, each moved as one by its scale (tuning.scaled) | spec_monthly | simulated |  |
| `AI_LEV_SCALE` | 1.0 | the AI's tables, each moved as one by its scale (tuning.scaled) | spec_ai_lev_limit | simulated |  |
| `leverage.AI_LIMIT` | {'-1': 8, '0': 9.5, '1': 11.5} |  | spec_ai_lev_limit | game only |  |
| `leverage.FEVER` | {0: 10, 1: 50} |  | spec_monthly | game only |  |
| `LEV_LADDER` | [3, 6, 9, 12] | Lending Limit in months: at the start, then with each of three technologies (Central Banking first) | INJECT:central_banking, INJECT:international_exchange_standards, INJECT:investment_banks, spec_credit_limit and 1 more | simulated |  |
| `leverage.LADDER` | (3, 6, 9, 12) | the credit limit at each tech, never past LEV_RUIN. Central Banking comes first, then the others in either order, so their steps match. A crash needs about 6.4 months to be Severe (8.5 when Bad Debts  | INJECT:central_banking, INJECT:international_exchange_standards, INJECT:investment_banks, spec_credit_limit and 1 more | simulated |  |
| `leverage.LADDER_STEPS` | (3, 3, 3) |  | INJECT:central_banking, INJECT:international_exchange_standards, INJECT:investment_banks, spec_credit_limit and 1 more | game only |  |
| `LEV_BAILOUT_COST` | 3e-05 | the bank bailout: Bad Debts cut by BAILOUT_CUT at a treasury cost of BAILOUT_COST x points squared of GDP. Worst case, 40 points halved, about 5% of GDP: more than a rescue (2%), as the state takes ov | spec_bailout_share | simulated |  |
| `LEV_BAILOUT_CUT` | 0.25 | the bank bailout: Bad Debts cut by BAILOUT_CUT at a treasury cost of BAILOUT_COST x points squared of GDP. Worst case, 40 points halved, about 5% of GDP: more than a rescue (2%), as the state takes ov | spec_bailout | simulated |  |
| `AI_BAILOUT_CHANCE` | 15 | Percent chance a month that an AI buys up bad loans once it can | spec_monthly | simulated | yes |

## levers

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `levers.DEFAULT_TAX_COST` | 100 | Authority a month per lever, like a vanilla consumption tax on the good (its consumption_tax_cost, else NPolitics DEFAULT_GOODS_TAX_COST): LEVER_TAX_SHARE of it, from LEVER_FLOOR of that for a good wi | spec_lever_cost_<good> | simulated |  |
| `LEVER_TAX_SHARE` | 0.5 |  | spec_lever_cost_<good> | simulated |  |
| `levers.LEVER_FLOOR` | 0.5 |  | spec_lever_cost_<good> | simulated |  |
| `levers.COST_STEP` | 10 | the cost rounds to this, reading 30 or 120 rather than 37 or 123; the cheapest is 25, so never 0 | spec_lever_cost_<good> | simulated |  |
| `LEVER_THROUGHPUT` | 0.1 | throughput of the good's producers: Encourage adds it, Restrain takes it away | spec_bpr_<good>, spec_lever_ui | simulated |  |
| `SUBSIDY_SHARE` | 0.2 | Encourage's cost, share of the good's weekly output at base price | spec_lever_subsidy_<good> | simulated | yes |
| `LEVY_SHARE` | 0.1 | Restrain's income, share of the good's weekly output at base price | spec_lever_levy_<good> | simulated | yes |
| `AI_FUNDS` | 2 | Weekly surplus an AI needs before it encourages a good, in times the subsidy | spec_monthly | simulated | yes |
| `AI_CONF` | 60 | Market Confidence at which an AI starts restraining its riskiest boom | spec_monthly | simulated | yes |
| `AI_RISK` | 5 | Confidence a boom's end must cost before an AI restrains it | spec_monthly | simulated | yes |
| `levers.CALM_WORD` | 3 | generate's interest word for Calm; the AI encourages only a Calm good | spec_monthly | simulated |  |
| `LEVER_EASE` | 0.35 | Share of the way to its full push that an intervention moves each month | spec_push_next_<good> | simulated | yes |
| `levers.RESTRAIN_TO` | 1 | restrained interest never falls below this (Calm, above every unwind's end, so no boom ends while restrained) | spec_hype_next_<good> | simulated |  |
| `ENCOURAGE_PUSH` | 2.2 | 1.2: each lever multiplies what the market makes of the good's interest, rather than setting it. PUSH is its size at Market Confidence PUSH_CONF (a flat market, 1, lands at Keen as the old target did) | spec_push_full_encourage | simulated |  |
| `RESTRAIN_PUSH` | 2.2 | 1.2: each lever multiplies what the market makes of the good's interest, rather than setting it. PUSH is its size at Market Confidence PUSH_CONF (a flat market, 1, lands at Keen as the old target did) | spec_push_full_restrain | simulated |  |
| `levers.PUSH` | {'encourage': 2.2, 'restrain': 0.45454545454545453} | 1.2: each lever multiplies what the market makes of the good's interest, rather than setting it. PUSH is its size at Market Confidence PUSH_CONF (a flat market, 1, lands at Keen as the old target did) | spec_push_full_encourage, spec_push_full_restrain | simulated |  |
| `levers.RESTRAIN_RISK` | 2 | Restrain needs Eager interest or more, or a boom whose end costs this much (a Correction never does) |  | display |  |
| `levers.ENCOURAGE_BELOW` | 4 | Encourage needs interest below this word, Keen |  | display |  |
| `EXCH_ISSUE_ON` | 1 | Float a Great Issue (plan_levers.md Phase 3): spec_issue_<g> and spec_issue for ISSUE_DAYS, spec_issue_cool from floating to a year past its end ponytail: centres.ON read from tuning, not imported: ce | spec_can_issue, spec_centre_size, spec_exp_mult_<good>, spec_igs_lever_issue and 8 more | game only |  |
| `levers.ISSUE_ON` | 1 | Float a Great Issue (plan_levers.md Phase 3): spec_issue_<g> and spec_issue for ISSUE_DAYS, spec_issue_cool from floating to a year past its end ponytail: centres.ON read from tuning, not imported: ce | spec_can_issue, spec_centre_size, spec_exp_mult_<good>, spec_igs_lever_issue and 8 more | game only |  |
| `EXCH_ISSUE_SCORE` | 1.25 | Exchange score while an issue runs, for a good with a full share of the market (spec_weight_<g> 1): x(1 + 0.25 x its weight), so an issue on a small good is a small bet. Was a flat x1.25 whatever the  | spec_centre_size | game only |  |
| `EXCH_ISSUE_EXPO` | 1.5 | Weight of the banks' loans when the boom of a Great Issue's good ends | spec_exp_mult_<good> | game only | yes |
| `EXCH_ISSUE_TRUST` | 2 | times the boom end's trust result (centres.TRUST_END) | spec_monthly | game only |  |
| `levers.COOL_MONTHS` | 12 | months on plain counters, not `days =` timers: after a save reload the engine sometimes kept spec_issue and spec_issue_cool past their timers while spec_issue_<g>, set with them, lapsed (runs/release_ | spec_issue_float, spec_monthly | game only |  |
| `levers.ISSUE_MONTHS` | 24 | months on plain counters, not `days =` timers: after a save reload the engine sometimes kept spec_issue and spec_issue_cool past their timers while spec_issue_<g>, set with them, lapsed (runs/release_ | spec_issue_float | game only |  |
| `levers.GRACE_DAYS` | 7 | as vanilla's tariff levels (NDefines TARIFF_LEVEL_COOLDOWN_MONTHS, TARIFF_LEVEL_COOLDOWN_GRACE_PERIOD_DAYS): once the player switches a good's lever on or off, its levers wait WAIT_MONTHS monthly puls | spec_lever_flip | game only |  |
| `levers.WAIT_MONTHS` | 3 | as vanilla's tariff levels (NDefines TARIFF_LEVEL_COOLDOWN_MONTHS, TARIFF_LEVEL_COOLDOWN_GRACE_PERIOD_DAYS): once the player switches a good's lever on or off, its levers wait WAIT_MONTHS monthly puls | spec_lever_flip | game only |  |
| `levers.ISSUE_WORD` | 5 | Eager or hotter, as cycle._hot | spec_issue_free, spec_monthly | game only |  |
| `levers.ISSUE_AI_CONF` | 40 |  | spec_monthly | game only |  |
| `levers.MODIFIERS` | [('spec_lever_restrain', 'spec_lever_levy', 'lever_restrain' | name, script value giving its multiplier, icon, effects at a multiplier of 1 | spec_lever_encourage, spec_lever_restrain, spec_levers | game only |  |

## market_news

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `market_news.SLOTS` | 6 | stance changes named in one bulletin | spec_clear_market_news, spec_deliver_market_news, spec_queue_ig_news, spec_shut_down | game only |  |
| `market_news.LINES` | (('h', 'hot', 1), ('3', 'end', 3), ('2', 'end', 2), ('1', 'e | a sector's lines: code, variable, value | spec_deliver_market_news | game only |  |

## market_tab

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `market_tab.W` | 540 | vanilla's @panel_width: rows and blocks; headers keep vanilla's own size (554), tax_exp_frame rows 530 |  | display |  |
| `market_tab.BAR_W` | 500 | every full-width bar and scale in the window, 20 in from each side |  | display |  |
| `market_tab.TIERS` | [('panic', 0, 20), ('wary', 20, 40), ('steady', 40, 60), ('b | confidence tiers: key, from, to | je_spec_markets, spec_band_gain, spec_stage, spec_update_band | simulated |  |
| `market_tab.BAR_H` | 22 | the confidence bar, and the Risk tag's row under it |  | display |  |
| `market_tab.RISK_TAG_H` | 16 | the confidence bar, and the Risk tag's row under it |  | display |  |
| `market_tab.RISK_TAG_W` | 60 | the confidence bar, and the Risk tag's row under it |  | display |  |
| `market_tab.SCALE_H` | 60 | tier names, the bar, the Risk tag's row (was 44, before the tag moved under the bar) |  | display |  |
| `market_tab.BAR_TONE` | 0.0035087719298245615 | a map colour (0-255) to a tint of progressbar_white (mean grey 171) as deep as vanilla's coloured fills |  | display |  |
| `market_tab.GLIDE` | 4 | and the monthly figures behind the bars that slide reach each month's figure in GLIDE weekly steps (journal's Market Confidence, interest_board's Investor Interest, rivals' contests), so a bar creeps  | je_spec_markets, spec_rv_ui_row, spec_ui_good | game only |  |
| `market_tab.MONTH_START` | (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334) |  |  | display |  |
| `market_tab.GAP` | 6 | one spacing for every tab: a header's body starts GAP_TOP below it and ends GAP_END above the next header, and separate components inside a body (cards, a chart and its key) stand GAP apart |  | display |  |
| `market_tab.GAP_END` | 12 | one spacing for every tab: a header's body starts GAP_TOP below it and ends GAP_END above the next header, and separate components inside a body (cards, a chart and its key) stand GAP apart |  | display |  |
| `market_tab.GAP_TOP` | 6 | one spacing for every tab: a header's body starts GAP_TOP below it and ends GAP_END above the next header, and separate components inside a body (cards, a chart and its key) stand GAP apart |  | display |  |
| `market_tab.HISTORY` | 36 | months the history chart shows: spec_hist1 (this month) to spec_hist36, kept by generate.monthly | spec_monthly, spec_shut_down | game only |  |
| `market_tab.CHART_H` | 100 | a pixel a point; COL_W for charts.py and the journal's charts |  | display |  |
| `market_tab.COL_GAP` | 1 | a pixel a point; COL_W for charts.py and the journal's charts |  | display |  |
| `market_tab.COL_W` | 9 | a pixel a point; COL_W for charts.py and the journal's charts |  | display |  |
| `market_tab.CHART_W` | 390 | the confidence history, from the card rows' 110 to their end |  | display |  |
| `market_tab.HIST_MID` | 50 | the chart's middle line: gold above, blue below (SPEC_HISTORY_TT) |  | display |  |
| `market_tab.PANIC_SLICES` | 100 | the panic zone's hover in 1% slices |  | display |  |
| `market_tab.CARD_X` | 20 | the card's inner margin: the scale and the risk rows start here |  | display |  |
| `market_tab.LABEL_W` | 104 | the card rows' labels, short of the chips at 110 (German "Pressures" ran under them) |  | display |  |
| `market_tab.TEXT_X` | 160 | the card's text column, right of the ring |  | display |  |
| `market_tab.XS_ALERT` | 10 | journal.EXCESS_MAX, BUBBLE_ALERT (journal imports this module) |  | display |  |
| `market_tab.XS_MAX` | 300 | journal.EXCESS_MAX, BUBBLE_ALERT (journal imports this module) |  | display |  |
| `market_tab.XS_NUM_W` | 70 | the icon and figure left of the bar, where the chip rows above put theirs |  | display |  |
| `market_tab.PRESSURE_STEP` | 0.01 | the smallest change visible in the driver breakdown |  | display |  |
| `market_tab.TOPBAR_W` | 52 | the icon and up to "100", as tight as vanilla's items. The state icons draw at 30 in vanilla's 26 slot: their art leaves more empty edge than vanilla's icons, and at 26 looked smaller and further from |  | display |  |
| `market_tab.TOPBAR_ICON` | 22 | the row's icons, vanilla's 26 smaller so the row with our item in it is less cramped |  | display |  |
| `market_tab.STANCE_ICONS` | [('tight', -1, 'budget_set_very_low', 1), ('normal', 0, 'bud |  |  | display |  |
| `market_tab.BAD_W` | 310 | the Bad Debts bar; the button takes the rest of the BAR_W the Leverage bar spans |  | display |  |
| `market_tab.BTN_H` | 30 | both bars' buttons, in one column |  | display |  |
| `market_tab.BTN_W` | 180 | both bars' buttons, in one column |  | display |  |
| `market_tab.BAD_TICKS` | [5.0, 10.0, 15.0, 20.0] | points; labelled as the throughput they cost |  | display |  |
| `market_tab.NEAR_PEAK` | 0.85 | interest this close to its boom's peak is still at the top | spec_ui_good | game only |  |
| `market_tab.LEANING` | [6, 5, 4, 3, 2, 1] | spec_word lists shown as rows, hottest first, Calm (3) in the middle |  | guarded |  |
| `market_tab.FILTER_BTN` | 36 | the goods filters' round buttons (cat_filters, interest_list's tier filters): vanilla's 64px ring with a 52px button and 40px icon, scaled down so the nine sectors fit one row goods_filter_button forc |  | display |  |
| `market_tab.FILTER_ICON` | 40 | the goods filters' round buttons (cat_filters, interest_list's tier filters): vanilla's 64px ring with a 52px button and 40px icon, scaled down so the nine sectors fit one row goods_filter_button forc |  | display |  |
| `market_tab.FILTER_RING` | 44 | the goods filters' round buttons (cat_filters, interest_list's tier filters): vanilla's 64px ring with a 52px button and 40px icon, scaled down so the nine sectors fit one row goods_filter_button forc |  | display |  |
| `market_tab.FILTER_ROW` | 50 | the goods filters' round buttons (cat_filters, interest_list's tier filters): vanilla's 64px ring with a 52px button and 40px icon, scaled down so the nine sectors fit one row goods_filter_button forc |  | display |  |

## market_visual

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `market_visual.SHOWN` | 0.005 | under this a share would read 0% |  | display |  |

## monetary

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `monetary.GOLD_LOAN` | -0.1 | vanilla's loan interest under the Gold Standard | law_spec_classical_gold, law_spec_gold_standard | game only |  |
| `monetary.FX` | {'bimetallism': {'rescue': 0.9, 'risk': 1.1}, 'gold_standard | law -> {key: multiplier}. boom, heat, panic_len and rescue are journal.REFORMS keys; loss is the Exchange's Trust losses Bimetallism: two metals mean more coin to support the banks with, but Gresham's | law_spec_bimetallism, law_spec_elastic_currency, law_spec_fiat_money, law_spec_gold_standard and 6 more | simulated |  |
| `monetary.VARIANTS` | {'classical_gold': ('gold_standard', 'laissez_faire', {'loss | the classical liberal order: lenders trust it more still, but money cannot grow in a crisis money that stretches with trade: panics end sooner, but cheap money feeds speculation (boom stays Fiat's) | law_spec_classical_gold, law_spec_elastic_currency, spec_exch_loss, spec_reform_panic_len and 1 more | simulated |  |

## movements

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `movements.PANIC` | {'labor': 0.2, 'socialist': 0.1, 'communist': 0.1, 'corporat | after a panic, the movements whose core ideology wants the state to run or rein in the economy (Interventionism, Command Economy, Cooperative Ownership, Regulatory Bodies) gain support | spec_panic_movements | game only |  |
| `movements.MANIA` | {'orleanist': 0.15, 'labor': -0.1, 'socialist': -0.1} | after a long or large mania, Laissez Faire's one vanilla backer gains and those against it lose | spec_mania_movements | game only |  |
| `movements.HEAT_BASE` | 70 | each mania month at or above MANIA adds confidence minus this | spec_update_movements | game only |  |
| `movements.HEAT` | 120 | 12 months at 80, 6 at 90, 4 at 100 | spec_update_movements | game only |  |

## power_bloc

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `power_bloc.SHELTER` | 0.75 | share of a bloc member's panic hit a participant takes | principle_spec_financial_integration_1, principle_spec_financial_integration_2, principle_spec_financial_integration_3, spec_pb_shelter | game only |  |
| `power_bloc.SHARE` | 0.5 | share of the leader's Lending Limit lead a member gains, whole months | spec_pb_limit | game only |  |

## rivals

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `RIVAL_STAKE` | 3 | Trust at stake in a contest between equals | spec_rv_stake, spec_rv_ui_row | game only | yes |
| `EXCH_RIVAL_BITTER` | 1.5 | the loser's loss times this on poor relations or worse | spec_rival_contest, spec_rv_forfeit | game only |  |
| `RIVAL_RAID_GDP` | 0.04 | Cost of a Bear Raid or Shore Up, share of our GDP | spec_rv_cost_base | game only | yes |
| `RIVAL_RAID_HIT` | 3 | confidence lost over the months (beta.12: 3, the AI plays as often as a player) | spec_rv_raided | game only |  |
| `rivals.RAID_HIT` | 3 | confidence lost over the months (beta.12: 3, the AI plays as often as a player) | spec_rv_raided | game only |  |
| `rivals.RAID_MONTHS` | 6 | confidence lost over the months (beta.12: 3, the AI plays as often as a player) | spec_rival.1, spec_rival_contest, spec_rv_campaigns, spec_rv_drop_pair and 15 more | game only |  |
| `rivals.RAID_FAIL` | 20 | % failure, plus up to this much more as their score exceeds ours | spec_rv_raid_fail | game only |  |
| `rivals.RAID_FAIL_MORE` | 60 | % failure, plus up to this much more as their score exceeds ours | spec_rv_raid_fail | game only |  |
| `RIVAL_LURE_SHARE` | 0.05 | Share of their credit a Lure draws | spec_rival_contest, spec_rv_forfeit, spec_rv_lure | game only | yes |
| `rivals.LURE_DEBT` | 6 | months of our pool income owed | spec_rv_lure_debt_base | simulated |  |
| `rivals.LURE_MONTHS` | 12 | months of our pool income owed | spec_rival_contest, spec_rv_campaigns, spec_rv_drop_pair, spec_rv_forfeit and 9 more | simulated |  |
| `rivals.LURE_SHARE` | 0.05 | months of our pool income owed | spec_rival_contest, spec_rv_forfeit, spec_rv_lure | game only |  |
| `rivals.PRESS_EXPOSE` | 30 | beta.12: trust 6 to 2, trust sets mood swings and recovery and the AI presses often | spec_rv_press_expose | game only |  |
| `rivals.PRESS_INFL` | 75 | beta.12: trust 6 to 2, trust sets mood swings and recovery and the AI presses often | spec_rv_ai_move, spec_rv_pay_press, spec_rv_press_1, spec_rv_press_2 and 1 more | game only |  |
| `rivals.PRESS_MONTHS` | 12 | beta.12: trust 6 to 2, trust sets mood swings and recovery and the AI presses often | spec_rival_contest, spec_rv_drop_pair, spec_rv_in_it_press, spec_rv_in_me_press and 5 more | game only |  |
| `rivals.PRESS_REL` | 20 | beta.12: trust 6 to 2, trust sets mood swings and recovery and the AI presses often | spec_rv_press | game only |  |
| `rivals.PRESS_TRUST` | 2 | beta.12: trust 6 to 2, trust sets mood swings and recovery and the AI presses often | spec_rival.1, spec_rv_press | game only |  |
| `rivals.PRESS_EXPOSE_BY` | (('law_outlawed_dissent', 10), ('law_censorship', 20), ('law | Press Campaign's exposure % by the target's speech law: a free press answers back, a censored one cannot | spec_rv_press_expose | game only |  |
| `rivals.VS_HI` | 1.33 | their Exchange's score over ours, as costs and effects scale by it | spec_rv_vs | simulated |  |
| `rivals.VS_LO` | 0.75 | their Exchange's score over ours, as costs and effects scale by it | spec_rv_vs | simulated |  |
| `rivals.SHORE_CD` | 2 | months one rival's moves are halved; years before shoring up against it again | spec_rv_shore | game only |  |
| `rivals.SHORE_MONTHS` | 12 | months one rival's moves are halved; years before shoring up against it again | spec_rv_campaigns, spec_rv_month_shore, spec_rv_shore | game only |  |
| `rivals.CD_DAYS` | 365 | each action's cooldown, per target | spec_rv_hold, spec_rv_lure, spec_rv_press, spec_rv_raid | game only |  |
| `rivals.CALM_GAIN` | 1.2 | the event's Keep Calm, x(1 + CALM_STAND x their Standing) | spec_rival.1 | game only |  |
| `rivals.CALM_STAND` | 1 | keep calm: 1%, 2%, 3%, 4% by their Standing | spec_rival.1 | game only |  |
| `rivals.EV_GAP` | 180 | days between two competitor events for one player | spec_rv_log | game only |  |
| `rivals.COUNTER_GDP` | 0.01 | the event's fitted counter: share of our GDP from the treasury | spec_rv_counter_cost | game only |  |
| `rivals.SLOTS` | 3 | Press Campaigns running at once, one modifier each | spec_rv_pay_press, spec_rv_press, spec_rv_upkeep | game only |  |
| `rivals.CONTESTS` | (1, 2, 4, 6) | contests an Exchange may run by Standing, Provincial to World Centre (2026-11-19: 1, 2, 3, 4) | spec_rv_slots | game only |  |
| `rivals.NAMED` | 1 | (beta.12: the user won every one of many) |  | display |  |
| `rivals.NAMED_HIGH` | 6 | (beta.12: the user won every one of many) |  | display |  |
| `rivals.THIN` | 0.25 | spread thin: a side's score counts 1 / (1 + THIN x its contests past the first) | spec_rv_focus_sv | game only |  |
| `rivals.REACH` | 1 | a named rival's Standing within this many of ours | spec_rv_reach_hi, spec_rv_reach_lo | game only |  |
| `rivals.KEEP_DAYS` | 365 | a newly named rival cannot be dropped for this long | spec_rv_choose | game only |  |
| `rivals.REL_DRIFT` | 1 | relations lost on rivalling, and each month after down to Poor (vanilla rivalry: to -20) | spec_rv_sour | game only |  |
| `rivals.REL_HIT` | 10 | relations lost on rivalling, and each month after down to Poor (vanilla rivalry: to -20) | spec_rv_choose | game only |  |
| `rivals.AI_CAP` | 3 | the AI rivals no Exchange that this many already rival | spec_rv_ai_pick | game only |  |
| `rivals.AI_LATE` | 2 | endgame years, nearness to a result's edge, money kept in reserve | spec_rv_ai_act | game only |  |
| `rivals.AI_NEAR` | 0.15 | endgame years, nearness to a result's edge, money kept in reserve | spec_rv_ai_act | game only |  |
| `rivals.AI_RESERVE` | 3 | endgame years, nearness to a result's edge, money kept in reserve | spec_rv_ai_money, spec_rv_ai_money_raid, spec_rv_ai_money_shore | game only |  |
| `rivals.AI_LEV` | 2 | the AI lures only below this leverage: a lure's debt is its own (190 lures a year took AIs to 4) | spec_rv_ai_move | simulated |  |
| `rivals.AI_PICK_CHANCE` | 16 | % chance a look (AI_EVERY days) an AI with a free slot names one new competitor without an opening: about half a year (2026-11-19: 50 a year, on one day) | spec_rv_ai_pick | game only |  |
| `rivals.AI_EVERY` | 90 | days between the AI's looks at its contests (beta.12: was a yearly dice roll) | spec_rv_ai | game only |  |
| `RIVAL_RAID_CAP` | 4 | Most confidence a country loses to Bear Raids in a year | spec_rv_raid_applied | game only | yes |
| `rivals.AI_REACH` | -0.3 | the AI names only rivals it starts no further behind than this | spec_rv_ai_pick | game only |  |
| `rivals.AI_CUT` | -0.65 | it drops a rival it is this far behind, short of a Decisive Loss (-DECISIVE) | spec_rv_ai_pick | game only |  |
| `rivals.ROUND` | 5 | the contest is a tug of war settled every ROUND years: the bar starts from the two scores (the lead as a share of the higher), each successful action pushes it PUSH toward its side (at most PUSHES eac | spec_rank_centres, spec_rival_contest, spec_rv_acc, spec_rv_accrue and 8 more | game only |  |
| `rivals.MONTHS` | 60 | a contest's clock counts months (spec_rv_age_<0..MONTHS-1>): it settles ROUND years after it | spec_rank_centres, spec_rival_contest, spec_rv_acc, spec_rv_accrue and 5 more | game only |  |
| `rivals.PUSH` | 0.1 | starts, not at the shared yearly round (2026-11-19: one begun mid-year settled in 4.2 years) | spec_rv_ai_move, spec_rv_in_it_lure, spec_rv_in_it_press, spec_rv_in_it_raid and 6 more | game only |  |
| `rivals.PUSHES` | 5 | starts, not at the shared yearly round (2026-11-19: one begun mid-year settled in 4.2 years) | spec_rival_contest, spec_rv_drop_pair, spec_rv_n_push_it, spec_rv_n_push_me and 6 more | game only |  |
| `rivals.DECISIVE` | 0.75 | beta.12: widened from 0.1/0.4, then decisive 0.6 to 0.75 (the user: wins too easy) | spec_rival_contest, spec_rv_ai_act, spec_rv_ai_move, spec_rv_ai_pick and 2 more | game only |  |
| `rivals.DRAW` | 0.2 | beta.12: widened from 0.1/0.4, then decisive 0.6 to 0.75 (the user: wins too easy) | spec_rival_contest, spec_rv_ai_act, spec_rv_ai_pick | game only |  |
| `rivals.INTEREST_TIER` | 2 | contests need our Interest at least Engaged (vanilla rank 2) in the rival capital's strategic region (2026-11-16) | REPLACE:interest_tier_engaged, spec_can_rv_choose, spec_rv_ai_pick, spec_rv_compete | game only |  |
| `rivals.INVOLVE_MONTH` | 90 | involvement in a contested capital's region: on naming it (vanilla's rivalry pact gives 1000), then monthly against the decay (20 a week) | spec_rv_sour | game only |  |
| `rivals.INVOLVE_START` | 1000 | involvement in a contested capital's region: on naming it (vanilla's rivalry pact gives 1000), then monthly against the decay (20 a week) | spec_rv_choose | game only |  |
| `rivals.BIG_X` | 4 | trust at stake: STAKE times these for a win and a decisive win | spec_rival_contest, spec_rv_forfeit, spec_rv_ui_row | game only |  |
| `rivals.WIN_X` | 2 | trust at stake: STAKE times these for a win and a decisive win | spec_rival_contest, spec_rv_forfeit, spec_rv_ui_row | game only |  |
| `rivals.UPKEEP` | (25, 50, 100, 150) | influence maintenance of a rival, by its Standing (vanilla pacts: 25 to 150) | spec_rv_tier_cost | game only |  |
| `rivals.EVEN` | 50 | a contest is a number from 0 (theirs) to 100 (ours), like a subject's Liberty Desire | spec_rv_accrue, spec_rv_drift, spec_rv_in_it_lure, spec_rv_in_it_press and 7 more | game only |  |
| `rivals.STEP` | 0.8333333333333334 | points a month from the whole bar: a steady lead ends where the old instant bar stood |  | display |  |
| `rivals.CAMPS` | {'raid': 6, 'lure': 12, 'shore': 12} | 1.2.2 (the user: levers over time, not mana): a move is a campaign over its months. Its cost is paid monthly (spec_rv_camp_<a>_<n> on the payer, n months left; Press pays by its influence modifier), a | spec_rv_campaigns, spec_rv_month_raid, spec_rv_month_shore | game only |  |
| `rivals.RAMPS` | {'raid': 6, 'lure': 12, 'press': 12} |  | spec_rival_contest, spec_rv_drop_pair, spec_rv_in_it_lure, spec_rv_in_it_press and 10 more | game only |  |
| `rivals.LOG` | False | generate.py --log: SPECRV debug lines for tools/observe.py runs | spec_rank_centres, spec_rival_contest, spec_rv_ai, spec_rv_ai_act and 7 more | game only |  |
| `rivals.ROW_H` | 44 | a row: the contest's result over its bar |  | display |  |
| `rivals.C_ACT` | (342, 198) | the flag alone names the country |  | display |  |
| `rivals.C_LEFT` | (288, 52) | the flag alone names the country |  | display |  |
| `rivals.C_NAME` | (0, 70) | the flag alone names the country |  | display |  |
| `rivals.C_SCORE` | (72, 214) | the flag alone names the country |  | display |  |
| `rivals.CHIPS` | (('raid', 'raid', 6, 'spec_rv_raider'), ('lure', 'lure', 12, | what rival actions run on our market: (variable, icon, months it runs, who did it) |  | display |  |

## sectors

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `sectors.CHART_NAMED_SECTORS` | 4 |  | spec_refresh_sector_chart | game only |  |
| `sectors.CATEGORY_WEIGHT` | 0.5 |  | spec_supported_spread_<good> | simulated |  |

## stories

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `stories.STORY_CHANCE` | 8 | percent a month that a pulse with a valid event fires one | spec_story_pick | game only |  |
| `stories.STORY_DELAY` | 12 | days after the pulse, so the event's trigger is checked after the month's update | spec_story_pick | game only |  |
| `stories.STORY_GAP` | 730 | days after a story event before the pulse can fire another | spec_story.1, spec_story.2, spec_story.3, spec_story.4 and 4 more | game only |  |
| `stories.HUSH` | 120 | days after a mania or panic starts with no story events | spec_story_track | game only |  |
| `stories.CRASH_SEEN` | -3 | a month's collapse confidence at or below this makes a story | spec_story_track | game only |  |
| `stories.FOREIGN_SEEN` | -2 | and so does a foreign panic's hit | spec_story_track | game only |  |
| `stories.REMEMBER` | 90 | days either is remembered for | spec_story_track | game only |  |
| `stories.WARN_EXPOSURE` | 10 | confidence at risk from current booms for the press to sound the alarm | spec_story.8 | game only |  |
| `stories.IG_MODS` | [('spec_story_relief_welcomed', 'coins_positive', 2, 'Relief | timed interest group modifiers: key, icon, approval, name | spec_story_cover_up, spec_story_depositors_abandoned, spec_story_depositors_saved, spec_story_foreign_blamed and 16 more | game only |  |

## vanilla_ties

| Value | Now | What it is | Feeds | Status | In the mod's settings file |
|---|---|---|---|---|---|
| `vanilla_ties.TRADE_TIE` | {'free_trade': 1.5, 'protectionism': 0.7, 'mercantilism': 0. | trade policy law (variants included) -> scaling of the trade tie | INJECT:law_free_trade, INJECT:law_isolationism, INJECT:law_mercantilism, INJECT:law_protectionism and 1 more | game only |  |
| `vanilla_ties.EXCHANGE_TIE` | 1.25 | international_exchange_standards: market and investment ties | INJECT:international_exchange_standards, spec_tie_investment, spec_tie_market | game only |  |
| `vanilla_ties.STOCK_HYPE` | 1.1 | joint_stock_companies: hype | INJECT:joint_stock_companies, spec_tech_hype | simulated |  |
| `vanilla_ties.DEBT_FROM` | 0.5 | principal as a share of credit where debt starts to weigh: vanilla's healthy economy line | spec_debt_drag | simulated |  |
| `DEBT_MAX` | 1 | confidence lost a month at the credit limit | spec_debt_drag | game only |  |
| `vanilla_ties.FD_SHARE_FULL` | 0.03 | speculation depth: Financial District levels as a share of all building levels scale hype and the crash loss. No districts gives DEPTH_MIN, FD_SHARE_FULL gives 1, more rises to DEPTH_MAX. calibrated o | spec_depth | game only |  |
| `DEPTH_MAX` | 1.2 | Most that Financial Districts multiply booms and losses | spec_depth | game only | yes |
| `DEPTH_MIN` | 0.8 | Least that Financial Districts multiply booms and losses | spec_depth, spec_shallow | simulated |  |
| `vanilla_ties.DEPTH_WORDS` | (0.9, 1.1) | Shallow below the first, Moderate below the second, Deep above (depth runs 0.8 to 1.2) |  | display |  |
| `vanilla_ties.MANOR_STEADY` | 0.5 | Manor Houses outnumber districts almost everywhere (0.6 to 1 of the two in 1858), so steadiness is measured from the typical share: an economy more landed than MANOR_TYPICAL moves less, a more financi | spec_steady | game only |  |
| `vanilla_ties.MANOR_TYPICAL` | 0.9 | Manor Houses outnumber districts almost everywhere (0.6 to 1 of the two in 1858), so steadiness is measured from the typical share: an economy more landed than MANOR_TYPICAL moves less, a more financi | spec_steady | game only |  |
| `STEADY_MAX` | 1.1 | Most that a financial economy's unsteadiness multiplies market moves | spec_steady | game only | yes |
| `STEADY_MIN` | 0.85 | Least that a landed economy's steadiness multiplies market moves | spec_steady | simulated | yes |

