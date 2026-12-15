# Bank Rate

## When to raise the rate

Below Medium, cheaper credit increases lending. If leverage reaches four months of Investment Pool income and you have Central Banking, Finance advises you to consider a rate rise. The Banking tooltip explains how much debt you carry and what raising the rate does. The advice clears at Medium. A panic, an available rescue or bailout, an imminent panic, a bubble or dangerous leverage takes priority.

The four-month cue is advice only. The danger warning still requires more than eight months of leverage. Moving up one step per month avoids the confidence charge. Jumping from Minimum to High in one month skips three extra steps and costs 24 confidence outside a panic. Returning to Minimum and repeating that same rise in the same month incurs no second charge.

## Save upgrades in 1.5.2-beta.3

When opening a 1.5.1 save, Loose maps to Minimum (1%), Normal to Medium (4%) and Tight to Maximum (10%). The displayed rate, loan terms and first button press use the converted value as soon as the save loads. The first monthly update or new selection stores the conversion once. A save already using seven levels keeps its exact selection and any confidence charge already paid that month.

## Design history

Agreed with the user 2026-12-07: five levels, the top still lends. Built on claude/consolidated the same day.
2026-12-08: seven levels named as vanilla's tax levels, three each side of the Medium. The row always reads Bank Rate;
each button's tooltip is headed by its level's name, and its rate is an effect line (interest on loans we make abroad,
the only place the rate is used). Each level has its own purse icon (`icons.SLOTS` rate_*), kept ungraded.
Tooltips list only a level's differences from Medium, under Credit, Markets and Politics. Bad Debts recovery, the
Bank Rescue cost and the Exchange Trust costs show only while Bad Debts, a panic or an Exchange are in play.

## Levels (`spec_stance`, read through `spec_stance_value`)

| Key | Value | Shown | Rate | Lending | Lending Limit | Price of Credit |
|---|---|---|---|---|---|---|
| loose | 3 | Minimum Bank Rate | 1% | x2.5 | full | x0.5 |
| cheap | 2 | Very Low Bank Rate | 2% | x2 | 90% | x0.67 |
| easy | 1 | Low Bank Rate | 3% | x1.5 | 80% | x0.83 |
| normal | 0 | Medium Bank Rate | 4% | x1 | 70% | x1 |
| dear | -1 | High Bank Rate | 6% | x0.75 | 70% | x1.5 |
| steep | -2 | Very High Bank Rate | 8% | x0.5 | 70% | x2 |
| tight | -3 | Maximum Bank Rate | 10% | x0.25 | 70% | x2.5 |

`spec_rate_cheap = max(stance, 0) / 3`, `spec_rate_dear = max(-stance, 0) / 3`. Every effect is base + cheap x (the
Minimum's change) + dear x (the Maximum's change) (`generate.rate_mix`), so the levels between get thirds of each end.
The ends do what the old Loose and Tight did. Saves from before: the monthly pulse multiplies an old `spec_stance` (-1 to
1) by 3, once (`spec_rate_levels`; any new setting marks the save as converted).

Balance against the five levels (2026-12-08): the old Easy Money (3%, half) is now the Low (a third), the old Dear Money
(6%, half) the High (a third). 2% went from the full cheap end to two thirds; the full end moved to the new 1%. The AI
waits at the High and the Low where it waited at Dear and Easy Money, and steps one level a month, so it takes three
months from the Medium to either end (was two).

## Rules

- Moves: no lock. `spec_rate_start` is the level at the monthly pulse. One level up a month is free; each level skipped
  upward costs `RATE_FRIGHT` (8) Market Confidence, once per level per month (`spec_rate_paid`). Cuts and any move in a
  panic cost nothing. Needs Central Banking.
- Dear side: repayment, confidence pull above 60, Speculative Excess cooling, Bad Debts fading, slower drift to Reckless
  and a pull back to Sound, all x `spec_rate_dear`. Capital Flight received +50% at the Maximum (`RATE_FLIGHT`).
- Maximum: Bank Rescue cost x0.75 (`RATE_RESCUE`), and a rescue then teaches the banks as if unrescued
  (`spec_rescued_dear`).
