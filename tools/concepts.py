"""Game concepts for the mod's own terms: hoverable [concept_spec_x] links and entries in the concept browser."""
import centres
import companies
import cycle
import investor_sentiment as sent
import icons
import hall
import leverage
import renown
import tuning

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
            **({"quoted_good": None, "board": "lever_quote"} if tuning.get("EXCHANGE_ON", 1) and tuning.get("EXCH_QUOTE_ON", 1) else {})}  # centres.ON; its text is in centres.loc
LEVERAGE_LOC = "" if not leverage.ON else (
    ' concept_spec_leverage: "Credit Leverage"\n concept_spec_leverage_desc: "How much a [concept_country]\'s banks have lent, its [concept_spec_outstanding_credit] '
    "counted in months of [concept_investment_pool] income. "
    + ((f"Borrowing in calm months grows the [concept_spec_credit_network], the more so the more of it, and carrying it costs construction efficiency"
        + (f" past #v {leverage.CARRY_FROM:g}#! months (the Carrying Cost). " if leverage.CARRY else
           " past what [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_normal|q$')] lends (the Carrying Cost). " if leverage.CARRY_ANY else
           " under [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_loose$')] credit past what Normal credit lends (the Carrying Cost). ")
        + (f"Under Normal credit banks lend only up to #v {leverage.NORMAL_SHARE:.0%}#! of the Lending Limit. Only "
           "[Concept('concept_spec_credit_policy','$concept_spec_credit_policy_loose$')] credit lends all the way. " if leverage.NORMAL_SHARE < 1 else "")
        + "\\n\\n") if not leverage.BOOM else
       (f"The more of it, the bigger the bonus, up to {leverage.FULL_TEXT} at #v {leverage.RUIN:g}#! months. The bonus fades during a " if leverage.SMOOTH else
        f"{leverage.TAPER_TEXT.replace('[concept_spec_leverage]', 'it')} The bonus fades during a " if leverage.TAPERED else
        f"Each whole month of it gives #P {leverage.REWARD * 100:+g}%#! [concept_throughput], up to #P {leverage.REWARD * leverage.REWARD_MAX * 100:+g}%#!. The bonus fades during a ")
       + "[concept_spec_financial_panic] and while [concept_spec_bad_debts] remain.\\n\\n")
    + f"Past #v {leverage.SAFE}#! months it gets risky. "
    f'A {"$concept_spec_financial_panic$" if leverage.BOOM else "[concept_spec_financial_panic]"} then starts sooner, at a higher [concept_spec_market_confidence], and leaves {"$concept_spec_bad_debts$" if leverage.BOOM else "[concept_spec_bad_debts]"} behind."\n'
    ' concept_spec_bad_debts: "Bad Debts"\n concept_spec_bad_debts_desc: "The losses left on the books of a [concept_country]\'s banks. A [concept_spec_financial_panic] leaves more of them '
    + (f"the further [concept_spec_leverage] is past #v {leverage.SAFE}#! months" if leverage.STRESS_FROM == leverage.SAFE and leverage.STRESS_POW == 1 else
       f"the more [concept_spec_leverage] it catches past #v {leverage.STRESS_FROM:g}#! months{', steeply' if leverage.STRESS_POW > 1 else ''} #v {leverage.CRUNCH_MAX * leverage.crunch_stress(4):.1f}#! points at #v 4#! months, "
       f"#v {leverage.CRUNCH_MAX * leverage.crunch_stress(8):.1f}#! at #v 8#! and #v {leverage.CRUNCH_MAX * leverage.crunch_stress(leverage.RUIN):.0f}#! at #v {leverage.RUIN:g}#!")
    + ", and a burst of [concept_spec_speculative_excess] leaves whatever "
    "[concept_spec_market_confidence] cannot cover.\\n\\n"
    f"Each point costs #N {leverage.CRUNCH_THROUGHPUT:.1%}#! [concept_throughput], #N {leverage.CRUNCH_INVEST * 100:g}%#! investment and #N {leverage.CRUNCH_BUILD * 100:.1f}%#! construction efficiency. They build up for some months, "
    f"then slowly shrink, and at their worst take about #v {round((leverage.CRUNCH_MAX / leverage.CRUNCH_RAMP + leverage.CRUNCH_MAX / leverage.CRUNCH_FADE) / 12)}#! years to clear, "
    f"or #v {round((leverage.CRUNCH_MAX / leverage.CRUNCH_RAMP + leverage.CRUNCH_MAX / leverage.CRUNCH_FADE_TIGHT) / 12)}#! under "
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
       f"{'each month' if leverage.CARRY_HI_POW == 1 else 'the first month, and steeply more for each month after it,'} past what [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_normal|q$')] lends"
       + (f", #v {leverage.NORMAL_SHARE:.0%}#! of the Lending Limit" if leverage.NORMAL_SHARE < 1 else "")
       + (f", whatever the credit policy. Only {_LOOSE} credit lends past that line." if leverage.CARRY_ANY else
          ". Under Normal or Tight credit there is none." if not leverage.CARRY else ".")
       if leverage.CARRY_HI and leverage.CARRY_HI_FROM < 0 else
       f"Past #v {leverage.CARRY_HI_FROM:g}#! months each month costs #N -{leverage.pct(leverage.CARRY_HI, 1)}#! more." if leverage.CARRY_HI else "")
    + ("\\n\\nAll of it is multiplied by the Price of Credit. Credit is dearer while [concept_spec_market_confidence] is low"
       + (" or [concept_spec_lending_standards] are strict" if _R["RATE_LAX"] and cycle.ON else "")
       + (f", and much dearer during a [concept_spec_financial_panic]" if _R["RATE_PANIC"] else "")
       + (f"{' and' if _R['RATE_PANIC'] else ', and much dearer'} for #v {tuning.get('AFTER_MONTHS', 0)}#! months after one" if _R["RATE_AFTER"] and tuning.get("AFTER_MONTHS", 0) else "")
       + ". It is cheaper while confidence is high" + (" or banks lend freely" if _R["RATE_LAX"] and cycle.ON else "") + "."
       + (f" An [concept_spec_exchange] that is Distrusted pays #N x{1 + _R['RATE_TRUST_LO']:.2f}#!, Doubted #N x{1 + _R['RATE_TRUST_LO'] / 2:.2f}#!, "
          f"Respected #P x{1 - _R['RATE_TRUST_HI'] / 2:.2f}#! and Trusted #P x{1 - _R['RATE_TRUST_HI']:.2f}#!."
          if (_R["RATE_TRUST_LO"] or _R["RATE_TRUST_HI"]) and tuning.get("EXCHANGE_ON", 1) else "")
       if leverage.CARRY_RATE else "")
    + "\\n\\nIt falls as loans are paid off"
    + (", and ends once $concept_spec_leverage$ is back under what Normal credit lends" if leverage.CARRY_HI and leverage.CARRY_HI_FROM < 0 and not leverage.CARRY else "")
    + '."\n')
