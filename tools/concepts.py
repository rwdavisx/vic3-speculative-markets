"""Game concepts for the mod's own terms: hoverable [concept_spec_x] links and entries in the concept browser."""
import centres
import companies
import cycle
import investor_sentiment as sent
import icons
import hall
import leverage
import levers
import renown
import tuning

# the Great Issue concept: an issue needs a quoted good (levers.ISSUE_CONCEPT)
GREAT_ISSUE = levers.ISSUE_ON and tuning.get("EXCH_QUOTE_ON", 1)
# concept key suffix -> icon slot shown in its tooltip (None: no icon, like most vanilla concepts)
CONCEPTS = {"market_sector": "je_markets", "market_confidence": "je_markets", "speculative_mania": "state_mania", "financial_panic": "state_panic",
            "foreign_panic": "driver_foreign", "boom_end": "driver_crash", "correction": "driver_crash", "bust": "driver_crash", "collapse": "driver_crash", "investor_interest": "driver_boom",
            "investor_sentiment": None, "credit_policy": None, "outstanding_credit": None, "long_depression": None,
            "speculative_excess": "excess_alert", "bubble_burst": "excess_alert", "credit_ceiling": None, "sound_finance": None, "banking_reforms": None,
            "intervention": None, "market_conditions": None, "baseline": None, "market_mood": None, "market_tie": None,
            "capital_flight": None, "war_news": None, "financial_centre": None, "blue_chip": "blue_chip", "company_strength": None, **({"leverage": None, "bad_debts": None} if leverage.ON else {}),
            **({"credit_network": None} if leverage.NETWORK else {}),
            **({"debt_service": None} if leverage.NETWORK and leverage.CARRY_ON else {}),  # as credit_block.ON
            **({"lending_standards": None} if cycle.ON else {}),
            **({"exchange": None, "trust": None} if tuning.get("EXCHANGE_ON", 1) else {}),
            **({"renown": None} if renown.ON else {}), **({"hall": None} if hall.ON else {}),
            # their text is in rivals.loc, as their links in centres.FX_LINE
            **({"bear_raid": "rival_raid", "press_campaign": "rival_press"} if centres.RIVAL_ON else {}),
            # its text is in exchanges._quote_loc (exchanges.QUOTE_ON), as the Board's
            **({"quoted_good": None, "board": "lever_quote"} if tuning.get("EXCHANGE_ON", 1) and tuning.get("EXCH_QUOTE_ON", 1) else {}),  # centres.ON; its text is in centres.loc
            # 2026-12-06 the owner approved these eight (concept link sweep); their text is in terms_loc
            "boom": None, "bank_rescue": None, "investor_reaction": None, **({"standing": None} if centres.ON else {}),
            **({"speciality": None, "charter": None} if centres.NAMES_ON else {}), **({"contest": None} if centres.RIVAL_ON else {}),
            **({"great_issue": None} if GREAT_ISSUE else {})}
