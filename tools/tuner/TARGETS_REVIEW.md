# Targets review, 2026-11-25

A proposal. `targets.json` is unchanged until the owner approves.

**Basis.** The current tune on the fixed simulator: 13 play styles, 1,000 worlds each, 100 years, three random seeds, plus one
High volatility run (`build_scratch/parity_131/charts/goals.py`). And the 1.3.1 game log, 1836–65, 30 of the 40 largest
economies (`game_targets.py`). Growth is extra GDP growth a year against no market, in points.

## 1. Where each style stands now

| Style | Growth | Worst tenth of worlds | Panics a century | Ends below no market |
|---|---|---|---|---|
| Hands off (passive) | 0.17 | −0.28 | 5.0 | 23% of worlds |
| Careful | 0.19 | 0.10 | 1.6 | 0% |
| Cut at 4 months | 0.23 | 0.15 | 1.9 | 0% |
| Hold 6 months | 0.43 | 0.30 | 4.1 | 0% |
| Run to 10, get out | 0.44 | 0.22 | 5.9 | 1% |
| Run to 12, get out | 0.42 | 0.18 | 6.2 | 2% |
| Run to 12, blind | 0.38 | 0.12 | 7.2 | 4% |
| Reckless | 0.07 | −0.41 | 8.6 | 39% |
| AI | 0.56 | 0.32 | 3.9 | 2% |

The same worlds, style against style:

| Comparison | Average gap | First style does worse in |
|---|---|---|
| Run to 12 − Hold 6 | −0.01 (High volatility −0.04) | 49% of worlds (58%) |
| Run to 12 − Run to 10 | −0.02 | 38% |
| Run to 12 − blind run to 12 | +0.04 | 38% |
| Hold 6 − Careful | +0.24 | 1.5% |
| Careful − Hands off | +0.02 | 63% |
| Reckless − Careful | −0.12 | 56% |
| AI − Hold 6 | +0.13 | 15% |

The current targets score this 23–24 of 30 (26 under High volatility).

## 2. What is wrong with the targets, not the tune

1. **A target passes while its goal fails.** "Run to 12 beats Hold 6" has the range −0.10 to +0.20. It passes at −0.01,
   where the run-up loses in half the worlds. The stated goal is that the run-up pays.
2. **Stated goals with no target.**
   - Going to 12 instead of 10 pays (it loses 0.02).
   - Watching the Panic Threshold pays (worth 0.04).
   - Reckless play loses in most worlds (Careful beats it in only 56%).
   - Careful play beats doing nothing (Hands off beats Careful in 63% of worlds).
   - Hold 6 has no target at all, and it takes the whole reward: +0.24 over Careful, never a losing world. Every step
     past 6 adds panics and no growth.
   - A competent player keeps up with the AI (the AI out-earns every player style).
   - The High volatility rule makes a real difference (it adds 12% to panics, 6% to Mania months).
3. **Targets that cannot fail.** Exchange trust for Careful (65–100, sits at 99.7) and AI (50–100, at 95).
4. **Growth levels rest on a growth scale that is not verified.** Five targets are plain growth levels. Gaps between
   styles depend on it less than levels do.
5. **A target the game contradicts.** AI governments rescued 1 of 16 panics in the game (6%). The simulator says 54%
   over the same years, and the target wants 20–60%.

Seed-to-seed noise is not a problem: every range is at least 15 times wider than the spread between seeds. One target
sits on its edge and flips with the seed (worlds where Careful beats Run to 12: 10.8% against a floor of 10%).

## 3. Proposed changes to existing targets

| Target | Now | Range now | Proposed | Why |
|---|---|---|---|---|
| Run to 12 − Hold 6, growth | −0.01 | −0.10 to 0.20 | **+0.05 to +0.20**, aim 0.12 | The run-up must pay to pass |
| Run to 12 − Careful, growth | 0.23 | 0.10 to 0.30 | 0.10 to 0.35, aim 0.22 | Room for the rungs below |
| Run to 12, panics a century | 6.2 | 3 to 5.5 | **4.5 to 7.5**, aim 6 | High risk: it should panic more than Hold 6 (4.1); the old cap sat below the hands-off range |
| Careful, growth | 0.19 | 0.20 to 0.35 | 0.12 to 0.30, aim 0.20 | The one growth level kept, as the anchor; provisional until the growth scale is refit |
| Hands off, growth | 0.17 | 0 to 0.15 | **replace:** Careful − Hands off +0.03 to +0.20; Hands off ends below no market in 10–30% of worlds | Says the goal directly: careful beats doing nothing, and doing nothing is a gamble |
| Reckless, growth | 0.07 | −0.40 to 0.05 | **replace:** Careful beats Reckless in 65–90% of worlds; Reckless − Hands off −0.30 to −0.03 | Reckless must lose in most worlds, not only on average |
| Blind run − Careful, growth | 0.19 | −0.10 to 0.15 | **replace:** Run to 12 − blind run +0.08 to +0.25; blind run − Hold 6 at most −0.03 | Watching the threshold is the skill; measure it directly |
| AI, growth | 0.56 | 0.20 to 0.50 | **replace:** AI − Hold 6 −0.10 to +0.05 | Decision 3 below |
| Careful, trust top | 99.7 | 65 to 100 | 92 to 100 | Could not fail |
| AI, trust top | 95 | 50 to 100 | 85 to 99 | Could not fail; the game shows 93 |
| Hands off, months Wary or in panic | 5.8 | 5 to 25, aim 12 | 3 to 15, aim 7 | The game shows 2% for AI countries; 12 is out of reach without a different confidence design |
| AI, panics rescued | 33 | 20 to 60 | on hold | The game shows 6%: settle the parity gap first |

