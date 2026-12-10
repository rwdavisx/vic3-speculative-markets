# Events revamp (proposal, 2026-12-09)

## Where we are
- 27 player events in 7 groups: 8 market stories, 8 Long Depression, 3 blue chip, 3 loans, 2 mania/panic, 2 reform, 1 rival.
- Pictures: 26 of 27 reuse vanilla videos, and the same few repeat (signed contract, steam ship, politicians arguing,
  storefront, factory closed). Only the Rival event has its own painting.
- Options: almost every choice is "Market Confidence up or down, plus an interest group likes or dislikes it". No
  gambles, no follow ups, no characters, few money or building effects. Outcomes feel the same from event to event.
- Story events are rare (at most one every two years, 8% a month when one qualifies), so the same eight repeat.

## Plan
### 1. Pictures (Codex)
One painting of our own for every event, old and new, about 40 in all, region neutral. The painting pipeline is
already in place (`icons.PICTURES`, `art/paint.ps1`). Vanilla videos stay only where nothing better fits.

### 2. Rework the 27 events
- Text: tighter, more concrete, a named place or goods where we know it, a flavour quote that earns its place.
- Options: each choice a real trade between different things, money, confidence, politics, a lasting modifier,
  rather than three flavours of the same confidence swing.
- Outcomes: some options become gambles with odds shown in the tooltip. Some start a follow up months later (a
  prosecution ends in a verdict, a rescued bank recovers or fails again). Some act on characters (a financier joins an
  interest group as leader or agitator, a minister takes the blame).

### 3. New events (about 12 to 15)
- Railway Mania: a flood of railway prospectuses while construction booms.
- A Corner in the Market: a syndicate buys up a goods. Break it, let it run, or take a share.
- The Forged Transfers: a trusted cashier of a great bank has forged for years.
- Death of a Great Financier: his house's affairs are in doubt and the market holds its breath.
- The Wire Reaches the Exchange: telegraph prices from abroad (tech gated). Faster news, faster panics.
- A Foreign Default: a country we lent to stops paying (ties to loans).
- A Gold Strike: a flood of new gold and easy money (ties to the monetary standard).
- The Bucket Shops: gambling dens posing as brokers.
- The Great Fire and the Insurers: a fire ruins the insurers who promised to pay.
- The Bear Ring: short sellers accused of spreading rumours (ties to Bear Raids).
- A Mining Share Craze: shares in distant mines no one has seen.
- A Savings Bank for Workers: a petition for a safe place for small savings.
- The Great Merger: two great houses join and the rest fear for their trade.

### 4. Frequency
More stories means they can come more often without repeating. Proposed gap between story events 730 to 365 days,
named as a balance change when made.

## Rules kept
Game voice (no colons, semicolons or dashes in shown text). Every number change listed old to new. Translations at
release. Built and checked on the dev build, then Beta.