LEVERAGE_LOC = "" if not leverage.ON else (
    ' concept_spec_leverage: "Credit Leverage"\n concept_spec_leverage_desc: "How much a [concept_country]\'s banks have lent, its [concept_spec_outstanding_credit] '
    "counted in months of [concept_investment_pool] income. "
    + ((f"Borrowing in calm months grows the [concept_spec_credit_network], the more so the more of it, and carrying it costs construction efficiency"
        + (f" past #v {leverage.CARRY_FROM:g}#! months (the Carrying Cost). " if leverage.CARRY else
           " past what the [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_normal$')] lends (the Carrying Cost). " if leverage.CARRY_ANY else
           " under [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_loose$')] credit past what Normal credit lends (the Carrying Cost). ")
        + (f"At the Medium Bank Rate or dearer banks lend only up to #v {leverage.NORMAL_SHARE:.0%}#! of the Lending Limit. A lower rate lends past that and the "
           "[Concept('concept_spec_credit_policy','$concept_spec_credit_policy_loose$')] all the way. " if leverage.NORMAL_SHARE < 1 else "")
        + "\\n\\n") if not leverage.BOOM else
       (f"The more of it, the bigger the bonus, up to {leverage.FULL_TEXT} at #v {leverage.RUIN:g}#! months. The bonus fades during a " if leverage.SMOOTH else
        f"{leverage.TAPER_TEXT.replace('[concept_spec_leverage]', 'it')} The bonus fades during a " if leverage.TAPERED else
        f"Each whole month of it gives #P {leverage.REWARD * 100:+g}%#! [concept_throughput], up to #P {leverage.REWARD * leverage.REWARD_MAX * 100:+g}%#!. The bonus fades during a ")
       + "[concept_spec_financial_panic] and while [concept_spec_bad_debts] remain.\\n\\n")
    + (f"Any amount of it carries some risk, and past #v {leverage.SAFE}#! months it gets risky. " if leverage.RISK < leverage.SAFE else f"Past #v {leverage.SAFE}#! months it gets risky. ") +
    f'A {"$concept_spec_financial_panic$" if leverage.BOOM else "[concept_spec_financial_panic]"} then starts sooner, at a higher [concept_spec_market_confidence], and leaves {"$concept_spec_bad_debts$" if leverage.BOOM else "[concept_spec_bad_debts]"} behind."\n'
    ' concept_spec_bad_debts: "Bad Debts"\n concept_spec_bad_debts_desc: "The losses left on the books of a [concept_country]\'s banks. A [concept_spec_financial_panic] leaves more of them '
    + (f"the further [concept_spec_leverage] is past #v {leverage.SAFE}#! months" if leverage.STRESS_FROM == leverage.SAFE and leverage.STRESS_POW == 1 else
       f"the more [concept_spec_leverage] it catches{'' if leverage.STRESS_FROM == 0 else f' past #v {leverage.STRESS_FROM:g}#! months'}{', steeply' if leverage.STRESS_POW > 1 else ''} #v {leverage.CRUNCH_MAX * leverage.crunch_stress(4):.1f}#! points at #v 4#! months, "
       f"#v {leverage.CRUNCH_MAX * leverage.crunch_stress(8):.1f}#! at #v 8#! and #v {leverage.CRUNCH_MAX * leverage.crunch_stress(leverage.RUIN):.0f}#! at #v {leverage.RUIN:g}#!")
    + ", and a burst of [concept_spec_speculative_excess] leaves whatever "
    "[concept_spec_market_confidence] cannot cover.\\n\\n"
    f"Each point costs #N {leverage.CRUNCH_THROUGHPUT:.1%}#! [concept_throughput], #N {leverage.CRUNCH_INVEST * 100:g}%#! investment and #N {leverage.CRUNCH_BUILD * 100:.1f}%#! construction efficiency. They build up for some months, "
    f"then slowly shrink, and at their worst take about #v {round((leverage.CRUNCH_MAX / leverage.CRUNCH_RAMP + leverage.CRUNCH_MAX / leverage.CRUNCH_FADE) / 12)}#! years to clear, "
    f"or #v {round((leverage.CRUNCH_MAX / leverage.CRUNCH_RAMP + leverage.CRUNCH_MAX / leverage.CRUNCH_FADE_TIGHT) / 12)}#! at the "
    "[Concept('concept_spec_credit_policy','$concept_spec_credit_policy_tight$')]. Banks lend less the more of them there are, "
    # 1.4.1: Lending Standards are named only while they move the line (LAX_BADSTOP is 0: it read 11, 11 and 11)
    + (f"and nothing past #v {leverage.BAD_STOP}#! at Sound [concept_spec_lending_standards], "
       f"#v {leverage.BAD_STOP * (1 - cycle.LAX_BADSTOP):g}#! at the strictest and #v {leverage.BAD_STOP * (1 + cycle.LAX_BADSTOP):g}#! at the most reckless."
       if cycle.LAX_BADSTOP else f"and nothing past #v {leverage.BAD_STOP}#! points.")
    +
    f'\\n\\n#v Lend to the Banks#! does not clear them, but #v Buy Up Bad Loans#! clears {leverage.BAILOUT_CUT:.0%} of them, once while they last."\n')
# the Finance tab's Debt Service (credit_block.py): the Carrying Cost and the price of credit that scales it, with the
# long explanations its tooltips leave out
_R = leverage.RATE
_LOOSE = "[Concept('concept_spec_credit_policy','$concept_spec_credit_policy_loose$')]"
DEBT_SERVICE_LOC = "" if not (leverage.NETWORK and leverage.CARRY_ON) else (
    ' concept_spec_debt_service: "Debt Service"\n concept_spec_debt_service_desc: "The construction efficiency a [concept_country] gives up to carry its '
    "[concept_spec_leverage], as builders and money go into servicing what the banks have lent instead of new works. It is set against what the "
    "[concept_spec_credit_network] gives, and appears on the country as the Carrying Cost.\\n\\n"
    + (f"It costs #N -{leverage.pct(leverage.CARRY, 1)}#! for each month of $concept_spec_leverage$ past #v {leverage.CARRY_FROM:g}#!. " if leverage.CARRY else "")
    + (f"{'It costs' if leverage.CARRY_ANY else f'Under {_LOOSE} it costs'} #N -{leverage.pct(leverage.CARRY_HI, 1)}#! for "
       f"{'each month' if leverage.CARRY_HI_POW == 1 else 'the first month, and steeply more for each month after it,'} past what the [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_normal$')] lends"
       + (f", #v {leverage.NORMAL_SHARE:.0%}#! of the Lending Limit" if leverage.NORMAL_SHARE < 1 else "")
       + (f". Only the Low, Very Low and {_LOOSE} lend past that line." if leverage.CARRY_ANY else
          ". Under Normal or Tight credit there is none." if not leverage.CARRY else ".")
       if leverage.CARRY_HI and leverage.CARRY_HI_FROM < 0 else
       f"Past #v {leverage.CARRY_HI_FROM:g}#! months each month costs #N -{leverage.pct(leverage.CARRY_HI, 1)}#! more." if leverage.CARRY_HI else "")
    + ("\\n\\nAll of it is multiplied by the Price of Credit. Our [concept_spec_credit_policy] sets part of that price, from "
       f"#P x{tuning.get('RATE_PRICE_CHEAP', 0.5):g}#! at the Minimum Bank Rate to #N x{tuning.get('RATE_PRICE_CRISIS', 2.5):g}#! at the Maximum Bank Rate. Credit is also dearer while [concept_spec_market_confidence] is low"
       + (" or [concept_spec_lending_standards] are strict" if _R["RATE_LAX"] and cycle.ON else "")
       + (f", and much dearer during a [concept_spec_financial_panic]" if _R["RATE_PANIC"] else "")
       + (f"{' and' if _R['RATE_PANIC'] else ', and much dearer'} for #v {tuning.get('AFTER_MONTHS', 0)}#! months after one" if _R["RATE_AFTER"] and tuning.get("AFTER_MONTHS", 0) else "")
       + ". It is cheaper while confidence is high" + (" or banks lend freely" if _R["RATE_LAX"] and cycle.ON else "") + "."
       + (f" An [concept_spec_exchange] that is Distrusted pays #N x{1 + _R['RATE_TRUST_LO']:.2f}#!, Doubted #N x{1 + _R['RATE_TRUST_LO'] / 2:.2f}#!, "
          f"Respected #P x{1 - _R['RATE_TRUST_HI'] / 2:.2f}#! and Trusted #P x{1 - _R['RATE_TRUST_HI']:.2f}#!."
          if (_R["RATE_TRUST_LO"] or _R["RATE_TRUST_HI"]) and tuning.get("EXCHANGE_ON", 1) else "")
       if leverage.CARRY_RATE else "")
    + "\\n\\nIt falls as loans are paid off"
    + (", and ends once $concept_spec_leverage$ is back under what the Medium Bank Rate lends" if leverage.CARRY_HI and leverage.CARRY_HI_FROM < 0 and not leverage.CARRY else "")
    + '."\n')