Unchanged (18): Hands off panics, panic months, panic length, Mania months, Manias ending in a panic, Bad Debts length,
late-century panics, output lost in a panic, months Buoyant or in Mania, trust; Careful panics; Run to 12 run-ups,
run-ups that get out, months at 8+, worlds where Careful does better, Mania months; AI panics, AI Mania months.

## 4. Proposed new targets

Core, each a stated goal:

| New target | Now | Proposed | Goal |
|---|---|---|---|
| Hold 6 − Careful, growth | +0.24 | +0.05 to +0.18, aim 0.10 | The safe middle earns a step, not the whole reward (Decision 1) |
| Run to 10 − Hold 6, growth | +0.02 | +0.03 to +0.12 | Each rung pays |
| Run to 12 − Run to 10, growth | −0.02 | +0.02 to +0.10 | Going to 12, not 10, pays |
| Run to 12 does worse than Hold 6 | 49% of worlds | 25–45% | A gamble that pays on average |
| Run to 12 panics ÷ Hold 6 panics | 1.5 | 1.3 to 2.2 | Risk rises with the rung |
| High volatility: Hands off panics ÷ Normal | 1.12 | 1.25 to 1.6 | The rule is felt (Decision 4) |
| The rung targets above, under High volatility | Run to 12 − Hold 6 is −0.04 | same ranges | The ladder holds on both rules |

Secondary:

| New target | Now | Proposed | Why |
|---|---|---|---|
| Reckless, trust top | 78 | at most 75 | Recklessness costs the Exchange its name |
| Hands off, longest lending freezes (90th percentile) | 48 months | at most 36 | Four years with no bank lending is too long to sit through |
| Hands off, months with Reckless Lending Standards | 9% (game: 19% early) | 5 to 15 | Standards should swing around Sound; after the parity gap is settled |
| Market Impact rule: Flavor and Strong keep the ladder's order | not measured | the rung targets hold | The rule was added to the simulator today |
| Rescuing pays: a style with and without Lend to the Banks | no such pair of styles | +0.02 to +0.10 | The player styles rescue every panic and spend 18% of a year's GDP a century on it; nothing checks it is worth it |
| Buy Up Bad Loans, Reckless with − without | +0.20, better in 99% of worlds | +0.03 to +0.15 | A button that is always right is not a choice |
| Best policy check | not built | the best threshold policy found by search runs past 10 months | Guards against the hand-written styles being weak versions of their strategy |

## 5. Parity gates, apart from the design targets

A tune counts only if the simulator's AI matches the game log on the same years. 1836–65 now:

| Figure | Game | Simulator | |
|---|---|---|---|
| Panics per 100 country-years | 1.8 | 2.0 | matches |
| Manias followed by a panic | 17% | 18% | matches |
| Exchange trust top | 93% | 98% | close |
| Months in Mania | 2.0% | 1.2% | off |
| Months at 8+ leverage | 6.6% | 2.9% | off |
| Months with Reckless Lending Standards | 19% | 5% | off |
| Panics rescued | 6% (1 of 16) | 54% | off |
| Panic length | 4.1 months | 2.6 | off, follows from rescues |

Also seen in the game: 22 of the 30 countries had no panic in 30 years, and the USA had five.

## 6. Decisions for the owner

1. **Where the ladder's reward sits.** Today Hold 6 earns +0.24 over Careful and nothing above it earns more.
   (a) Recommended: Hold 6 comes down to about +0.10, and each rung above adds about +0.05 to +0.07, so Run to 12 ends
   about +0.22 over Careful. (b) Hold 6 stays, and the top rungs rise above it; Run to 12 then ends +0.35 or more over
   Careful and the mod's whole effect on GDP grows.
2. **Careful against doing nothing.** Recommended: Careful should beat Hands off by at least +0.03 on average. Today
   Hands off wins in 63% of worlds.
3. **The AI against a competent player.** Recommended: the AI earns no more than Hold 6 (within −0.10 to +0.05).
   Today it earns 0.13 more than every player style.
4. **How different High volatility is.** Recommended: 25–60% more panics than Normal. Today 12%.
5. **Good years.** The target says months Buoyant or in Mania should be about 42%. The simulator shows 51% and the
   game 57%. Either accept about half (range 35–60) or lower where confidence settles. Recommended: accept.
