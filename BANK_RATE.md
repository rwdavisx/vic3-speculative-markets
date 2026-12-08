# Bank Rate (replaces Credit Policy)

Agreed with the user 2026-12-07: five levels, the top still lends. Built on claude/consolidated the same day.

## Levels (`spec_stance`, read through `spec_stance_value`)

| Key | Value | Shown | Rate | Lending | Lending Limit | Price of Credit |
|---|---|---|---|---|---|---|
| loose | 1 | Cheap Money | 2% | x2.5 | full | x0.5 |
| easy | 0.5 | Easy Money | 3% | x1.75 | 85% | x0.75 |
| normal | 0 | Steady Rate | 4% | x1 | 70% | x1 |
| dear | -0.5 | Dear Money | 6% | x0.625 | 70% | x1.75 |
| tight | -1 | Crisis Rate | 10% | x0.25 | 70% | x2.5 |

`spec_rate_cheap = max(stance, 0)`, `spec_rate_dear = max(-stance, 0)`. Every effect is base + cheap x (Cheap's change) +
dear x (Crisis's change) (`generate.rate_mix`), so Easy and Dear get half of each end. Saves need no migration: the old
Tight (-1), Normal (0) and Loose (1) keep their values.

## Rules

- Moves: no lock. `spec_rate_start` is the level at the monthly pulse. One level up a month is free; each level skipped
  upward costs `RATE_FRIGHT` (8) Market Confidence, once per level per month (`spec_rate_paid`). Cuts and any move in a
  panic cost nothing. Needs Central Banking.
- Dear side: repayment, confidence pull above 60, Speculative Excess cooling, Bad Debts fading, slower drift to Reckless
  and a pull back to Sound, all x `spec_rate_dear`. Capital Flight received +50% at the Crisis Rate (`RATE_FLIGHT`).
- Crisis Rate: Bank Rescue cost x0.75 (`RATE_RESCUE`), and a rescue then teaches the banks as if unrescued
  (`spec_rescued_dear`).
- Cheap side: Exchange Trust cost x `spec_rate_cheap`. IG approval +-2 at the ends, +-1 at Easy and Dear.
- AI: picks a level, then steps one level a month (straight there in a panic).

- Foreign loans (2026-12-08): the lender's Bank Rate (`spec_bank_rate`) plus 0.1% per point of the borrower's credit
  rating below 100 (`spec_sd_premium`), fixed when the loan is made. At the Crisis Rate the lender's Investment Pool lends
  nothing abroad (`spec_sd_pool_part` 0), only its treasury. The offer, seek and request texts show the rate's two parts.

## Not modelled

- Tuner: no bot skips a level, so the sharp rise's fright is not modelled. The tuner has no foreign loans.

## Tuner (2026-12-07, lab.py check, n 1000, seed 1)

Old rules 31 of 66 targets, score 295.39. New rules 40 of 66, score 160.88. Moved into band: reckless-passive
-0.44 -> -0.17, run12-hold6 -0.22 -> -0.11, run12 worse than hold6 90.8% -> 74.6%. Still out: hold6-careful 0.00
(band 0.05-0.15), ai Mania 6.5 (band 2-6), Trust targets.
