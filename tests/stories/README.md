# Published story contracts

The reference is the Events section of the public 1.5.2-beta.2 changelog. Use the immutable packaged mod as the source. From the repository root run each command separately.

```powershell
py -3 -B tests/stories/verify.py beta/release_152b3/mod
py -3 -B tests/stories/check_mutations.py beta/release_152b3/mod
```

The first command parses the Clausewitz option bodies, normalizes relative weights and compares the joint distribution of confidence changes, radicalization and queued events. It checks the actual English effect tooltip for each sampled confidence operation. The six follow-ups are excluded from the ordinary monthly story pool. Each scheduled follow-up requires an open market with initialized confidence when due. The annual 365-day lock makes a country eligible for another roll after a year. It does not guarantee an event on that date. These checks do not simulate calendar delivery, UI rendering or AI option selection.

The independent inputs and expected results are:

| Player decision | Result |
| --- | --- |
| Leave the bank alone | 50% lose 2 confidence. 50% lose 8 and add middle-strata radicals. |
| Ignore foreign panic | 60% lose 1 confidence. 40% lose 6. |
| Prosecute the swindlers | Verdict at day 150, 65% conviction and 35% acquittal. |
| Hush up the swindle | 30% exposure at day 240. |
| Inquire into a broken market | Inquiry report at day 180. |
| Back a railway scheme | 25% failure at day 360. |
| Let the public buy mining shares | 40% fraud discovery at day 300. |

The changelog promises failure within a year for railways and mining. Their exact probabilities/days and the numerical follow-up effects are additional current-package regression expectations. The Company of the Year option creates an ambitious Industrialist politician in the awarding country. It does not reference a pre-existing company executive in the character creation effect.

The second command makes temporary copies of four scripts and the English localization file in a private temporary directory. Six isolated mutations establish that the verifier rejects incorrect branching odds, verdict identity, inquiry delivery time, radicalization stratum, random follow-up eligibility and cooldown length.

## Native engine fixture

`story_risks.txt` and `story_risks.helpers.json` use the existing mechanics fixture format. Each helper exposes one complete native outcome from the packaged bank or foreign-panic lottery. The immediate fixture invokes all four outcomes without an RNG sample. Its ten assertions compare confidence and its two change ledgers, check capital middle/lower radical counts against a native reference effect, and test the confidence floor. The samples need an initialized British country with middle-strata population in the capital. Completion is immediate after dispatch, so the normal early-February engine window is sufficient. Require the full error log to pass separately.

The static checks and mutation checks ran on the frozen package. Native engine assertions and live tooltip display still need independent observations.