# cycle.py's spec_lax: what the banks' care does and what moves it
LENDING_LOC = "" if not cycle.ON else (
    ' concept_spec_lending_standards: "Lending Standards"\n concept_spec_lending_standards_desc: "How '
    f'carefully a [concept_country]\'s banks lend, from #v {cycle.LAX_WORDS[0]}#! through {", ".join(f"#v {w}#!" for w in cycle.LAX_WORDS[1:-2])} '
    f'and #v {cycle.LAX_WORDS[-2]}#! to #v {cycle.LAX_WORDS[-1]}#!. '
    "Laxer banks lend more into the [concept_investment_pool] and put more of it into [Concept('concept_spec_boom','$concept_spec_booms|q$')], so booms end harder, a [concept_spec_financial_panic] calls back more of their loans and a [concept_spec_bank_rescue] costs more."
    f"\\n\\nBanks get a little laxer each month without a [concept_spec_financial_panic] or [concept_spec_bad_debts], going from #v {cycle.LAX_WORDS[0]}#! to #v {cycle.LAX_WORDS[-1]}#! "
    f"in about #v {cycle.LAX_QUIET_YEARS}#! quiet years. A dear [concept_spec_credit_policy] slows this and brings lax banks back toward #v Sound#!, and the Maximum Bank Rate stops it. While [concept_spec_bad_debts] sit on their books they grow stricter, "
    "faster at a dear Bank Rate. They also get stricter when a boom ends and when a $concept_spec_financial_panic$ ends, "
    'though only half as much if the government rescued them."\n')


def definitions():
    out = []
    for name, slot in CONCEPTS.items():
        tex = icons.path(icons.CONCEPT_ICON[name])
        out.append(f'concept_spec_{name} = {{\n\ttexture = "{tex}"\n}}\n' if tex else f"concept_spec_{name} = {{}}\n")
    return "\n".join(out)


# severity (generate.UNWINDS) -> concept, the interest a boom must peak at, the interest it falls to
ENDINGS = {1: ("correction", "Correction", "Keen", "Doubtful"), 2: ("bust", "Bust", "Eager", "Doubtful"),
           3: ("collapse", "Collapse", "Feverish", "Fleeing")}


