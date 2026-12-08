"""The mod's toasts: tied-country panics and manias, our own market's warnings, boom endings, loans between powers and Exchange news."""

import centres  # its switches decide which Exchange toasts exist; it does not import this module
import founding
import ig_stances
import market_news
import leverage
import cycle
V = "gfx/interface/icons/notification_icons"
SRC = "[SCOPE.sC('spec_note_src').GetName]"
GOOD = "[SCOPE.sGoods('spec_note_good').GetName]"
# message key -> (message settings group, icon, color, toast title, toast text)
NOTES = {
    "spec_tied_panic": (
        "spec_foreign_panic_notification_group", "rank_down", "bad",
        f"Panic breaks out in {SRC}",
        f"Our ties to {SRC} have carried a [concept_spec_foreign_panic] into our own markets."),
    "spec_tied_mania": (
        "spec_foreign_mania_notification_group", "company", "neutral",
        f"Speculative mania grips {SRC}",
        "If it ends in a [concept_spec_financial_panic], our ties to them will drag down our [concept_spec_market_confidence]."),
    # our own market: a warning while there is still time to act, and the news when a boom ends
    "spec_feverish": (
        "spec_warning_notification_group", "goods", "bad",
        f"Investors grow feverish over {GOOD}",
        "If [concept_spec_investor_interest] drops to #v Fleeing#! while the boom is this big, it ends in a [concept_spec_collapse]. "
        "Restrain Speculation lets it down gently."),
    "spec_near_panic": (
        "spec_warning_notification_group", "rank_down", "bad",
        "Confidence nears panic",
        "[concept_spec_market_confidence] has fallen to #v [GetPlayer.MakeScope.Var('spec_conf').GetValue|0]#!. "
        "Below #v $SPEC_PANIC_AT$#!, a [concept_spec_financial_panic] will break out."),
    "spec_nearly_broke": (
        "spec_warning_notification_group", "rank_down", "bad",
        "Treasury runs low",
        "At our present deficit, we will face [concept_bankruptcy] in #v [GetPlayer.MakeScope.ScriptValue('spec_broke_weeks')|0]#! weeks. "
        "[concept_spec_market_confidence] will keep sliding until the budget recovers."),
    # the panic is over, and the bubble has burst: until now the tab was the only place that said so
    # the Financial Centres (centres.py)
    "spec_centre_gained": (
        "spec_warning_notification_group", "rank_up", "good",
        "Our exchange becomes a Financial Centre",
        "Our [concept_spec_exchange] now ranks among the world's [Concept('concept_spec_financial_centre','$concept_spec_financial_centres$')]. "
        "While it does, we gain [concept_prestige]."),
    "spec_centre_lost": (
        "spec_warning_notification_group", "rank_down", "bad",
        "Our exchange is no longer a Financial Centre",
        "Our [concept_spec_exchange] no longer ranks among the world's [Concept('concept_spec_financial_centre','$concept_spec_financial_centres$')]. "
        "We have lost the [concept_prestige] that came with it."),
    "spec_panic_over": (
        "spec_warning_notification_group", "rank_up", "good",
        "The panic subsides",
        "Its penalties and $spec_panic_relief$ payments have ended."
        + (" Any [concept_spec_bad_debts] it left will fade in time." if leverage.ON else "")),
    "spec_bubble_burst": (
        "spec_warning_notification_group", "rank_down", "bad",
        "The bubble bursts",
        "[concept_spec_market_confidence] fell too low to hold up our [concept_spec_speculative_excess], and the burst has cut it further."
        + ("[AddLocalizationIf(GetPlayer.MakeScope.Var('spec_xs_bad').IsSet, 'SPEC_BURST_BAD')]" if leverage.ON else "")),
} | ({"spec_lev_unsafe": (
        "spec_warning_notification_group", "rank_down", "bad",
        "Leverage turns risky" if leverage.RISK < leverage.SAFE else "Leverage passes the safe limit",
        (f"[concept_spec_leverage] is past #v {leverage.SAFE}#! months. A [concept_spec_financial_panic] will start sooner and leave heavier [concept_spec_bad_debts]."
         if leverage.RISK < leverage.SAFE else f"[concept_spec_leverage] is past the safe #v {leverage.SAFE}#! months. A [concept_spec_financial_panic] now starts sooner and leaves "
        "[concept_spec_bad_debts] behind.")),
} if leverage.ON else {}) | {f"spec_boom_end_{sev}": (
        "spec_boom_end_notification_group", "goods", color,
        f"{GOOD} boom ends in a {name}",
        f"The [concept_spec_{key}] has cut [concept_spec_market_confidence], and investors will shun the industry for about "
        f"#v {months}#! months.$SPEC_NOTE_BANKS$")
    for sev, key, name, color, months in
    # months: generate.UNWINDS' glut lengths (generate imports this module)
    [(1, "correction", "Correction", "neutral", 3), (2, "bust", "Bust", "bad", 6), (3, "collapse", "Collapse", "bad", 12)]}