# cycle.py's spec_lax: what the banks' care does and what moves it
LENDING_LOC = "" if not cycle.ON else (
    ' concept_spec_lending_standards: "Lending Standards"\n concept_spec_lending_standards_desc: "How '
    f'carefully a [concept_country]\'s banks lend, from #v {cycle.LAX_WORDS[0]}#! through {", ".join(f"#v {w}#!" for w in cycle.LAX_WORDS[1:-2])} '
    f'and #v {cycle.LAX_WORDS[-2]}#! to #v {cycle.LAX_WORDS[-1]}#!. '
    "Laxer banks lend more into the [concept_investment_pool] and put more of it into booms, so booms end harder, a [concept_spec_financial_panic] calls back more of their loans and a Bank Rescue costs more."
    f"\\n\\nUnder Normal or [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_loose|q$')], banks get a little laxer each month without a [concept_spec_financial_panic] or [concept_spec_bad_debts], going from #v {cycle.LAX_WORDS[0]}#! to #v {cycle.LAX_WORDS[-1]}#! "
    f"in about #v {cycle.LAX_QUIET_YEARS}#! quiet years. Under Tight Credit, quiet months bring lax banks back toward #v Sound#!. While [concept_spec_bad_debts] sit on their books they grow stricter, "
    "faster under Tight Credit. They also get stricter when a boom ends and when a $concept_spec_financial_panic$ ends, "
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
           f' concept_spec_boom_end_desc: "A boom ends when [concept_spec_investor_interest] in a [concept_good] drops back after a rise. '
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
            f"contests #P +{bc.PULL_MONTH:.2f}#! a month, and raises the Capitalists' [concept_investment_pool] contribution by #P {pool:.1f}%#!. Up to "
            f"#v {bc.CAP}#! count. Losing one costs #N {bc.FALL_TRUST / 1.2:.1f}#! "
            f"[concept_spec_exchange] trust and #N {bc.FALL_CONF}#! [concept_spec_market_confidence].\\n\\n"
            f"If ours is the world's most prosperous, it is Company of the Year, worth #P {bc.COTY_TRUST / 1.2:.1f}#! [concept_spec_exchange] trust and "
            f'#P {bc.COTY_PRESTIGE:.0%}#! [concept_prestige] for a year."\n'
            ' concept_spec_company_strength: "Company Strength"\n'
            f" concept_spec_company_strength_desc: \"How strong a [concept_country]'s {cos} are, all together. Each company adds its [concept_prosperity] "
            f"divided by #v {centres.CO_STRENGTH:g}#!, so one at #v 100#! adds #v {100 / centres.CO_STRENGTH:g}#!, and each [concept_spec_blue_chip] adds "
            f'#v {companies.BLUE_BONUS:g}#! more. The strongest [concept_country] can claim Home of Great Companies as a speciality of its '
            '[concept_spec_exchange]."\n')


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
 concept_spec_investor_interest_desc: "How keen investors are on the {buildings} that make a [concept_good], from #v Fleeing#! to #v Feverish#!. It rises while the [concept_market_price] is above its long-run average, and falls while it is below.\\n\\nThose buildings' [concept_throughput] follows it, from #N {companies.INTEREST_THROUGHPUT[1]:+g}%#! at #v Fleeing#! up to #P {companies.INTEREST_THROUGHPUT[6]:+g}%#! at #v Feverish#!, and so does the [concept_prosperity] of [Concept('concept_company','$concept_companies$')] making the $concept_good$. A booming $concept_good$ raises [{mc}], and when interest drops back the boom ends in a [concept_spec_boom_end]."
 concept_spec_investor_sentiment: "Investor Sentiment"
 concept_spec_investor_sentiment_desc: "How investors judge a [concept_good] after a long run of prices. When its [concept_market_price] stays #v {sent.PREMIUM:.0%}#! or more above its [concept_base_price] for about #v {sent.QUALIFY}#! months, investors may come to #v Favor#! it. When it stays that far below, they may #v Shun#! it. Either lasts #v {sent.MONTHS}#! months.\\n\\nA #v Favored#! good gains [concept_spec_investor_interest] and a #v Shunned#! one loses it, starting from #v {sent.BONUS:.0%}#! and more the further the price is from its $concept_base_price$, and the larger the good's share of our [concept_market]. A high [{mc}] strengthens Favor and softens Shunning, and a low one does the reverse. It fades over the last #v {sent.FADE_FROM}#! months, and the good's producers get #v {sent.TP_SHARE:.0%}#! of it as [concept_throughput]."
 concept_spec_credit_policy: "Credit Policy"
 concept_spec_credit_policy_tight: "Tight Credit"
 concept_spec_credit_policy_normal: "Normal Credit"
 concept_spec_credit_policy_loose: "Loose Credit"
 concept_spec_credit_policy_desc: "How freely banks lend into the [concept_investment_pool], once [GetTechnology('central_banking').GetName] is researched. It can be $concept_spec_credit_policy_tight$, $concept_spec_credit_policy_normal$ or $concept_spec_credit_policy_loose$.\\n\\nTighter credit slows investment, and pulls [{mc}] down when it runs high. Looser credit adds to [concept_spec_outstanding_credit]. Once changed, it is locked for #v {k['STANCE_COOLDOWN']}#! months."
{LEVERAGE_LOC}{DEBT_SERVICE_LOC}{LENDING_LOC}{companies_loc()} concept_spec_outstanding_credit: "Outstanding Credit"
 concept_spec_outstanding_credit_desc: "Money the banks have lent into the [concept_investment_pool] and not yet got back. Banks lend while [{mc}] is above #v {k['CREDIT_FROM']}#!, up to a Lending Limit of #v {leverage.SAFE}#! months of pool income. [GetTechnology('{leverage.LADDER_TECHS[0]}').GetName] adds #v {leverage.LADDER_STEPS[0]}#! months, and [GetTechnology('{leverage.LADDER_TECHS[1]}').GetName] and [GetTechnology('{leverage.LADDER_TECHS[2]}').GetName] add #v {leverage.LADDER_STEPS[1]}#! each.\\n\\nA little is paid back from the pool each month, and much more under [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_tight|q$')]. When a [concept_spec_financial_panic] starts, the banks pull part of it back."
 concept_spec_credit_ceiling: "Credit Ceiling"
 concept_spec_credit_ceiling_desc: "The most a [concept_country]'s banks lend into the [concept_investment_pool] in one month, #v {k['CREDIT_CEILING']:.0%}#! of a month of pool income. However high [{mc}] runs and however loose credit is, no more is lent in a month. It is apart from the Lending Limit, which caps all of the [concept_spec_outstanding_credit]."
"""