def boom_end_loc(k, mc):
    """Boom Ending, and one concept per ending, as vanilla's concepts read: what it is, then what it does."""
    rate = {sev: r for sev, _, _, r, _ in k["UNWINDS"]}
    how = {1: "a little", 2: f"more, about #v {rate[2] / rate[1]:g}#! times as much as a $concept_spec_correction$ after the same boom",
           3: f"sharply, about #v {rate[3] / rate[1]:.0f}#! times as much as a [concept_spec_correction] after the same boom"}
    rank = {1: "The mildest [concept_spec_boom_end]", 2: "A harsher [concept_spec_boom_end] than a [concept_spec_correction]",
            3: "The worst [concept_spec_boom_end]"}
    fall = {1: "falls back to", 2: "falls back to", 3: "falls all the way to"}
    cond = {1: "", 2: " and its price has fallen below where the boom began", 3: " and its price has fallen well below where the boom began"}
    techs = " and ".join(f"[GetTechnology('{t}').GetName]" for t in companies.TIE_TECHS)
    after = {3: " If the $concept_good$ is a big part of the [concept_market]'s trade, it can also set off a [concept_spec_financial_panic]."}
    out = (f' concept_spec_boom_end: "Boom Ending"\n concept_spec_boom_ends: "Boom Endings"\n'
           f' concept_spec_boom_end_desc: "A [concept_spec_boom] ends when [concept_spec_investor_interest] in a [concept_good] drops back after a rise. '
           f'The higher it peaked, the harder it falls. A peak at #v Keen#! ends in a [concept_spec_correction], one at #v Eager#! '
           f'in a [concept_spec_bust], and one at #v Feverish#! in a [concept_spec_collapse].'
           f'\\n\\nIt lowers [{mc}], more for bigger booms and for $concept_goods$ that are a bigger part of the [concept_market]\'s trade. '
           f'Investors then stay away while the $concept_good$ recovers, and if a [concept_company] makes it, that industry loses '
           f'[concept_throughput].\\n\\nThe peak fades a little each month, so a boom that cools slowly ends more gently, '
           f'or with no $concept_spec_boom_end$ at all.\\n\\nA boom whose price only falls back to where it began, as new '
           f'supply meets the demand, ends in a [concept_spec_correction] at most. Only a price that falls well below that '
           f'can end in a [concept_spec_collapse]."\n')
    for sev, (key, name, peak, low) in ENDINGS.items():
        days = companies.UNWIND[sev][1]
        span = "a year" if days == 365 else f"#v {days}#! days"
        out += (f' concept_spec_{key}: "{name}"\n'
                f' concept_spec_{key}_desc: "{rank[sev]}. It happens when '
                f'[concept_spec_investor_interest] in a [concept_good] that peaked at #v {peak}#! {fall[sev]} #v {low}#!{cond[sev]}.'
                f'\\n\\nIt lowers [{mc}] {how[sev]}, and investors stay away from the $concept_good$ for '
                f'#v {k["GLUT_MONTHS"][sev]}#! months. If a [concept_company] makes it, that industry loses '
                f'#N {-companies.COMPANY_BUST * companies.UNWIND[sev][0] * 100:g}%#! [concept_throughput] for {span}, '
                f'#N {companies.TIE_PER_TECH:.0%}#! more for each of {techs} researched.{after.get(sev, "")}"\n')
    return out


def companies_loc():
    """Blue Chip and Company Strength (design_companies.md), read from the honour and the Companies rows."""
    import bluechips as bc
    cos = "[Concept('concept_company','$concept_companies$')]"
    at = f"#v {companies.BLUE_PROSPER:g}#! [concept_prosperity]"
    pool = dict(bc.INDEX)["state_capitalists_investment_pool_contribution_add"] * 100
    return (' concept_spec_blue_chip: "Blue Chip"\n concept_spec_blue_chips: "Blue Chips"\n'
            f' concept_spec_blue_chip_desc: "A star [concept_company] that has held {at} or more for #v {companies.BLUE_MONTHS:g}#! months in a row. '
            f"One month below resets the climb. It loses the status after #v {companies.BLUE_LOSE:g}#! months in a row below, or after one "
            f"while #N Fragile#!, which a {'[concept_spec_bear_raid]' if centres.RIVAL_ON else 'Bear Raid'} against us causes for a year. A [concept_country] that leaves the market economy keeps none.\\n\\n"
            f"Each one adds #v {companies.BLUE_BONUS:g}#! to our [concept_spec_company_strength], cuts the [concept_spec_market_confidence] lost when booms end and "
            f"in [Concept('concept_spec_foreign_panic','$concept_spec_foreign_panics$')] by #P {bc.SHELTER * 100:.0f}%#!, adds #P {bc.DIVIDEND / 1.2:.1f}#! [concept_spec_exchange] [concept_spec_trust] a year, moves our [concept_spec_exchange] "
            f"{'[Concept(' + chr(39) + 'concept_spec_contest' + chr(39) + ',' + chr(39) + '$concept_spec_contests|q$' + chr(39) + ')]' if centres.RIVAL_ON else 'contests'} #P +{bc.PULL_MONTH:.2f}#! a month, and raises the Capitalists' [concept_investment_pool] contribution by #P {pool:.1f}%#!. Up to "
            f"#v {bc.CAP}#! count. Losing one costs #N {bc.FALL_TRUST / 1.2:.1f}#! "
            f"[concept_spec_exchange] trust and #N {bc.FALL_CONF}#! [concept_spec_market_confidence].\\n\\n"
            f"If ours is the world's most prosperous, it is Company of the Year, worth #P {bc.COTY_TRUST / 1.2:.1f}#! [concept_spec_exchange] trust and "
            f'#P {bc.COTY_PRESTIGE:.0%}#! [concept_prestige] for a year."\n'
            ' concept_spec_company_strength: "Company Strength"\n'
            f" concept_spec_company_strength_desc: \"How strong a [concept_country]'s {cos} are, all together. Each company adds its [concept_prosperity] "
            f"divided by #v {centres.CO_STRENGTH:g}#!, so one at #v 100#! adds #v {100 / centres.CO_STRENGTH:g}#!, and each [concept_spec_blue_chip] adds "
            f'#v {companies.BLUE_BONUS:g}#! more. The strongest [concept_country] can claim Home of Great Companies as a speciality of its '
            '[concept_spec_exchange]."\n')