# Loans Between Powers (foreign_loans.py): the lender hears how its loan ended. spec_note_src is the borrower
NOTES |= {
    "spec_loan_repaid": (
        "spec_warning_notification_group", "rank_up", "good",
        f"{SRC} repays our loan",
        "[concept_spec_market_confidence] rises.[AddLocalizationIf(GetPlayer.MakeScope.Var('spec_centre_trust').IsSet, 'SPEC_LOAN_TRUST_UP')]"),
    "spec_loan_missed": (
        "spec_warning_notification_group", "rank_down", "bad",
        f"{SRC} misses a payment on our loan",
        "Its default has shaken our markets as a [concept_spec_foreign_panic] would. When the default ends, it must keep paying or repudiate the debt."),
    "spec_loan_repudiated": (
        "spec_warning_notification_group", "rank_down", "bad",
        f"{SRC} repudiates our loan",
        "What our [concept_investment_pool] lent is written off as [concept_spec_bad_debts].[AddLocalizationIf(GetPlayer.MakeScope.Var('spec_centre_trust').IsSet, 'SPEC_LOAN_TRUST_DOWN')]"),
    # the borrower's answer to our offer (foreign_loans.events, spec_loans.2)
    "spec_loan_taken": (
        "spec_warning_notification_group", "rank_up", "good",
        f"{SRC} takes our loan",
        "Our [concept_investment_pool] lends the sum, and it will repay us with interest."),
    "spec_loan_declined": (
        "spec_warning_notification_group", "rank_down", "neutral",
        f"{SRC} declines our loan",
        "Our money stays at home for now."),
    "spec_loan_lost": (
        "spec_warning_notification_group", "rank_down", "bad",
        f"Our loan to {SRC} is lost",
        "The treaty behind it has ended, and what our [concept_investment_pool] lent is written off as [concept_spec_bad_debts].[AddLocalizationIf(GetPlayer.MakeScope.Var('spec_centre_trust').IsSet, 'SPEC_LOAN_TRUST_DOWN')]"),
}
GROUPS = {"spec_foreign_panic_notification_group": "Foreign Panics",
          "spec_foreign_mania_notification_group": "Foreign Speculative Mania",
          "spec_warning_notification_group": "Speculation Warnings",
          "spec_boom_end_notification_group": "Boom Endings"} | ig_stances.NOTE_GROUPS
NOTES |= ig_stances.NOTES
NOTES["spec_market_bulletin"] = ("spec_boom_end_notification_group", "goods", "neutral",
                                 "Domestic market bulletin", market_news.description())
