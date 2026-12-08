# Bank Rate (replaces Credit Policy)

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

## Not modelled

- Tuner: no bot skips a level, so the sharp rise's fright is not modelled. The tuner has no foreign loans.

## Tuner (2026-12-07, lab.py check, n 1000, seed 1, five levels; not rerun for seven)

Old rules 31 of 66 targets, score 295.39. New rules 40 of 66, score 160.88. Moved into band: reckless-passive
-0.44 -> -0.17, run12-hold6 -0.22 -> -0.11, run12 worse than hold6 90.8% -> 74.6%. Still out: hold6-careful 0.00
(band 0.05-0.15), ai Mania 6.5 (band 2-6), Trust targets.