def terms_loc(k):
    """Boom, Bank Rescue, Investor Reaction, Standing, Speciality, Charter, Contest and Great Issue, each read from the
    constants the mechanic uses."""
    c = centres
    link = lambda key, plural=None: (f"[Concept('concept_spec_{key}','$concept_spec_{plural}|q$')]" if plural else f"[concept_spec_{key}]") if key in CONCEPTS else ""
    tech = lambda t: f"[GetTechnology('{t}').GetName]"
    pct = lambda x: f"{x * 100:g}%"
    # booming (generate.HOT_HYPE) against the interest words' cuts: Keen from RISING_HYPE, Eager from EAGER_HYPE
    hot = ("reaches #v Eager#!" if k["HOT_HYPE"] >= k["EAGER_HYPE"] else
           "runs high in #v Keen#!" if k["HOT_HYPE"] > k["RISING_HYPE"] else "reaches #v Keen#!")
    out = (' concept_spec_boom: "Boom"\n concept_spec_booms: "Booms"\n'
           f' concept_spec_boom_desc: "A run of rising [concept_spec_investor_interest] in a [concept_good]. Once interest {hot} the good is booming. '
           "Each month it lifts [concept_spec_market_confidence], more the bigger its share of the [concept_market]'s trade, and the banks lend "
           "new money into it.\\n\\nWhen interest drops back, the boom ends in a [concept_spec_boom_end], and the higher it peaked, the harder it ends.\"\n"
           ' concept_spec_bank_rescue: "Bank Rescue"\n'
           f' concept_spec_bank_rescue_desc: "Lending to a [concept_country]\'s banks with #v Lend to the Banks#! to end a [concept_spec_financial_panic] sooner, '
           f"once per panic, once {tech('banking')} is researched. The panic then ends within #v {k['RESCUE_MONTHS_PRIVATE']}#! months, or "
           f"#v {k['RESCUE_MONTHS']}#! with {tech('central_banking')}, its penalties for the months left are cut by #P {1 - k['RESCUE_CUT']:.0%}#!, "
           f"and [concept_spec_market_confidence] rises by #P {k['RESCUE_CONF']}#!.\\n\\nIt costs about #v {pct(k['RESCUE_COST_PRIVATE'])}#! of [concept_gdp], "
           f"or #v {pct(k['RESCUE_COST'])}#! with {tech('central_banking')}, more the longer the panic has left to run"
           + (". It does not clear [concept_spec_bad_debts]" if leverage.ON else "") + '."\n'
           ' concept_spec_investor_reaction: "Investor Reaction"\n'
           " concept_spec_investor_reaction_desc: \"How strongly investors react to a change in a [concept_good]'s price. The stronger it is, the faster "
           "[concept_spec_investor_interest] follows the price up or down.\\n\\nThe economic system law sets it. "
           + (f"The [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_tight$')] makes it #v x{k['STANCE_HYPE']['tight']:g}#!, and "
              f"[Concept('concept_spec_credit_policy','$concept_spec_credit_policy_loose$')] #v x{k['STANCE_HYPE']['loose']:g}#! to rising prices. "
              if k["STANCE_HYPE"]["tight"] != 1 else
              f"The [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_loose$')] makes it #v x{k['STANCE_HYPE']['loose']:g}#! to rising prices. ")
           + f"{tech('joint_stock_companies')} raises it, and a market with few $building_financial_district$ reacts less. "
           f"A #v Buoyant#! [concept_spec_market_confidence] strengthens the reaction to rising prices and a #v Wary#! one weakens it"
           + (f", and an [concept_spec_exchange] strengthens it more at each {link('standing')}, up to #v {c.HYPE[3] - 1:+.0%}#! at #v World Centre#!" if c.ON else "")
           + '."\n')
    if c.ON:
        crunch = " It cannot rise while [concept_spec_bad_debts] remain." if c.CRUNCH else ""
        out += (' concept_spec_standing: "Standing"\n'
                " concept_spec_standing_desc: \"How far the name of a [concept_country]'s [concept_spec_exchange] reaches, from #v Provincial#! through "
                f"#v National#! and #v International#! to #v World Centre#!. It reaches #v National#! at #v {c.NATIONAL:g}%#! of the world's top three scores "
                f"or #v {c.REG_NATIONAL:g}%#! of its region's leader, or with a place among the [Concept('concept_spec_financial_centre','$concept_spec_financial_centres$')]. "
                f"#v International#! needs a top #v {c.PLACES}#! place or first in its region, and {tech('stock_exchange')}. #v World Centre#! needs a top "
                f"#v {c.WORLD_PLACES}#! place and {tech('central_banking')}, and is kept only while it holds one.{crunch}\\n\\n"
                f"Each Standing above #v Provincial#! raises [concept_spec_investor_reaction] to rising prices, from #v {c.HYPE[1] - 1:+.0%}#! at "
                f"#v National#! to #v {c.HYPE[3] - 1:+.0%}#! at #v World Centre#!"
                + (f", and makes room for one more {link('speciality')} and more {link('contest', 'contests')}" if c.RIVAL_ON else
                   f", and makes room for one more {link('speciality')}" if c.NAMES_ON else "")
                + '. From #v International#! the Exchange receives [concept_spec_capital_flight] from panics abroad."\n')
    if c.NAMES_ON:
        renown_on = "renown" in CONCEPTS
        out += (' concept_spec_speciality: "Speciality"\n concept_spec_specialities: "Specialities"\n'
                f' concept_spec_speciality_desc: "One of the #v {len(c.NAMES)}#! Paths to Renown a [concept_spec_exchange] can pursue, such as '
                f"#v {c.TITLE['price']}#! or #v {c.TITLE['harbour']}#!. Each brings gains and at least one cost, and gives more the higher the "
                "Exchange places among those pursuing the same path. Every Exchange of #v National#! [concept_spec_standing] or higher is ranked "
                f"on each path it pursues every month.\\n\\nAn Exchange holds #v {c.PURSUE_BASE}#! at #v Provincial#! Standing and one more for each "
                f"Standing above, to #v {c.PURSUE_TOP}#!."
                + (f" Taking one up costs #v {__import__('renown').COST_SPECIALITY}#! [concept_spec_renown]." if renown_on else "")
                + f" It takes #v {c.PURSUE_MONTHS}#! months to reach full strength and cannot be dropped for #v {c.PURSUE_LOCK}#! years. "
                f'Each other speciality held lowers the Exchange\'s score on every path by #N {1 - c.PURSUE_COST:.0%}#!."\n'
                ' concept_spec_charter: "Charter"\n concept_spec_charters: "Charters"\n'
                " concept_spec_charter_desc: \"The promise a [concept_country]'s [concept_spec_exchange] makes to the world about the business it means "
                f"to do, one of #v {len(c.CHARTERS)}#! from the #v {c.CHARTERS[c.CH[0]][0]}#! to the #v {c.CHARTERS[c.CH[-1]][0]}#!. Each brings its "
                f"own gains and costs, names two [Concept('concept_spec_speciality','$concept_spec_specialities|q$')] whose races the Exchange enters "
                f"with #P +{c.SIGNATURE_BOOST:.0%}#! to its score, and bars a third.\\n\\nThe first charter is granted free. Changing it costs "
                f"#N {c.CHARTER_COST:.0%}#! of its [concept_spec_trust]"
                + (f" and #v {__import__('renown').COST_CHARTER}#! [concept_spec_renown]" if renown_on else "")
                + f', and it cannot change again for #v {c.CHARTER_LOCK}#! years."\n')
    if c.RIVAL_ON:
        import rivals as rv
        out += (' concept_spec_contest: "Contest"\n concept_spec_contests: "Contests"\n'
                " concept_spec_contest_desc: \"A struggle for [concept_spec_trust] between one [concept_spec_exchange] and another, apart from "
                f"diplomatic rivalries. It starts at #v {rv.EVEN}#! and settles after #v {rv.ROUND}#! years, at #v 100#! if all ours and #v 0#! if all theirs. "
                "Each month the gap between the two scores moves it, and actions such as a [concept_spec_bear_raid] or a [concept_spec_press_campaign] "
                "push it further.\\n\\nA win takes $concept_spec_trust$ from the loser, and a decisive win also draws part of their "
                f"[concept_investment_pool] income for a time. Each contest costs #N {rv.UPKEEP[0]}#! to #N {rv.UPKEEP[-1]}#! influence in upkeep. "
                f"An Exchange may run #v {rv.CONTESTS[0]}#! at #v Provincial#! [concept_spec_standing], up to #v {rv.CONTESTS[-1]}#! at #v World Centre#!.\"\n")
    if GREAT_ISSUE:
        out += (' concept_spec_great_issue: "Great Issue"\n concept_spec_great_issues: "Great Issues"\n'
                f" concept_spec_great_issue_desc: \"Shares in a [concept_spec_quoted_good] sold on the floor of a [concept_country]'s [concept_spec_exchange] "
                f"for #v {levers.ISSUE_MONTHS // 12}#! years, while the good runs #v Eager#! or hotter. While it runs, the Exchange's score rises by up to "
                f"#P {levers.ISSUE_SCORE - 1:+.0%}#!, the more the bigger the good's share of the [concept_market]'s trade, and the [Concept('concept_interest_group','$concept_interest_groups$')] "
                "that favor the good approve and those that oppose it disapprove.\\n\\nWhen its boom ends, the banks' loans in it hurt "
                f"#N x{levers.ISSUE_EXPO:g}#! as much and the [concept_spec_trust] won or lost counts #v x{levers.ISSUE_TRUST:g}#!. Only one runs at a time, "
                f'at least #v {levers.COOL_MONTHS // 12}#! year apart."\n')
    return out