if centres.ON:  # its Standing toasts replace the Financial Centre ones
    EXCH = "$SPEC_EXCH_NAME_ME$"
    NEWS = "spec_exchange_notification_group"  # the Exchange's own news, muted apart from the panic warnings
    GROUPS[NEWS] = "Exchange News"
    NOTES = {k: x for k, x in NOTES.items() if k not in ("spec_centre_gained", "spec_centre_lost")} | {
        "spec_exch_up": (
            NEWS, "rank_up", "good",
            "Our exchange rises in standing",
            f"The {EXCH} now stands #v $SPEC_EXCH_STAND_ME$#!, and its booms will run hotter and fall harder."
            + (" It costs more [concept_bureaucracy]." if founding.ON else "")),
        # founding.py: ours from the Found button, and a major power's or greater's Exchange opening abroad
        "spec_exch_founded": (
            NEWS, "rank_up", "good",
            "We found an Exchange",
            f"The {EXCH} opens its doors. It costs [concept_bureaucracy] for as long as it stands."),
        "spec_exch_founded_abroad": (
            NEWS, "company", "neutral",
            f"{SRC} founds an Exchange",
            "The [SCOPE.sCountry('spec_note_src').GetCustom('spec_exch_full')] opens its doors."),
        "spec_exch_closed": (
            NEWS, "rank_down", "neutral",
            "We close our Exchange",
            f"Its upkeep has ended, and with it its [concept_spec_trust], charter and {centres.exchanges.QGS}."),
        "spec_exch_down": (
            NEWS, "rank_down", "bad",
            "Our exchange loses standing",
            f"The {EXCH} has fallen to #v $SPEC_EXCH_STAND_ME$#!.$SPEC_EXCH_DOWN_LOST$"),
    }
    # the yearly tally names the Exchange (centres._earn); with the charters (NAMES_ON) it names only the AI's, so no toast
    if centres.EARN and not centres.NAMES_ON:
        NOTES["spec_exch_known_new"] = (
            NEWS, "rank_up", "good",
            "Our exchange makes its name",
            f"The {EXCH} is now known abroad for its #v $SPEC_EXCH_KNOWN_ME$#!.")
    if centres.RIVAL_ON:  # a rivalry's contest settling (rivals.ROUND years)
        rival = "[SCOPE.sCountry('spec_note_src').GetCustom('spec_exch_full')]"  # exchanges.custom_loc
        NOTES["spec_rival_won"] = (NEWS, "rank_up", "good", "Our Exchange wins a contest",
                                   f"The {EXCH} has come out ahead in its contest with the {rival}, and its [concept_spec_trust] has grown.")
        NOTES["spec_rival_lost"] = (NEWS, "rank_down", "bad", "Our Exchange loses a contest",
                                    f"The {EXCH} has come out behind in its contest with the {rival}, and its [concept_spec_trust] has fallen.")
        # one of our contest campaigns ended early (rivals.spec_rv_campaigns): unpaid, or a Lure caught by a panic
        WARN = "spec_warning_notification_group"
        NOTES["spec_rv_end_raid"] = (WARN, "rank_down", "bad", f"Our Bear Raid on {SRC} ends",
                                     "Our treasury could not pay for it. What it had yet to do is lost.")
        NOTES["spec_rv_end_lure"] = (WARN, "rank_down", "bad", f"Our Lure of {SRC}'s capital ends",
                                     "The [concept_spec_financial_panic] cut off its credit. Its push on the contest is lost.")
        NOTES["spec_rv_end_shore"] = (WARN, "rank_down", "bad", f"Our Shore Up against {SRC} ends",
                                      "Our treasury could not pay for it. Their actions hit us in full again.")


# SelectLocalization evaluates selected strings without the notification SCOPE.
# Choose the numeric-detail variant in script instead, then expand its $keys$
# directly in the notification context. Keep the original message IDs for saves.
for severity in (1, 2, 3):
    base = f"spec_boom_end_{severity}"
    group, icon, color, title, desc = NOTES[base]
    for suffix, bank, over in (("plain", False, False), ("bank", True, False),
                               ("over", False, True), ("bank_over", True, True)):
        NOTES[f"{base}_{suffix}"] = (
            group, icon, color, f"$notification_{base}_name$",
            f"$notification_{base}_desc$" + ("$SPEC_NOTE_BANKS_ON$" if bank else "")
            + ("$SPEC_NOTE_OVER_ON$" if over and cycle.ON else "") + cycle.NOTE_REF)


