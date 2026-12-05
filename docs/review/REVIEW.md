# Review: unreleased work on `claude/consolidated` (started 2026-12-02)

Status: `[ ]` unreviewed · `[K]` keep · `[T]` tune · `[C]` change · `[X]` remove · `[+]` new idea
Decisions go to `DECISIONS.md`. Screenshots: `shots_unreleased/tour.html`.

## 1. The Exchange's own identity (exchanges.py)
- [ ] 1.1 37 historical houses: an Exchange seated in a house's state takes that house's name (e.g. London Stock Exchange in Home Counties).
- [ ] 1.2 Every other Exchange is named after its city in its country's language (Bourse de Lyon, Hamburg Börse...).
- [ ] 1.3 One lore line per house, shown under the name in the Trading Floor hero.
- [ ] 1.4 The identity follows the seat's state: conquer Holland or move your Exchange there and you become the Amsterdam Beurs.
- [ ] 1.5 Famous Instrument: a house at International Standing or higher holds its named instrument (Consols, Rentes...).
- [ ] 1.6 Instrument effect: +10 prestige and two hook multipliers, usually one gain and one cost (London: Shore Up lasts x1.15, Investor Reaction x1.1).
- [ ] 1.7 Instrument conditions: London's needs the gold standard; 14 goods-backed instruments need their good quoted.
- [ ] 1.8 Only historical houses get an instrument; the rest get none.
- [ ] 1.9 The hero shows the instrument as a coin icon and "Its Consols trade the world over."; its effects are only in the tooltip.

## 2. Emblems (exchanges.py, icons.py, art/raw)
- [ ] 2.1 Each house has its own painted emblem (37).
- [ ] 2.2 Exchanges without a house use their country's emblem (54 nations) or else a regional one (6).
- [ ] 2.3 6 symbol emblems (bull, bear, ship, beehive, caduceus, lighthouse) only for picking.
- [ ] 2.4 Emblems are stacked icons shown by `visible` conditions (about 103), because a texture can't come from a variable.
- [ ] 2.5 The emblem replaces the classical-hall medallion in the hero; the hero background stays the trading-floor painting.

## 3. Shape Our Exchange (designer page in the Finance window)
- [ ] 3.1 Opened by the "Shape Our Exchange" button in the hero; a page of the Finance window, back arrow returns.
- [ ] 3.2 Name: arrows cycle 14 name styles plus the house's landmark (Change Alley, Wall Street...); a die picks one at random.
- [ ] 3.3 Emblem picker: a grid of every emblem (its own, the great houses, regions, symbols, nations); any can be picked.
- [ ] 3.4 The charter cards (Commodity Exchange, Money Market, Share Market) moved here.
- [ ] 3.5 The specialities (4 slots with arrows) and the Paths to Renown table moved here.
- [ ] 3.6 Name and emblem choices are cosmetic only.

## 4. Moving the Exchange (centres.py _seat)
- [ ] 4.1 The seat starts as the capital.
- [ ] 4.2 Clicking the seat lists the 5 states with the most Financial District levels, each with "Move Here".
- [ ] 4.3 Moving changes the house (and so name, emblem, lore, instrument) to the new state's.
- [ ] 4.4 Seat bonus: Financial District employees in the seat's state get +1 Standard of Living (was a +10% throughput that did nothing).

## 5. Quoted goods (exchanges.py quote_*)
- [ ] 5.1 An Exchange quotes one good per Standing step above Provincial (0 to 3).
- [ ] 5.2 A good must be at least 1% of our trade to quote.
- [ ] 5.3 Quote button is a lever in the goods panel's Intervention row (and the Speculation list rows).
- [ ] 5.4 A quoted good's boom end moves our trust x1.5 (correction earns more, collapse costs more).
- [ ] 5.5 Dropping a quote while the good is Eager or hotter costs 3 trust per step above Keen.
- [ ] 5.6 Quoted goods show as small icons under the hero.
- [ ] 5.7 AI quotes its instrument's good first, then its main goods (8%+ of trade), yearly.

## 6. Investor Interest History chart (goods panel)
- [ ] 6.1 A bar chart under Market Price: the good's Investor Interest each month, Fleeing to Feverish, 36 months.
- [ ] 6.2 Red line at Doubtful, lines per level; history starts empty on an old save.

## 7. Exchanges tab additions
- [ ] 7.1 Every row shows the country's Exchange emblem.
- [ ] 7.2 Hovering the emblem shows the Exchange's name.

## 8. Loans Between Powers (foreign_loans.py)
- [ ] 8.1 Offer a Loan: a major power lends to a lower-ranked country, a year of its income over 5 years at 4% plus 0.1% per rating point below 100.
- [ ] 8.2 Seek a Loan: borrow from a higher-ranked major power.
- [ ] 8.3 The treasury fronts up to 40% of reserves; the investment pool lends the rest.
- [ ] 8.4 A loan is a market tie: panics pass both ways; default hits the lender like a tied panic.
- [ ] 8.5 Pool money still out counts toward the lender's leverage risk.
- [ ] 8.6 Repaid: lender +3 trust, +2 confidence. Repudiated: written off as Bad Debts, trust lost as a panic would.
- [ ] 8.7 AI asks for loans half-yearly (events spec_loans.1/.2) when at war, in debt or bankrupt.
- [ ] 8.8 Needs neutral relations or better, lender at peace with enough gold reserves.

## 9. Long Depression changes (depression.py)
- [ ] 9.1 During the depression, output is cut and interest rises so GDP stagnates.
- [ ] 9.2 Recovery takes 24 months (was 12 until 1.3).

## 10. Fixes
- [ ] 10.1 AI quoting skips countries without market value (stopped about 362 Div/0 errors a year).
- [ ] 10.2 GUI warning at gui/spec_market_tab.gui:2387 (icon `fittype`) still open.
- [ ] 10.3 Rival toasts say "<city> Exchange" instead of the Exchange's name (open).

## Pre-approved / pending elsewhere
- Exchange redesign (scope L, EXCHANGE_REDESIGN_STATE.md): numbers proposal awaiting approval; may absorb items 1.5-1.8, 3.4-3.5 and 5.1.