def loc(k):
    goods = "[Concept('concept_good','$concept_goods$')]"
    buildings = "[Concept('concept_building','$concept_buildings$')]"
    mc = "concept_spec_market_confidence"
    # the refit: euphoria from EUPHORIA_FROM up, and the slow climb out of a slump under CONF_RECOVER_LOW_BELOW (generate.py)
    euph_parts = ([f"booms lift it #P x{k['EUPHORIA_BOOM']:g}#! as much"] if k.get("EUPHORIA_BOOM", 1) != 1 else []) + \
        (["it drifts back down " + ("more slowly" if k["EUPHORIA_DRIFT"] < 1 else "faster")] if k.get("EUPHORIA_DRIFT", 1) != 1 else [])
    euphoria = ((f"\\n\\nAbove #v {k['EUPHORIA_FROM']:g}#! euphoria takes hold, so {' and '.join(euph_parts)}."
                 if k.get("EUPHORIA_BOOM", 1) != 1 or k.get("EUPHORIA_DRIFT", 1) != 1 else "")
                + (f"{'' if k.get('EUPHORIA_BOOM', 1) != 1 or k.get('EUPHORIA_DRIFT', 1) != 1 else chr(92) + 'n' + chr(92) + 'n'}"
                   f"{' ' if k.get('EUPHORIA_BOOM', 1) != 1 or k.get('EUPHORIA_DRIFT', 1) != 1 else ''}Below #v {k['CONF_RECOVER_LOW_BELOW']:g}#! a slump sets in, and it climbs back more slowly."
                   if k.get("CONF_RECOVER_LOW", 1) != 1 else ""))
    return f""" concept_spec_market_confidence: "Market Confidence"
 concept_spec_market_confidence_desc: "How investors feel about a [concept_country]'s [concept_market], from #v 0#! to #v 100#!. Fear slows investment and makes [concept_loans] cost more, while greed speeds investment up.\\n\\nIt rises with booming {goods} and falls with [Concept('concept_spec_boom_end','$concept_spec_boom_ends$')], [Concept('concept_spec_foreign_panic','$concept_spec_foreign_panics$')], [Concept('concept_diplomatic_play','$concept_diplomatic_plays$')] and [concept_war]. Booms and their endings move it more where $building_financial_district$ make up more of the economy, and less where $building_manor_house$ outnumber them.\\n\\nAbove #v {k['CREDIT_FROM']}#! banks lend into the [concept_investment_pool]. At #v {k['MANIA']}#! or more a [concept_spec_speculative_mania] begins, and below #v {k['PANIC']}#! a [concept_spec_financial_panic] begins{". High [concept_spec_leverage] raises that line, and few $building_financial_district$ lower it a little" if leverage.ON else ""}.{euphoria}"
 concept_spec_speculative_mania: "Speculative Mania"
 concept_spec_speculative_mania_desc: "A [concept_market] gone wild with greed. It lasts while [{mc}] is #v {k['MANIA']}#! or more. Banks lend most freely into the [concept_investment_pool], but every [concept_spec_boom_end] costs more $concept_spec_market_confidence$.\\n\\nA long or very high mania helps [Concept('concept_political_movement','$concept_political_movements$')] that want [GetLawType('law_laissez_faire').GetName] for some years after."
 concept_spec_financial_panic: "Financial Panic"
 concept_spec_financial_panics: "Financial Panics"
 concept_spec_financial_panic_desc: "A crash, when investors flee and the banks pull their money back. It begins when [{mc}] falls below #v {k['PANIC']}#!.{' Past #v ' + str(leverage.SAFE) + '#! months of [concept_spec_leverage] that line rises, up to #v ' + format(k['PANIC'] + leverage.PANIC_SPAN + leverage.PANIC_AT_TOP, 'g') + '#!, and the panic lasts longer and cuts deeper into [concept_private_construction], stopping it entirely at #v ' + str(leverage.DANGER) + '#! months.' if leverage.ON else ''}{' With few $building_financial_district$ the line drops, down to #v ' + str(k['PANIC'] - k['PANIC_SHALLOW']) + '#!.' if k['PANIC_SHALLOW'] else ''}\\n\\nWhile it lasts, every building but the government's has less [concept_throughput], fewer taxes are collected and the [concept_treasury] pays each week to help the jobless. [concept_private_construction] and investment slow, [Concept('concept_company','$concept_companies$')] get a smaller $concept_throughput$ bonus, some investors turn [Concept('concept_radical','$concept_radicals$')], and the banks pull [concept_spec_outstanding_credit] back from the [concept_investment_pool].\\n\\nThe panic spreads to each tied [concept_country] as a [concept_spec_foreign_panic], and money flees to calm [Concept('concept_great_power','$concept_great_powers$')]. Afterward, [Concept('concept_political_movement','$concept_political_movements$')] against [GetLawType('law_laissez_faire').GetName] gain support for some years."
 concept_spec_foreign_panic: "Foreign Panic"
 concept_spec_foreign_panics: "Foreign Panics"
 concept_spec_foreign_panic_desc: "A panic abroad that spills over into a [concept_market]. When a [concept_spec_financial_panic] starts in a [concept_country] tied to ours, our [{mc}] drops, more the closer the tie.\\n\\nCountries are tied by a shared [concept_market], one being the other's subject, investment rights, heavy trade, a government loan between them, or one owning part of the other's economy. [GetLawType('law_free_trade').GetName] makes trade ties stronger and other trade policies make them weaker, while an [concept_embargo] cuts the trade tie."
{boom_end_loc(k, mc)} concept_spec_investor_interest: "Investor Interest"
 concept_spec_investor_interest_desc: "How keen investors are on the {buildings} that make a [concept_good], from #v Fleeing#! to #v Feverish#!. It rises while the [concept_market_price] is above its long-run average, and falls while it is below.\\n\\nThose buildings' [concept_throughput] follows it, from #N {companies.INTEREST_THROUGHPUT[1]:+g}%#! at #v Fleeing#! up to #P {companies.INTEREST_THROUGHPUT[6]:+g}%#! at #v Feverish#!, and so does the [concept_prosperity] of [Concept('concept_company','$concept_companies$')] making the $concept_good$. A booming $concept_good$ raises [{mc}], and when interest drops back the [concept_spec_boom] ends in a [concept_spec_boom_end]."
 concept_spec_investor_sentiment: "Investor Sentiment"
 concept_spec_investor_sentiment_desc: "How investors judge a [concept_good] after a long run of prices. When its [concept_market_price] stays #v {sent.PREMIUM:.0%}#! or more above its [concept_base_price] for about #v {sent.QUALIFY}#! months, investors may come to #v Favor#! it. When it stays that far below, they may #v Shun#! it. Either lasts #v {sent.MONTHS}#! months.\\n\\nA #v Favored#! good gains [concept_spec_investor_interest] and a #v Shunned#! one loses it, starting from #v {sent.BONUS:.0%}#! and more the further the price is from its $concept_base_price$, and the larger the good's share of our [concept_market]. A high [{mc}] strengthens Favor and softens Shunning, and a low one does the reverse. It fades over the last #v {sent.FADE_FROM}#! months, and the good's producers get #v {sent.TP_SHARE:.0%}#! of it as [concept_throughput]."
 concept_spec_credit_policy: "Bank Rate"
 concept_spec_credit_policy_tight: "Maximum Bank Rate"
 concept_spec_credit_policy_steep: "Very High Bank Rate"
 concept_spec_credit_policy_dear: "High Bank Rate"
 concept_spec_credit_policy_normal: "Medium Bank Rate"
 concept_spec_credit_policy_easy: "Low Bank Rate"
 concept_spec_credit_policy_cheap: "Very Low Bank Rate"
 concept_spec_credit_policy_loose: "Minimum Bank Rate"
 concept_spec_credit_policy_desc: "The price our central bank sets on money, once [GetTechnology('central_banking').GetName] is researched. It has seven levels, from the $concept_spec_credit_policy_loose$ of #v {k['RATE_PCT']['loose']}%#! through the $concept_spec_credit_policy_normal$ of #v {k['RATE_PCT']['normal']}%#! to the $concept_spec_credit_policy_tight$ of #v {k['RATE_PCT']['tight']}%#!.\\n\\nA cheaper rate has banks lend more into the [concept_investment_pool] and makes debt cheaper to carry, which adds to [concept_spec_outstanding_credit]. A dearer rate slows lending, pays loans off, cools [concept_spec_speculative_excess] and pulls [{mc}] down when it runs high, but draws more [concept_spec_capital_flight] from panics abroad.\\n\\nLoans we make to foreign governments charge our Bank Rate and a premium for the borrower's credit rating, fixed when they are made. At the $concept_spec_credit_policy_tight$ only our treasury lends abroad.\\n\\nMoving one level in a month is a measured move. Each level skipped on the way up costs #N {k['RATE_FRIGHT']:g}#! [{mc}], as a sharp rise frightens the market. Cuts cost nothing, and neither does any move during a [concept_spec_financial_panic]."
{LEVERAGE_LOC}{DEBT_SERVICE_LOC}{LENDING_LOC}{companies_loc()} concept_spec_outstanding_credit: "Outstanding Credit"
 concept_spec_outstanding_credit_desc: "Money the banks have lent into the [concept_investment_pool] and not yet got back. Banks lend while [{mc}] is above #v {k['CREDIT_FROM']}#!, up to a Lending Limit of #v {leverage.SAFE}#! months of pool income. [GetTechnology('{leverage.LADDER_TECHS[0]}').GetName] adds #v {leverage.LADDER_STEPS[0]}#! months, and [GetTechnology('{leverage.LADDER_TECHS[1]}').GetName] and [GetTechnology('{leverage.LADDER_TECHS[2]}').GetName] add #v {leverage.LADDER_STEPS[1]}#! each.\\n\\nA little is paid back from the pool each month, and much more under [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_tight|q$')]. When a [concept_spec_financial_panic] starts, the banks pull part of it back."
 concept_spec_credit_ceiling: "Credit Ceiling"
{terms_loc(k)} concept_spec_credit_ceiling_desc: "The most a [concept_country]'s banks lend into the [concept_investment_pool] in one month, #v {k['CREDIT_CEILING']:.0%}#! of a month of pool income. However high [{mc}] runs and however loose credit is, no more is lent in a month. It is apart from the Lending Limit, which caps all of the [concept_spec_outstanding_credit]."
"""