def boom_note_scopes(g, t="\t\t\t\t\t"):
    """Snapshot optional toast details before posting; reset absent values for every good.

    Direct SCOPE.GetValue reads are safe only in the original notification
    context, not inside strings returned by SelectLocalization.
    """
    return "".join(
        f"{t}save_scope_value_as = {{ name = spec_note_{kind} value = {default} }}\n"
        f"{t}if = {{\n{t}\tlimit = {{ has_variable = spec_note_{kind}_{g} }}\n"
        f"{t}\tsave_scope_value_as = {{ name = spec_note_{kind} value = var:spec_note_{kind}_{g} }}\n{t}}}\n"
        for kind, default in (("bank", 1), ("over", 1), ("ppl", 0)))


def boom_post(severity, t="\t\t\t\t\t"):
    """Pick optional numeric sentences before localization loses their scope."""
    bank = "scope:spec_note_bank > 1.04"
    over = "scope:spec_note_over > 1.04"
    out = ""
    for keyword, condition, suffix in (("if", f"{bank} {over}", "bank_over"),
                                       ("else_if", bank, "bank"),
                                       ("else_if", over, "over"),
                                       ("else", None, "plain")):
        out += f"{t}{keyword} = {{\n"
        if condition:
            out += f"{t}\tlimit = {{ {condition} }}\n"
        out += f"{t}\tpost_notification = spec_boom_end_{severity}_{suffix}\n{t}}}\n"
    return out


def messages():
    return "\n".join(f"""{key} = {{
	type = country
	group = "{group}"

	texture = "{V}/{icon}.dds"

	notification_type = toast
	color = {color}
}}
""" for key, (group, icon, color, *_) in NOTES.items())


# On the country the news is about (root). spec_every_tied can reach a country by two ties, so collect first,
# then post once each; the list is emptied as it is read, as vanilla's tsunami effect does.
EFFECTS = """spec_notify_tied = {
	save_scope_as = spec_note_src
	spec_every_tied = { EFFECT = spec_note_tied }
	every_in_list = {
		list = spec_note_list
		remove_from_list = spec_note_list
		post_notification = $TYPE$
	}
}

# WEIGHT comes from spec_every_tied; the game rejects arguments an effect never reads, so it is kept as a local
spec_note_tied = {
	set_local_variable = { name = spec_note_w value = $WEIGHT$ }
	# read once so the game stops logging it as set but never used; a weight is never negative
	if = { limit = { local_var:spec_note_w < 0 } }
	if = {
		limit = {
			is_player = yes
			has_variable = spec_conf
			NOT = { this = root }
			NOT = { is_in_list = spec_note_list }
		}
		add_to_temporary_list = spec_note_list
	}
}
"""


def loc(panic_at):
    if leverage.ON:
        panic_at = "[GetPlayer.MakeScope.ScriptValue('spec_panic_at')|0]"
    out = f' SPEC_PANIC_AT: "{panic_at}"\n' + "".join(f' {g}: "{name}"\n' for g, name in GROUPS.items())
    if leverage.ON:  # the burst's losses past the confidence there was (leverage.ON_BURST)
        out += ' SPEC_BURST_BAD: " What it could not take became [concept_spec_bad_debts]."\n'
    out += ' SPEC_LOAN_TRUST_UP: " Our [concept_spec_exchange] gains [concept_spec_trust]."\n SPEC_LOAN_TRUST_DOWN: " Our [concept_spec_exchange] loses [concept_spec_trust]."\n'
    for key, (*_, name, desc) in NOTES.items():
        n = f"notification_{key}"
        tip = f"#header ${n}_name$#!" + (f"\\n$TOOLTIP_DELIMITER$\\n${n}_desc$" if desc else "")
        if key == "spec_market_bulletin":  # the toast sums it up; the tooltip only names the goods and groups
            tip = f"#header ${n}_name$#!" + market_news.TIP
        out += f' {n}_name: "{name}"\n {n}_desc: "{desc}"\n {n}_tooltip: "{tip}"\n'
    return out + market_news.loc()


def build(write):
    write("common/messages/spec_messages.txt", messages())
    write("common/scripted_effects/spec_notify_effects.txt", EFFECTS + market_news.effects())
