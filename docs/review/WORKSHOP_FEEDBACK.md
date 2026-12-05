# Workshop feedback triage

Read 2026-12-05: every comment on the stable item (135, Nov 1 to Dec 5), the pinned "Feedback: bugs, balance and
ideas" thread (16 posts), the Beta (0), CMF patch (1), Morgenroete patch (0), Tech & Res patch (3) and BPM patch (1).
Praise, thanks and the author's own posts are left out. Status is checked against claude/consolidated (1.5 work);
"stable" means released (1.4.3 is the stable build, uploaded 2026-12-01).

## Open: needs work or a decision

| # | Date, who | Report or idea | Where it stands |
|---|---|---|---|
| O1 | Dec 4, 黛玉sop | Normal credit stops lending at 70% confidence; toggling Tight then Normal starts it again, then it stops again | Not a bug, a UI gap. Normal lends only to 70% of the Lending Limit (tuning.json NORMAL_SHARE 0.7). Tight repays 10% a month, so a toggle frees room, Normal refills it and stops. The status line says "Not lending while at the Lending Limit" (market_tab.py:2611) while the bar sits below the limit, and the Normal button tooltip (generate.py:2504) never mentions the 70% ceiling |
| O2 | Nov 28, AKUA | Stutters 1870 to 1890, likely the Long Depression | Never profiled. 1.4.2 merged one pass, gain unmeasured. depression.py spec_ld_tick still runs about 8 world scans a month |
| O3 | Nov 18, Suspicious Fellow | Home of Great Companies should not give a free company slot | Ranking fixed (total company prosperity, centres.py:610). First place still gives +1 company slot (centres.py:748). Owner's call |
| O4 | Nov 15, 我的奶糖 | Company investment pool more than doubled; construction goods use looks halved | Pool traced to Deep Pockets and cut 0.05 to 0.015 a step (centres.py:732). The construction goods claim was never looked at |
| O5 | Dec 1, PPsyrius | Keep the exchange under Cooperative Ownership (only Command Economy should close it); a panic abroad when a market closes | Both laws shut the system (generate.py:292). Nothing reaches partners on closure. Owner's call |
| O6 | Nov 9, tii | Birth rate should fall during the Long Depression | No population effect in depression.py. Owner's call |
| O7 | Dec 1/3, Antisauce, Zesty Lemon | Currencies, a reserve currency, devaluation | No currency system; Monetary Standard laws only (monetary.py). Large feature. Owner's call |
| O8 | Nov 6, Alma_Negra | Speculation on new production methods and technologies | Only investors watching the old and new goods when a tech unlocks an output (generate.py:327). No hype on adoption. Owner's call |
| O9 | Nov 3, GnoSiS | Demand crises tied to exploration and resource discovery | Nothing. Author replied "I'll give it some thought". Owner's call |
| O10 | Nov 9, Jimbo | Running trade centres should pay more | Only the Busy Floor speciality (centres.py:633). Owner's call |
| O11 | Nov 21, Slam Jones | Restraining a good costs too much Authority | Capped at 50 a good since 1.2.0, not lowered since. Owner's call |
| O12 | Nov 21, Slam Jones | Speculate by goods category, not per good | Partly: nine sectors damp a good's impulse (sectors.py). Still per good. Owner's call |
| O13 | Dec 5, Svistoplyas; Nov 4, Fairy | Gora UI compatibility patch (the community one is gone from the Workshop) | No patch. Owner's call |
| O14 | Dec 1, Gabriel; Nov 1, Gabriel; Nov 4, Morat; Nov 2, ThyChives | Kuromi's AI, Chains of Industry (author said he would look), Ultra Historical, PEC | Nothing in code or notes. Owner's call |
| O15 | Nov 6, GhostPanzer; Nov 20, AKUA | Mods that add goods | The goods list is fixed at build time (generate.py:296); goods from other mods are not tracked unless a patch adds them. Worth a line in the description |
| O16 | Nov 17, Cosit0 | A Spanish tutorial | The tutorial is English only. Owner's call |

## Done in the 1.5 Beta work (not on stable yet)