- Cheap side: Exchange Trust cost x `spec_rate_cheap`. IG approval +-2 at the ends, by thirds between.
- AI: picks a level, then steps one level a month (straight there in a panic).

- Foreign loans (2026-12-08): the lender's Bank Rate (`spec_bank_rate`) plus 0.1% per point of the borrower's credit
  rating below 100 (`spec_sd_premium`), fixed when the loan is made. At the Maximum the lender's Investment Pool lends
  nothing abroad (`spec_sd_pool_part` 0), only its treasury. The offer, seek and request texts show the rate's two parts.

## Tuning Room

The seven player choices are target levels. The simulation moves one level per month, or directly to the target in a panic. It does not model a manual multi-level confidence charge or foreign loan contracts. Use the real game fixtures for those rules. See [simulator coverage](tools/tuner/PARITY.md).

## Tuner (2026-12-07, lab.py check, n 1000, seed 1, five levels; not rerun for seven)

Old rules 31 of 66 targets, score 295.39. New rules 40 of 66, score 160.88. Moved into band: reckless-passive
-0.44 -> -0.17, run12-hold6 -0.22 -> -0.11, run12 worse than hold6 90.8% -> 74.6%. Still out: hold6-careful 0.00
(band 0.05-0.15), ai Mania 6.5 (band 2-6), Trust targets.

## Round levels and the AI's seven-level choice (2026-12-08)

Owner: no odd fractions, each side a tradeoff, retune and teach the AI. Every level takes its own round figure:
thirds where they are already round, `round` (0.3 / 0.6 / 1 of the end) or `late` (0 / 0.5 / 1, the first step free)
otherwise (`credit_ai.RATE_CURVES`, script values `spec_rate_<side>_<curve>`, mirrored in tools/tuner/engine.py).

Balance changes, old -> new:
- Price of Credit, Low / Very Low: -17% / -33% -> -15% / -30% (round). Repaid a month, High / Very High: 3.33% / 6.67% -> 3% / 6% (round).
- Capital Flight received, High / Very High: +17% / +33% -> +15% / +30% (round).
- Market Confidence pull above 60, High / Very High: 3.33% / 6.67% -> none / 5% (late).
- Approval, Low and High / Very Low and Very High: 0.67 / 1.33 -> none / 1 (late; the ends keep 2).
- Investor Reaction on the dear side: x0.83 / x0.67 / x0.5 -> none (STANCE_HYPE tight 0.5 -> 1); the cheap side's +10/20/30% stays, now shown red as its risk.
- Exchange Trust a month, Low / Very Low / Minimum: 0.042 / 0.083 / 0.125 -> none / 0.1 / 0.2 (TRUST_LOOSE_CUT 0.15 -> 0.24, late).
- Trust a month while Bad Debts last: 0.83 / 1.67 / 2.5 -> none / 1 / 2 (TRUST_BAD_LOOSE_CUT 3 -> 2.4, late).
- Bad Debts recovered a month, Low / Very Low / Minimum: 1.45 / 2 / 2.55% -> 1.4 / 1.9 / 2.4% (LEV_CRUNCH_FADE_LOOSE 0.85 -> 0.8).
- The interest line is green above the Medium (our loans abroad earn more) and red below it.

The AI (`credit_ai.STANCE`, `_COOL`): with room to borrow a Cautious AI goes to the Low, a Balanced one to the Very
Low, a Bold one to the Minimum. A Cautious or Balanced AI takes the free High once its margin is under AI_MARGIN_BACK
from AI_MARGIN_FROM months of leverage; a Bold one rides it to the Maximum's trigger. Swept and adopted:
AI_MARGIN 13 -> 10, AI_MARGIN_BACK 19 -> 15, AI_LOOSE_ROOM 0.9 -> 1, TEMPER_SHIFT 8 -> 6.

Tuner (lab.py check, n 1000, seed 1): the commit before, 40 of 66 targets, score 159.61; round levels and the new AI,
39 of 66, 162.40; with the swept AI margins, 40 of 66, 159.73. The AI thresholds barely move the AI targets still
out: ai Mania 7.5 months (band 2-6), Exchange trust (ai, careful, reckless), Bold and Speculator AIs 0.13-0.15 behind
their player twins (band -0.1). In game: three monthly pulses, no script errors; tooltips checked at Low and Very High.