| Date, who | Ask | Where |
|---|---|---|
| Dec 1, mallard0328 | Loans between powers | foreign_loans.py |
| Dec 1, mallard0328; Nov 9, tii | A harsher Long Depression | depression.py:67 (-10% throughput, loan interest up half, 24 months to recover) |
| Dec 1, mallard0328 | Name the Exchange (e.g. "Wall Street") | Name styles and landmarks in the designer, New York's is Wall Street (exchanges.py:222). Free typing is not possible |
| Nov 30, Sheiss | Move the Exchange to another city | Change Seat on the Overview (centres.py:2676). Not yet seen in game (D-022) |

## Done on stable

| Date, who | Report | Fix |
|---|---|---|
| Dec 1, DavlerS | The new game update's neighbor_involvement for interest tiers overwritten to 0 | 1.4.3, interest tiers regenerated from vanilla (rivals.py:2346) |
| Nov 28, Axis | The throughput malus hits government administration | 1.4.1, offset for bg_government (leverage.py:435) |
| Nov 28, DavlerS | Exchange rivalry costs -1 relations a month | 1.4.1, monthly drift 0; the one-time -10 stays (rivals.py:50) |
| Nov 25 to 27, bandageshi, Hehodas | Performance | 1.4.0, about 6% over vanilla |
| Nov 22, 2.718...; Nov 3, Dendankot | Better Politics Mod | BPM patch |
| Nov 20, DavlerS | Price Setter open to every market member; Safe Harbor trust shown wrong | Price Setter scored by trade times GDP share (centres.py:677); trust shown as a share (centres.py:2218) |
| Nov 15, Suspicious Fellow | Home of Great Companies ties | Ranked by total company prosperity (centres.py:610) |
| Nov 21, Slam Jones | Trust opaque; too many popups; Industrialists at -15 to -20 | 1.2: Trust change and causes on hover; one bulletin and an Individual Notices rule; Distrusted penalty to Industrialists removed |
| Nov 15, Barracuda (CMF patch) | Pinned to an old CMF version | CMF patch 1.0.2, any version |
| Nov 17, Lain (T&R patch) | Version warning in the launcher | Metadata fixed the same day |
| Nov 13 to 18, many | Finance tab missing or crashing with CMF; Open Finance does nothing | CMF patch; own Morgenroete patch replaced the third-party one |
| Nov 14, Suspicious Fellow | Surpassed-rival popup repeats | 1.0.6 |
| Nov 13, Suspicious Fellow | Crash a few months in | Fixed the same night |
| Nov 17, 16, tetito008 and others | Tech & Res | T&R patch |
| Nov 6, Zaagi'iwe | Council republics and collective ownership | The system shuts under Cooperative Ownership and Command Economy, said on the laws |
| Nov 20, Mr.Wolf | A tutorial | Interactive tutorial linked in the description |
| Nov 18 to Nov 3, several | Russian, Spanish, Chinese, "English only" | 11 languages ship |

## Answered or nothing to do

- Nov 16, 2.718...: market mood never above 0. Not reproduced: 14,336 of 30,000 logged mood values were positive.
- Nov 19, angelo: Italian. Victoria 3 has no Italian localisation, so a mod cannot add one.
- Dec 1, julia_loy_emma: how lending reaches the pool. Each month banks lend a sum from confidence above 55, a month of pool income and the lending rate, capped by the room under the Lending Limit, paid in with add_investment_pool and booked as debt; about 2% is repaid a month.
- Nov 5, Maj. Balls: UK stuck under 30M GDP by 1860. From 1.0; retuned many times since, no recent report.
- Nov 27, ljpressley: copper missing. Another mod, resolved.
- Nov 22, Block_: T&R patch inaccessible. Steam's flag cleared.
- Dec 5, Someone: "some minor crashes". No detail to act on.
- Opinions with no ask: Nov 7, Leofighting (booms arbitrary); Nov 7, NarcoMani (a Fed simulator); Nov 2, Salty (price trend up front); Nov 17, PhotogenicEwok (don't bloat it).
