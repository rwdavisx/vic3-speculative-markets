"""Loans Between Powers: one government lends to another (merged from the Sovereign Debt prototype, its runs/debt tests).

A weak country asks a stronger one for a loan (events spec_loans.1 and .2, half-yearly for the AI), or a player uses the
vanilla diplomacy panel: Offer a Loan (we lend) and Seek a Loan (we borrow). The loan is a year of the borrower's income:
the lender's treasury fronts up to STAKE of its reserves and its investment pool lends the rest, repaid by a weekly
money_transfer in a treaty for TERM years at the lender's Bank Rate (generate's spec_bank_rate) plus RATE_STEP per point
of credit rating below 100, fixed when it is made. At the Crisis Rate the pool lends nothing. The pool's
share of each payment goes back into the pool. One loan per borrower (spec_sd_lender, spec_sd_owed, spec_sd_payment...).

Speculative Markets ties: a loan is a market tie (generate.LINKS["loan"]), so panics pass both ways along it; a
borrower's default hits the lender like a tied panic; the pool money still out (spec_sd_out) counts toward the lender's
risk leverage (spec_lev_risk: the panic line and Bad Debts, not the boom bonus); a loan repaid gives the lender trust
and confidence; a loan repudiated writes the pool money off as Bad Debts, by months of pool income, and costs trust as a
panic at that leverage would. The SD_ log lines (log builds) feed tools/debt.py and the tuner's Debt tab."""
import centres
import journal
import renown
import leverage
import tuning

WEEKS = tuning.get("LOAN_WEEKS", 52)            # a loan is this many weeks of the borrower's income
TERM = tuning.get("LOAN_TERM", 5)               # years to repay
STAKE = tuning.get("LOAN_STAKE", 0.4)           # most of its reserves the lender's treasury fronts
NEED = tuning.get("LOAN_NEED", 0.5)             # reserves a lender needs, as a share of the loan
RATE_STEP = tuning.get("LOAN_RATE_STEP", 0.001)  # the premium: 0 at a rating of 100, 5% at 50, 10% at 0
MIN_RESERVES, MAX_OUT = 100000, 5               # a lender's least reserves; loans out at once
MIN_INCOME, RATING_MIN = 3000, 40               # a borrower's least weekly income and credit rating
REPAID_TRUST = tuning.get("LOAN_REPAID_TRUST", 3)   # the lender's trust when a loan is repaid (out of centres.CALM)
REPAID_CONF = tuning.get("LOAN_REPAID_CONF", 2)     # and its confidence
WRITE_OFF = tuning.get("LOAN_WRITE_OFF", 1)         # Bad Debts points for each month of pool income written off
ASK_AI, ASK_PLAYER = 30, 180                        # days before a lender is asked again (a player 30 -> 180, owner 2026-12-06)


def _log(text, log):
    return f"\tdebug_log = \"{text}\"\n" if log else ""


def values():
    return f"""# Loans Between Powers (foreign_loans.py)
spec_sd_rating_now = {{
	value = 50
	if = {{
		limit = {{ has_variable = spec_sd_rating }}
		value = var:spec_sd_rating
	}}
}}

# half-yearly: paying and low debt build trust, heavy debt, default and war cost it
spec_sd_rating_next = {{
	value = spec_sd_rating_now
	if = {{
		limit = {{
			has_variable = spec_sd_lender
			in_default = no
		}}
		add = 2
	}}
	if = {{
		limit = {{ scaled_debt < 0.25 }}
		add = 1
	}}
	if = {{
		limit = {{ scaled_debt > 0.75 }}
		subtract = 3
	}}
	if = {{
		limit = {{ in_default = yes }}
		subtract = 5
	}}
	if = {{
		limit = {{ is_at_war = yes }}
		subtract = 1
	}}
	min = 0
	max = 100
}}

# the borrower's risk premium, by its credit rating
spec_sd_premium = {{
	value = 100
	subtract = spec_sd_rating_now
	multiply = {RATE_STEP:g}
}}

spec_sd_premium_pct = {{
	value = spec_sd_premium
	multiply = 100
}}

# on the borrower, scope:spec_sd_lender saved: the lender's Bank Rate and the premium, fixed when the loan is made
# ponytail: an offer's weekly payment is worked out when it is made; a lender that moves its rate while the offer is
# open lends at the new one, as a lender whose reserves change already does
spec_sd_interest_rate = {{
	value = scope:spec_sd_lender.spec_bank_rate
	add = spec_sd_premium
}}

# owner 2026-12-05 ("big random numbers like $287554"): a loan and both its parts are rounded down to two figures,
# £287,554 to £280,000, by the step for the loan's size (spec_sd_step)
spec_sd_loan_raw = {{
	value = fixed_income
	multiply = {WEEKS}
}}

spec_sd_step = {{
	value = 1000
{"".join(f'''	if = {{
		limit = {{ spec_sd_loan_raw >= {s * 10} }}
		value = {s}
	}}
''' for s in (10000, 100000, 1000000, 10000000))}}}

spec_sd_loan_size = {{
	value = spec_sd_loan_raw
	divide = spec_sd_step
	floor = yes
	multiply = spec_sd_step
}}

# the reserves a lender to this borrower needs
spec_sd_need = {{
	value = spec_sd_loan_size
	multiply = {NEED:g}
}}

# on the borrower, scope:spec_sd_lender saved: what the lender's treasury fronts, and its investment pool lends
spec_sd_lender_part = {{
	value = spec_sd_loan_size
	max = {{
		value = scope:spec_sd_lender.gold_reserves
		multiply = {STAKE:g}
	}}
	divide = spec_sd_step
	floor = yes
	multiply = spec_sd_step
}}

spec_sd_pool_part = {{
	value = spec_sd_loan_size
	subtract = spec_sd_lender_part
	max = {{
		value = scope:spec_sd_lender.investment_pool
		min = 0
	}}
	# at the Crisis Rate a lender's investors lend nothing abroad
	if = {{
		limit = {{ scope:spec_sd_lender = {{ spec_stance_value = -3 }} }}
		value = 0
	}}
	min = 0
	divide = spec_sd_step
	floor = yes
	multiply = spec_sd_step
}}

spec_sd_offer_size = {{
	value = spec_sd_lender_part
	add = spec_sd_pool_part
}}

spec_sd_weekly_payment = {{
	value = spec_sd_interest_rate
	multiply = {TERM}
	add = 1
	multiply = spec_sd_offer_size
	divide = {TERM * 52}
}}

spec_sd_monthly_payment = {{
	value = var:spec_sd_payment
	multiply = 52
	divide = 12
}}

# the part of this month's payment that belongs to the lender's investment pool
spec_sd_bondholder_monthly = {{
	value = var:spec_sd_pool_cash
	divide = {{
		value = var:spec_sd_lent
		min = 1
	}}
	multiply = spec_sd_monthly_payment
}}

# on the borrower: the pool money still owed, by the share of the loan still owed
spec_sd_pool_left = {{
	value = 0
	if = {{
		limit = {{
			has_variable = spec_sd_pool_cash
			has_variable = spec_sd_total
			var:spec_sd_total > 0
		}}
		value = var:spec_sd_pool_cash
		multiply = var:spec_sd_owed
		divide = var:spec_sd_total
		min = 0
		max = var:spec_sd_pool_cash
	}}
}}

# lenders never borrow, so every loan treaty a lender holds is a loan it made
spec_sd_loans_out_now = {{
	value = 0
	every_scope_treaty = {{
		limit = {{
			any_scope_article = {{ has_type = spec_sd_loan }}
		}}
		add = 1
	}}
}}

# on a lender: its pool money still out, over all its loans
spec_sd_out_now = {{
	value = 0
	save_temporary_scope_as = spec_sd_me
	every_country = {{
		limit = {{ var:spec_sd_lender ?= scope:spec_sd_me }}
		add = spec_sd_pool_left
	}}
}}

# that money in months of pool income: it counts toward the panic line and Bad Debts as home credit does
spec_sd_lev = {{
	value = 0
	if = {{
		limit = {{
			has_variable = spec_sd_out
			spec_lev_income > 1
		}}
		value = var:spec_sd_out
		divide = spec_lev_income
		min = 0
	}}
}}

spec_lev_risk = {{
	value = spec_lev
	add = spec_sd_lev
}}

spec_tie_loan = {{
	value = {{LOAN_TIE}}
	multiply = spec_nx_tie_inv
}}

spec_sd_owed_now = {{
	value = var:spec_sd_owed
}}

spec_sd_payment_now = {{
	value = var:spec_sd_payment
}}

spec_sd_lent_now = {{
	value = var:spec_sd_lent
}}

spec_sd_lender_cash_now = {{
	value = var:spec_sd_lender_cash
}}

# test readouts for the log lines
spec_sd_active_loans = {{
	value = 0
	every_country = {{
		limit = {{ has_variable = spec_sd_lender }}
		add = 1
	}}
}}

spec_sd_world_due = {{
	value = 0
	every_country = {{
		limit = {{ has_variable = spec_sd_lender }}
		add = var:spec_sd_payment
	}}
}}

spec_sd_world_running = {{
	value = 0
	every_country = {{
		limit = {{ has_variable = spec_sd_lender }}
		every_scope_treaty = {{
			limit = {{
				any_scope_article = {{ has_type = spec_sd_loan }}
			}}
			every_scope_article = {{
				limit = {{ has_type = money_transfer }}
				add = input_quantity
			}}
		}}
	}}
}}

spec_sd_dlc_now = {{
	value = 0
	if = {{
		limit = {{
			OR = {{
				has_dlc_feature = foreign_investment
				has_dlc_feature = mp1_treaties
			}}
		}}
		value = 1
	}}
}}

spec_sd_rights_now = {{
	value = 0
	if = {{
		limit = {{
			var:spec_sd_lender = {{
				has_treaty_foreign_investment_rights_with = {{ TARGET = root }}
			}}
		}}
		value = 1
	}}
}}

spec_sd_lender_share_now = {{
	value = "gdp_ownership_ratio(var:spec_sd_lender)"
}}

spec_sd_burden_now = {{
	value = var:spec_sd_payment
	divide = {{
		value = fixed_income
		min = 1
	}}
}}

spec_sd_debt_now = {{
	value = scaled_debt
}}
"""


def triggers(k):
    lev = (f"\tOR = {{\n\t\tspec_lev_risk < {leverage.SAFE}\n\t\tAND = {{\n\t\t\thas_variable = spec_pu_lender\n"
           f"\t\t\tspec_lev_risk < {leverage.DANGER}\n\t\t}}\n\t}}\n")
    return f"""# Loans Between Powers (foreign_loans.py)
# a country that may take a loan when one is offered
spec_sd_may_borrow = {{
	NOT = {{ is_country_type = decentralized }}
	is_subject = no
	country_rank < rank_value:great_power
	fixed_income >= {MIN_INCOME}
	is_revolutionary = no
	is_secessionist = no
	custom_tooltip = {{
		text = spec_sd_no_loan_tt
		spec_sd_loans_out_now < 1
		NOT = {{ has_variable = spec_sd_lender }}
	}}
	in_default = no
	custom_tooltip = {{
		text = spec_sd_rating_tt
		spec_sd_rating_now >= {RATING_MIN}
	}}
}}

# the AI's half-yearly search: one that needs the money (a player asks with Seek a Loan)
spec_sd_can_borrow = {{
	is_player = no
	spec_sd_may_borrow = yes
	NOT = {{ has_variable = spec_sd_offer_pending }}
	OR = {{
		is_at_war = yes
		scaled_debt >= 0.25
		has_modifier = declared_bankruptcy
	}}
}}

# a civil war can end a loan's treaty before the monthly ledger notices
spec_sd_has_loan_treaty = {{
	any_scope_treaty = {{
		any_scope_article = {{ has_type = spec_sd_loan }}
	}}
}}

# on a possible lender to $BORROWER$. Relations are checked by the caller, from whichever side is root
spec_sd_can_lend = {{
	NOT = {{ this = $BORROWER$ }}
	NOT = {{ is_country_type = decentralized }}
	is_subject = no
	country_rank >= rank_value:major_power
	country_rank > $BORROWER$.country_rank
	in_default = no
	is_at_war = no
	custom_tooltip = {{
		text = spec_sd_free_to_lend_tt
		NOT = {{ has_variable = spec_sd_lender }}
		spec_sd_loans_out_now < {MAX_OUT}
	}}
	# the contest rule (rivals.INTEREST_TIER): Interest in the borrower's capital region (owner 2026-12-06 "need active interest in the area")
	custom_tooltip = {{
		text = spec_sd_interest_tt
		$BORROWER$ = {{ exists = capital }}
		has_strategic_region_interest_tier = {{
			strategic_region = $BORROWER$.capital.region
			value >= {__import__('rivals').INTEREST_TIER}
		}}
	}}
	gold_reserves >= {MIN_RESERVES}
	custom_tooltip = {{
		text = spec_sd_reserves_tt
		gold_reserves >= $BORROWER$.spec_sd_need
	}}
}}

# the AI lends only while calm and its leverage, foreign loans counted, is safe (a Lender to Nations pursuer: dangerous)
# ponytail: today's leverage, not after the loan; the loan's own risk lands in spec_lev_risk next month
spec_sd_ai_will_lend = {{
	NOT = {{ has_variable = spec_panic }}
	OR = {{
		NOT = {{ has_variable = spec_conf }}
		var:spec_conf >= {k['WARY']}
	}}
{lev}}}
"""


def effects(log):
    record = centres._record_trust
    t2 = "\t\t"
    repaid_trust = (f"\tif = {{\n\t\tlimit = {{ has_variable = spec_centre_trust }}\n"
                    + record(centres._gain(REPAID_TRUST, t2), "lending", t2) + "\t}\n") if centres.ON else ""
    repaid_renown = (f"\tif = {{\n\t\tlimit = {{ has_variable = spec_centre_trust }}\n" + renown.add(renown.LOAN, t2) + "\t}\n"
                     if centres.ON and renown.ON and renown.LOAN else "")
    # a panic's trust cut at this leverage, foreign loans counted (centres.PANIC_CUT)
    cut = f"var:spec_centre_trust multiply = {{ value = spec_lev_stress multiply = {centres.PANIC_CUT[1]:g} add = {centres.PANIC_CUT[0]:g} }}"
    lost_trust = (f"\tif = {{\n\t\tlimit = {{ has_variable = spec_centre_trust }}\n"
                  + record(centres._lose(cut, t2), "debts", t2) + "\t}\n") if centres.ON else ""
    own_trust = (f"\tif = {{\n\t\tlimit = {{ has_variable = spec_centre_trust }}\n"
                 + record(centres._lose(centres.HALF, t2), "debts", t2) + "\t}\n") if centres.ON else ""
    bad = "" if not leverage.ON else f"""	if = {{
		limit = {{ spec_lev_income > 1 }}
		set_variable = {{  # not a local: an option's tooltip (spec_loans.3) would leave one in the open event, a multiplayer desync
			name = spec_sd_debts
			value = {{
				value = root.var:spec_sd_lost
				divide = spec_lev_income
				multiply = {WRITE_OFF:g}
				multiply = spec_nx_bad
				add = spec_crunch_sv
				max = {leverage.DEBT_MAX}
			}}
		}}
		if = {{
			limit = {{ has_variable = spec_sd_debts var:spec_sd_debts > spec_crunch_sv }}
			remove_variable = spec_bailed
			if = {{
				limit = {{ NOT = {{ has_variable = spec_crunch }} }}
				set_variable = {{ name = spec_crunch_bite value = 0 }}
			}}
			set_variable = {{ name = spec_crunch value = var:spec_sd_debts }}
		}}
		remove_variable = spec_sd_debts
	}}
"""
    loan_log = _log("SD_EVENT kind=loan date=[TimeKeeper.GetCurrentDate.GetString] borrower=[THIS.GetCountry.GetNameNoFormatting] "
                    "lender=[SCOPE.sCountry('spec_sd_lender').GetNameNoFormatting] amount=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_lent_now')] "
                    "lender_cash=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_lender_cash_now')] weekly=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_payment_now')] "
                    "rating=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_rating_now')]", log)
    ev = lambda kind: _log(f"SD_EVENT kind={kind} date=[TimeKeeper.GetCurrentDate.GetString] borrower=[THIS.GetCountry.GetNameNoFormatting]", log)
    return f"""# Loans Between Powers (foreign_loans.py). Root is the borrower unless said otherwise. A borrower holds one loan at a
# time, kept in spec_sd_lender, spec_sd_owed, spec_sd_payment and spec_sd_missed.
# ponytail: one loan per country; a list of loans is only worth it if players ask for refinancing.

spec_sd_look_for_lender = {{
	save_scope_as = spec_sd_borrower
	random_country = {{
		limit = {{
			spec_sd_can_lend = {{ BORROWER = root }}
			relations:root >= relations_threshold:neutral
			# owner 2026-12-03 "i get spammed with loan events all at once": every borrower looks on the same
			# half-yearly pulse, so a lender is asked by one borrower a round (spec_sd_asked). AI lenders too: each
			# borrower saw the lender's reserves and pool before any loan was made, and together overdrew them
			NOT = {{ has_variable = spec_sd_asked }}
			OR = {{
				is_player = yes
				spec_sd_ai_will_lend = yes
			}}
		}}
		save_scope_as = spec_sd_lender
		root = {{
			set_variable = {{ name = spec_sd_offer_pending days = 60 }}
		}}
		# owner 2026-12-06 ("spammed with events asking to send loans"): a player is asked once in {ASK_PLAYER} days, not
		# {ASK_AI}, and the request waits in the event list instead of opening over the game
		if = {{
			limit = {{ is_player = yes }}
			set_variable = {{ name = spec_sd_asked days = {ASK_PLAYER} }}
			trigger_event = {{ id = spec_loans.1 days = 0 }}
		}}
		else = {{
			set_variable = {{ name = spec_sd_asked days = {ASK_AI} }}
			trigger_event = {{ id = spec_loans.1 days = 0 popup = yes }}
		}}
	}}
}}

# this is the borrower, saved as scope:spec_sd_borrower; scope:spec_sd_lender the lender
spec_sd_make_loan = {{
	if = {{
		limit = {{ NOT = {{ has_variable = spec_sd_lender }} }}
		spec_sd_make_loan_now = yes
	}}
}}

spec_sd_make_loan_now = {{
	set_variable = {{ name = spec_sd_lender value = scope:spec_sd_lender }}
	set_variable = {{ name = spec_sd_lender_cash value = spec_sd_lender_part }}
	set_variable = {{ name = spec_sd_pool_cash value = spec_sd_pool_part }}
	set_variable = {{ name = spec_sd_lent value = {{ value = var:spec_sd_lender_cash add = var:spec_sd_pool_cash }} }}
	set_variable = {{ name = spec_sd_owed value = {{ value = spec_sd_interest_rate multiply = {TERM} add = 1 multiply = var:spec_sd_lent }} }}
	set_variable = {{ name = spec_sd_total value = var:spec_sd_owed }}
	set_variable = {{ name = spec_sd_payment value = {{ value = var:spec_sd_owed divide = {TERM * 52} }} }}
	set_variable = {{ name = spec_sd_missed value = 0 }}
	remove_variable = spec_sd_offer
	remove_variable = spec_sd_offer_week
	remove_variable = spec_sd_offer_pending
{loan_log}
	# always true when a loan is made (we are scope:spec_sd_borrower and just set these); false when the game only
	# describes this effect for a tooltip, where nothing above was set and the reads below found no value
	if = {{
		limit = {{
			exists = scope:spec_sd_lender
			exists = scope:spec_sd_borrower
			scope:spec_sd_borrower = {{ has_variable = spec_sd_pool_cash }}
		}}
		scope:spec_sd_lender = {{
			add_treasury = {{
				value = scope:spec_sd_borrower.var:spec_sd_lender_cash
				multiply = -1
			}}
			add_investment_pool = {{
				value = scope:spec_sd_borrower.var:spec_sd_pool_cash
				multiply = -1
			}}
			set_variable = spec_sd_lends
			add_to_variable_list = {{ name = spec_sd_borrowers target = scope:spec_sd_borrower }}
			if = {{
				limit = {{ NOT = {{ has_variable = spec_sd_out }} }}
				set_variable = {{ name = spec_sd_out value = 0 }}
			}}
			# a script value with its own guard: a tooltip reads this line even when the limit above fails, and the
			# bare read logged "Value of wrong type ... none" every frame (error.log 2026-12-05, 7366 lines)
			change_variable = {{
				name = spec_sd_out
				add = {{
					value = 0
					if = {{
						limit = {{ scope:spec_sd_borrower ?= {{ has_variable = spec_sd_pool_cash }} }}
						add = scope:spec_sd_borrower.var:spec_sd_pool_cash
					}}
				}}
			}}
		}}
	}}
	add_treasury = var:spec_sd_lent

	# 10 years so the AI cannot drop it; the mod ends the treaty itself when the loan closes
	create_treaty = {{
		first_country = scope:spec_sd_borrower
		second_country = scope:spec_sd_lender
		is_draft = no
		binding_period = {{ years = 10 }}
		articles_to_create = {{
			{{
				article = money_transfer
				source_country = scope:spec_sd_borrower
				target_country = scope:spec_sd_lender
				inputs = {{
					{{ quantity = var:spec_sd_payment }}
				}}
			}}
			{{
				article = spec_sd_loan
				source_country = scope:spec_sd_lender
				target_country = scope:spec_sd_borrower
				inputs = {{
					{{ quantity = var:spec_sd_lent }}
				}}
			}}
		}}
	}}

	# rights are their own treaty so they outlast repayment. In this article the host is the source
	if = {{
		limit = {{
			OR = {{
				has_dlc_feature = foreign_investment
				has_dlc_feature = mp1_treaties
			}}
			scope:spec_sd_lender = {{
				NOT = {{ has_treaty_foreign_investment_rights_with = {{ TARGET = scope:spec_sd_borrower }} }}
			}}
		}}
		create_treaty = {{
			first_country = scope:spec_sd_borrower
			second_country = scope:spec_sd_lender
			is_draft = no
			binding_period = {{ years = 10 }}
			articles_to_create = {{
				{{
					article = foreign_investment_rights
					source_country = scope:spec_sd_borrower
					target_country = scope:spec_sd_lender
				}}
			}}
		}}
	}}
	else = {{
		change_relations = {{ country = scope:spec_sd_lender value = 15 }}
	}}

	add_journal_entry = {{ type = je_spec_sd_foreign_loan }}
}}

spec_sd_monthly_ledger = {{
	if = {{
		limit = {{
			spec_sd_has_loan_treaty = no
			has_variable = spec_sd_broke
		}}
		spec_sd_repudiate = yes
	}}
	else_if = {{
		limit = {{ spec_sd_has_loan_treaty = no }}
{ev("lost")}		# the treaty ended some other way (the lender broke it, or a war with the lender): the lender writes its pool money off as it
		# would a repudiation, and the borrower's rating falls; no infamy, it broke no promise by choice
		if = {{
			limit = {{ exists = var:spec_sd_lender has_variable = spec_sd_owed var:spec_sd_owed > 0 }}
			set_variable = {{ name = spec_sd_lost value = spec_sd_pool_left }}
			var:spec_sd_lender = {{
				spec_sd_write_off = yes
				if = {{
					limit = {{ is_player = yes }}
					root = {{ save_scope_as = spec_note_src }}
					post_notification = spec_loan_lost
				}}
			}}
			remove_variable = spec_sd_lost
			set_variable = {{ name = spec_sd_rating value = {{ value = spec_sd_rating_now add = -20 min = 5 }} }}
		}}
		spec_sd_clear_loan = yes
	}}
	else_if = {{
		limit = {{ in_default = yes }}
		# vanilla stops the payment here and never makes it up, so the amount stays owed
		change_variable = {{ name = spec_sd_missed add = spec_sd_monthly_payment }}
	}}
	else = {{
		change_variable = {{ name = spec_sd_owed subtract = spec_sd_monthly_payment }}
		# the treaty pays the lender's treasury in full, which passes its investment pool's share on
		set_variable = {{ name = spec_sd_bond_cut value = spec_sd_bondholder_monthly }}
		if = {{
			limit = {{ exists = var:spec_sd_lender }}
			var:spec_sd_lender = {{
				add_treasury = {{
					value = root.var:spec_sd_bond_cut
					multiply = -1
				}}
				add_investment_pool = root.var:spec_sd_bond_cut
			}}
		}}
		if = {{
			limit = {{ var:spec_sd_owed <= 0 }}
{ev("repaid")}			set_variable = {{ name = spec_sd_rating value = {{ value = spec_sd_rating_now add = 10 max = 100 }} }}
			if = {{
				limit = {{ exists = var:spec_sd_lender }}
				var:spec_sd_lender = {{ spec_sd_lender_repaid = yes }}
			}}
			spec_sd_end_loan_treaty = yes
			spec_sd_clear_loan = yes
		}}
	}}
}}

# on the lender, its loan to root repaid in full
spec_sd_lender_repaid = {{
	if = {{
		limit = {{ is_player = yes }}
		root = {{ save_scope_as = spec_note_src }}
		post_notification = spec_loan_repaid
	}}
{repaid_trust}{repaid_renown}	if = {{
		limit = {{ has_variable = spec_conf }}
		if = {{
			limit = {{ NOT = {{ has_variable = spec_c_total }} }}
			set_variable = {{ name = spec_c_total value = 0 }}
		}}
{journal.conf_jump("spec_c_caution", f"add = {REPAID_CONF:g} max = 100", 2)}		spec_pick_driver = yes
		spec_update_band = yes
	}}
}}

# on a lender, monthly: its pool money still out, recounted, and the countries it lends to (the Banking tab's list,
# loans_block), rebuilt so a save from before the list has it
spec_sd_lender_ledger = {{
	set_variable = {{ name = spec_sd_out value = spec_sd_out_now }}
	clear_variable_list = spec_sd_borrowers
	every_country = {{
		limit = {{ var:spec_sd_lender ?= root }}
		root = {{ add_to_variable_list = {{ name = spec_sd_borrowers target = prev }} }}
	}}
	if = {{
		limit = {{ spec_sd_loans_out_now < 1 }}
		remove_variable = spec_sd_lends
		remove_variable = spec_sd_out
	}}
}}

# on the lender, root the borrower that repudiated, root.var:spec_sd_lost the pool money it never repays: written off
# as Bad Debts by months of pool income, and trust lost as a panic at this leverage would cost
spec_sd_write_off = {{
	change_variable = {{ name = spec_sd_out subtract = root.var:spec_sd_lost }}
	if = {{
		limit = {{ var:spec_sd_out < 0 }}
		set_variable = {{ name = spec_sd_out value = 0 }}
	}}
{bad}{lost_trust}}}

spec_sd_end_loan_treaty = {{
	every_scope_treaty = {{
		limit = {{
			any_scope_article = {{ has_type = spec_sd_loan }}
		}}
		withdraw = {{ country = root }}
	}}
}}

spec_sd_clear_loan = {{
	if = {{
		limit = {{ exists = var:spec_sd_lender }}
		var:spec_sd_lender = {{ remove_list_variable = {{ name = spec_sd_borrowers target = root }} }}
	}}
	remove_variable = spec_sd_lender
	remove_variable = spec_sd_owed
	remove_variable = spec_sd_total
	remove_variable = spec_sd_payment
	remove_variable = spec_sd_missed
	remove_variable = spec_sd_lent
	remove_variable = spec_sd_lender_cash
	remove_variable = spec_sd_pool_cash
	remove_variable = spec_sd_bond_cut
	remove_variable = spec_sd_crisis
	remove_variable = spec_sd_broke
}}

# keep paying: the missed money stays owed, plus a 10% penalty on it
spec_sd_keep_paying = {{
	change_variable = {{
		name = spec_sd_owed
		add = {{
			value = var:spec_sd_missed
			multiply = 0.1
		}}
	}}
	set_variable = {{ name = spec_sd_missed value = 0 }}
{ev("kept_paying")}}}

# script withdrawal costs nothing in vanilla, so the whole price of repudiation is applied here
spec_sd_repudiate = {{
{_log("SD_EVENT kind=repudiated date=[TimeKeeper.GetCurrentDate.GetString] borrower=[THIS.GetCountry.GetNameNoFormatting] owed=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_owed_now')] lender_share=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_lender_share_now')] lender_cash=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_lender_cash_now')]", log)}	set_variable = {{ name = spec_sd_rating value = 5 }}
	change_infamy = 10
	if = {{
		limit = {{ exists = var:spec_sd_lender }}
		change_relations = {{ country = var:spec_sd_lender value = -50 }}
		every_scope_treaty = {{
			limit = {{
				any_scope_article = {{
					has_type = foreign_investment_rights
					target_country = root.var:spec_sd_lender
				}}
			}}
			withdraw = {{ country = root }}
		}}
		set_variable = {{ name = spec_sd_lost value = spec_sd_pool_left }}
		set_variable = {{ name = spec_src_gdp value = gdp }}
		var:spec_sd_lender = {{
			spec_catch_panic = {{ WEIGHT = spec_tie_loan }}
			spec_sd_write_off = yes
			if = {{
				limit = {{ is_player = yes }}
				root = {{ save_scope_as = spec_note_src }}
				post_notification = spec_loan_repudiated
			}}
		}}
		remove_variable = spec_sd_lost
	}}
{own_trust}	spec_sd_end_loan_treaty = yes
	spec_sd_clear_loan = yes
}}
"""


def on_actions(log):
    world = _log("SD_WORLD date=[TimeKeeper.GetCurrentDate.GetString] active=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_active_loans')] "
                 "due=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_world_due')] running=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_world_running')] "
                 "dlc=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_dlc_now')]", log)
    borrower = _log("SD_BORROWER date=[TimeKeeper.GetCurrentDate.GetString] country=[THIS.GetCountry.GetNameNoFormatting] "
                    "rights=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_rights_now')] lender_share=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_lender_share_now')] "
                    "burden=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_burden_now')] debt=[THIS.GetCountry.MakeScope.ScriptValue('spec_sd_debt_now')]", log)
    crisis = _log("SD_EVENT kind=crisis date=[TimeKeeper.GetCurrentDate.GetString] borrower=[THIS.GetCountry.GetNameNoFormatting]", log)
    lender_default = _log("SD_EVENT kind=lender_default date=[TimeKeeper.GetCurrentDate.GetString] lender=[THIS.GetCountry.GetNameNoFormatting]", log)
    return f"""# Loans Between Powers (foreign_loans.py)
on_half_yearly_pulse_country = {{
	on_actions = {{ spec_sd_half_yearly }}
}}
on_monthly_pulse_country = {{
	on_actions = {{ spec_sd_monthly }}
}}
on_country_default = {{
	on_actions = {{ spec_sd_on_default }}
}}
on_country_no_longer_default = {{
	on_actions = {{ spec_sd_on_recovery }}
}}
spec_sd_half_yearly = {{
	effect = {{
		set_variable = {{ name = spec_sd_rating value = spec_sd_rating_next }}
		if = {{
			limit = {{ spec_sd_can_borrow = yes }}
			spec_sd_look_for_lender = yes
		}}
{("		if = {" + chr(10) + "			limit = { c:GBR ?= this }" + chr(10) + world.replace(chr(9), chr(9) * 3) + "		}" + chr(10)) if log else ""}{("		if = {" + chr(10) + "			limit = { has_variable = spec_sd_lender }" + chr(10) + borrower.replace(chr(9), chr(9) * 3) + "		}" + chr(10)) if log else ""}	}}
}}
spec_sd_monthly = {{
	effect = {{
		if = {{
			limit = {{ has_variable = spec_sd_lender }}
			spec_sd_monthly_ledger = yes
		}}
		if = {{
			limit = {{ has_variable = spec_sd_lends }}
			spec_sd_lender_ledger = yes
		}}
	}}
}}
spec_sd_on_default = {{
	effect = {{
		if = {{
			limit = {{
				has_variable = spec_sd_lender
				spec_sd_has_loan_treaty = yes
			}}
			set_variable = spec_sd_crisis
			set_variable = {{ name = spec_sd_rating value = {{ value = spec_sd_rating_now add = -15 min = 0 }} }}
			# the lender's market takes it as it would a panic here
			set_variable = {{ name = spec_src_gdp value = gdp }}
			var:spec_sd_lender = {{
				spec_catch_panic = {{ WEIGHT = spec_tie_loan }}
				if = {{
					limit = {{ is_player = yes }}
					root = {{ save_scope_as = spec_note_src }}
					post_notification = spec_loan_missed
				}}
			}}
{crisis.replace(chr(9), chr(9) * 3)}		}}
{("		else_if = {" + chr(10) + "			limit = { spec_sd_loans_out_now > 0 }" + chr(10) + lender_default.replace(chr(9), chr(9) * 3) + "		}" + chr(10)) if log else ""}	}}
}}
spec_sd_on_recovery = {{
	effect = {{
		if = {{
			limit = {{ has_variable = spec_sd_crisis }}
			remove_variable = spec_sd_crisis
			if = {{
				limit = {{ spec_sd_has_loan_treaty = yes }}
				trigger_event = {{ id = spec_loans.3 days = 0 popup = yes }}
			}}
		}}
	}}
}}
"""


ARTICLE = """# Loans Between Powers (foreign_loans.py): marks a treaty as a loan. Weekly payments ride on vanilla money_transfer in the same treaty.
spec_sd_loan = {
	kind = directed
	cost = 0

	icon = "gfx/interface/icons/diplomatic_treaties_articles_icons/bankroll_treaties.dds"

	maintenance_paid_by = target_country
	usage_limit = once_per_treaty

	required_inputs = {
		quantity
	}

	visible = {
		always = no
	}

	possible = {
	}

	# a borrower that breaks its loan treaty has repudiated; the monthly ledger charges it as one
	on_break = {
		scope:withdrawing_country = {
			if = {
				limit = { var:spec_sd_lender ?= scope:non_withdrawing_country }
				set_variable = { name = spec_sd_broke days = 60 }
			}
		}
	}

	quantity_min_value = {
		value = 1
	}

	quantity_max_value = {
		value = 100000000
	}

	ai = {
		treaty_categories = {
			none
		}

		quantity_input_value = {
			value = 1
		}

		evaluation_chance = {
			value = 0
		}

		article_ai_usage = {
			request
		}

		inherent_accept_score = {
			value = 0
		}
	}
}
"""

JOURNAL = """je_spec_sd_foreign_loan = {
	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	group = je_group_foreign_affairs

	activation_description = {
		always = yes
	}

	outcome = {
		flags = { hidden }
		conclusion_desc = je_standard_completion_conclusion_desc
		trigger = {
			NOT = { has_variable = spec_sd_lender }
		}
	}

	weight = 100
	should_be_pinned_by_default_uninvolved_or_context = yes
}
"""


def _event(n, root, options, immediate="", default=0, duration=3):
    opts = "".join(f"""
	option = {{
		name = spec_loans.{n}.{key}
{"		default_option = yes" + chr(10) if i == default else ""}		ai_chance = {{
			base = {chance}
		}}
{body}	}}
""" for i, (key, chance, body) in enumerate(options))
    return f"""
# {root}
spec_loans.{n} = {{
	type = country_event
	placement = ROOT

	title = spec_loans.{n}.t
	desc = spec_loans.{n}.d
	flavor = spec_loans.{n}.f

{__import__('stories').pictures({'west': 'southamerica_aristocrats'}, __import__('stories').PAINT.get(f'spec_loans.{n}'))}
	on_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"

	icon = "gfx/interface/icons/event_icons/event_newspaper.dds"

	duration = {duration}
{immediate}{opts}}}
"""


# root (the borrower) as the notes' {SRC}, saved by the event's immediate (SAVED)
def _tell_lender(key, cond=""):
    return ("\t\tscope:spec_sd_lender = {\n\t\t\tif = {\n"
            f"\t\t\t\tlimit = {{ is_player = yes{cond} }}\n"
            f"\t\t\t\tpost_notification = {key}\n\t\t\t}}\n\t\t}}\n")


# Building an option's tooltip runs its effect on the machine showing it, and a scope it saves stays in the open event
# on that machine only: a multiplayer desync (Workshop report 2026-12-05). So the borrower's events save root in their
# immediate, on every machine, and an option's own save of root (spec_sd_repudiate's, also used outside the event)
# only writes what is already there.
SAVED = "\timmediate = {\n\t\tsave_scope_as = spec_sd_borrower\n\t\tsave_scope_as = spec_note_src\n\t}\n"


def events():
    offer = ("\t\tscope:spec_sd_borrower = {\n\t\t\tset_variable = { name = spec_sd_offer value = spec_sd_offer_size }\n"
             "\t\t\tset_variable = { name = spec_sd_offer_week value = spec_sd_weekly_payment }\n"
             "\t\t\ttrigger_event = { id = spec_loans.2 days = 0 popup = yes }\n\t\t}\n")
    refuse = "\t\tremove_variable = spec_sd_offer\n\t\tremove_variable = spec_sd_offer_week\n"
    # the lender may have spent, borrowed or gone to war while the offer sat open, and the borrower may have changed too
    take = ("\t\tif = {\n\t\t\tlimit = {\n\t\t\t\tspec_sd_may_borrow = yes\n"
            "\t\t\t\tscope:spec_sd_lender = { spec_sd_can_lend = { BORROWER = root } }\n\t\t\t}\n"
            "\t\t\tspec_sd_make_loan = yes\n\t\t}\n"
            "\t\telse = {\n" + refuse.replace("\t\t", "\t\t\t") + "\t\t}\n")
    return ("namespace = spec_loans\n"
            # a player's request sits in the event list: it waits 30 days, and one left unanswered is declined, not lent
            + _event(1, "The lender decides whether to make an offer. Root is the lender.", [("a", 80, offer), ("b", 20, "")],
                     default=1, duration=30)
            + _event(2, "The borrower accepts or refuses. Root is the borrower.",
                     [("a", 75, take + _tell_lender("spec_loan_taken", " root.var:spec_sd_lender ?= this")),
                      ("b", 25, refuse + _tell_lender("spec_loan_declined"))], SAVED)
            + _event(3, "After a default ends, the borrower chooses. Root is the borrower.",
                     [("a", 70, "\t\tcustom_tooltip = spec_loans_3a_tt\n\t\tspec_sd_keep_paying = yes\n"),
                      ("b", 30, "\t\tcustom_tooltip = spec_loans_3b_tt\n\t\tspec_sd_repudiate = yes\n")], SAVED))


def _action(key, icon, selectable, potential, possible, effect, accept):
    return f"""{key} = {{
	groups = {{
		general
	}}

	requires_approval = yes
	show_confirmation_box = yes
	show_effect_in_tooltip = yes

	texture = "gfx/interface/icons/diplomatic_treaties_articles_icons/{icon}.dds"

	selectable = {{
{selectable}	}}

	potential = {{
{potential}	}}

	possible = {{
{possible}	}}

	accept_effect = {{
		custom_tooltip = {key}_tt
		hidden_effect = {{
{effect}		}}
	}}

	# the AI asks and offers through the half-yearly events (spec_loans.1 and .2), so it never proposes these
	ai = {{
		evaluation_chance = {{
			value = 0
		}}

		accept_score = {{
			add = {{
				desc = "DIPLOMATIC_ACCEPTANCE_BASE"
				value = -25  # owner 2026-12-05 (D-030), was -10: Amicable relations alone no longer carry a loan the AI does not need
			}}
{accept}			if = {{
				limit = {{
					scope:actor.relations:root >= relations_threshold:amicable
				}}
				add = {{
					desc = "DIPLOMATIC_ACCEPTANCE_RELATIONS"
					value = 20
				}}
			}}
		}}

		propose_score = {{
			value = 0
		}}

		will_propose = {{
			always = no
		}}
	}}
}}
"""


def actions():
    return ("# Loans Between Powers (foreign_loans.py): a player's way to lend to, or borrow from, a chosen country\n"
            + _action("spec_offer_loan", "bankroll_treaties",
                      "\t\tNOT = { is_country_type = decentralized }\n\t\tis_subject = no\n\t\tcountry_rank >= rank_value:major_power\n",
                      "\t\tscope:target_country = {\n\t\t\tNOT = { is_country_type = decentralized }\n\t\t\tcountry_rank < root.country_rank\n\t\t}\n",
                      "\t\tspec_sd_can_lend = { BORROWER = scope:target_country }\n\t\tscope:target_country = { spec_sd_may_borrow = yes }\n"
                      "\t\tscope:target_country.relations:root >= relations_threshold:neutral\n",
                      "\t\t\tsave_scope_as = spec_sd_lender\n\t\t\tscope:target_country = {\n\t\t\t\tsave_scope_as = spec_sd_borrower\n"
                      "\t\t\t\tspec_sd_make_loan = yes\n\t\t\t}\n",
                      # root is the AI borrower: it takes the money when it needs it
                      "\t\t\tif = {\n\t\t\t\tlimit = {\n\t\t\t\t\tOR = {\n\t\t\t\t\t\tis_at_war = yes\n\t\t\t\t\t\tscaled_debt >= 0.25\n"
                      "\t\t\t\t\t\thas_modifier = declared_bankruptcy\n\t\t\t\t\t}\n\t\t\t\t}\n"
                      "\t\t\t\tadd = {\n\t\t\t\t\tdesc = \"SPEC_SD_ACCEPT_NEED\"\n\t\t\t\t\tvalue = 50\n\t\t\t\t}\n\t\t\t}\n")
            + "\n"
            + _action("spec_seek_loan", "take_on_debt_treaties",
                      "\t\tspec_sd_may_borrow = yes\n",
                      "\t\tscope:target_country = {\n\t\t\tcountry_rank >= rank_value:major_power\n\t\t\tcountry_rank > root.country_rank\n\t\t}\n",
                      "\t\tspec_sd_may_borrow = yes\n\t\tscope:target_country = { spec_sd_can_lend = { BORROWER = root } }\n"
                      "\t\tscope:target_country.relations:root >= relations_threshold:neutral\n",
                      "\t\t\tsave_scope_as = spec_sd_borrower\n\t\t\tscope:target_country = { save_scope_as = spec_sd_lender }\n"
                      "\t\t\tspec_sd_make_loan = yes\n",
                      # root is the AI lender: it lends only while its own risk is low
                      "\t\t\tif = {\n\t\t\t\tlimit = { spec_sd_ai_will_lend = yes }\n"
                      "\t\t\t\tadd = {\n\t\t\t\t\tdesc = \"SPEC_SD_ACCEPT_SAFE\"\n\t\t\t\t\tvalue = 40\n\t\t\t\t}\n\t\t\t}\n"
                      "\t\t\telse = {\n\t\t\t\tadd = {\n\t\t\t\t\tdesc = \"SPEC_SD_ACCEPT_RISK\"\n\t\t\t\t\tvalue = -100\n\t\t\t\t}\n\t\t\t}\n"))


def build(write, k, log=False):
    write("common/script_values/spec_loan_values.txt", values().replace("{LOAN_TIE}", f"{k['LINKS']['loan']:g}"))
    write("common/scripted_triggers/spec_loan_triggers.txt", triggers(k))
    write("common/scripted_effects/spec_loan_effects.txt", effects(log))
    write("common/on_actions/spec_loan_on_actions.txt", on_actions(log))
    write("common/treaty_articles/spec_loan_articles.txt", ARTICLE)
    write("common/journal_entries/spec_loan_journal.txt", JOURNAL)
    write("common/diplomatic_actions/spec_loan_actions.txt", actions())
    write("events/spec_loan_events.txt", events())


def _loan_row(w, ctx, me, kind):
    """One loan on the Banking tab: the other country's flag and name, then what was lent at what rate, what is still
    owed and the weekly payment, and any payments missed. ctx: the other country, me: the borrower's scope."""
    val = lambda name: f"{me}.Var('{name}').GetValueWithDefault('(CFixedPoint)0')"
    missed = f"GreaterThan_CFixedPoint({val('spec_sd_missed')}, '(CFixedPoint)0')"
    line = lambda key, vis="": ("\t\ttextbox = {\n" + (f'\t\t\tvisible = "[{vis}]"\n' if vis else "")
                                + f'\t\t\tparentanchor = right\n\t\t\tautoresize = yes\n\t\t\talign = right|nobaseline\n\t\t\ttext = "{key}"\n\t\t}}\n')
    return f"""widget = {{
	datacontext = "[{ctx}]"
	size = {{ {w} 58 }}
	tooltip = "SPEC_LOAN_ROW_TT_{kind}"
	background = {{
		using = entry_bg_simple
	}}
	small_flag = {{
		position = {{ 12 0 }}
		parentanchor = vcenter
	}}
	flowcontainer = {{
		position = {{ 72 0 }}
		parentanchor = vcenter
		direction = vertical
		textbox = {{
			autoresize = yes
			max_width = {w // 2 - 80}
			elide = right
			align = left|nobaseline
			using = fontsize_large
			text = "[Country.GetNameNoFormatting]"
		}}
		textbox = {{
			autoresize = yes
			align = left|nobaseline
			using = fontsize_small
			default_format = "#weak"
			text = "SPEC_LOAN_KIND_{kind}"
		}}
	}}
	flowcontainer = {{
		position = {{ -14 0 }}
		parentanchor = right|vcenter
		direction = vertical
		ignoreinvisible = yes
{line(f"SPEC_LOAN_LENT_{kind}")}{line(f"SPEC_LOAN_LEFT_{kind}")}{line(f"SPEC_LOAN_MISSED_{kind}", missed)}	}}
}}
"""


def loans_block(w):
    """Banking tab: every loan between our government and a foreign power (owner 2026-12-05: "track this in the banking
    section ... which countries we have lent to, and what the interest is"). Each country we lend to, from its list
    on us (spec_sd_borrowers, spec_sd_lender_ledger), then the loan we owe, else a line saying there are none."""
    me = "GetPlayer.MakeScope"
    owe = f"{me}.Var('spec_sd_lender').IsSet"
    lends = f"{me}.GetList('spec_sd_borrowers')"
    rows = _loan_row(w, "Scope.GetCountry", "Country.MakeScope", "OUT")
    return f"""flowcontainer = {{
	datamodel = "[{lends}]"
	direction = vertical
	spacing = 4
	item = {{
{"".join(chr(9) * 2 + l + chr(10) for l in rows.splitlines())}	}}
}}
widget = {{
	visible = "[{owe}]"
	size = {{ {w} 58 }}
{"".join(chr(9) + l + chr(10) for l in _loan_row(w, me + ".Var('spec_sd_lender').GetCountry", me, "IN").splitlines())}}}
textbox = {{
	visible = "[And(IsDataModelEmpty({lends}), Not({owe}))]"
	size = {{ {w} 40 }}
	align = center|nobaseline
	multiline = yes
	text = "SPEC_LOAN_NONE"
}}
"""


def loc():
    tc = "SCOPE.sCountry('target_country')"
    size = f"@money![{tc}.MakeScope.ScriptValue('spec_sd_loan_size')|D]"  # vanilla's money format (owner 2026-12-05)
    me = "ROOT.GetCountry"

    def loan_rate(lender, borrower):
        """A loan's rate as it will be fixed: the lender's Bank Rate and the borrower's premium (spec_sd_interest_rate)."""
        return (f"[Add_CFixedPoint({lender}.MakeScope.ScriptValue('spec_bank_rate_pct'), "
                f"{borrower}.MakeScope.ScriptValue('spec_sd_premium_pct'))|1]%")

    def parts(lender, borrower, whose, theirs):
        return (f" ({whose} [concept_spec_credit_policy] of #v [{lender}.MakeScope.ScriptValue('spec_bank_rate_pct')|0]%#! and "
                f"#v [{borrower}.MakeScope.ScriptValue('spec_sd_premium_pct')|1]%#! for {theirs} credit rating)")

    def crisis(who):  # the lender stands at the Crisis Rate: its investors lend nothing abroad
        return f"EqualTo_CFixedPoint({who}.MakeScope.Var('spec_stance').GetValueWithDefault('(CFixedPoint)0'), '(CFixedPoint)-3')"

    rate = loan_rate(me, tc)
    our_size = "@money![ROOT.GetCountry.MakeScope.ScriptValue('spec_sd_loan_size')|D]"
    our_rate = loan_rate(tc, me)
    pool = "[concept_investment_pool]"
    crisis_rate = "[Concept('concept_spec_credit_policy','$concept_spec_credit_policy_tight$')]"
    trust = "[concept_spec_exchange] [concept_spec_trust]" if centres.ON else "standing"
    own = "[AddLocalizationIf(ROOT.GetCountry.MakeScope.Var('spec_centre_trust').IsSet, 'SPEC_SD_REPUDIATE_TRUST')]" if centres.ON else ""

    def rights(key):
        return f"[AddLocalizationIf(GreaterThan_CFixedPoint(GetPlayer.MakeScope.ScriptValue('spec_sd_dlc_now'), '(CFixedPoint)0'), '{key}')]"

    actions = {
        "spec_offer_loan": ("Offer a Loan", "Offer a Loan", "Lends money to another government, repaid weekly with interest.",
                            f"[{tc}.GetName] borrows up to #v {size}#!, a year of its income, and repays it with #v {rate}#! interest a year over #v {TERM}#! years{parts(me, tc, 'our', 'their')}. "
                            f"[SelectLocalization({crisis(me)}, 'SPEC_SD_POOL_CRISIS', 'SPEC_SD_POOL')] "
                            f"Until it is repaid, what our {pool} lent counts toward our [concept_spec_leverage]. If they repudiate the debt, we write that sum off as [concept_spec_bad_debts] and lose {trust}.",
                            "accepts our loan", "refuses our loan", "A loan offered",
                            "[INITIATOR_COUNTRY.GetName] offers to lend us money, repaid weekly with interest.",
                            "[TARGET_COUNTRY.GetName] accepts a loan from [INITIATOR_COUNTRY.GetName]",
                            "[TARGET_COUNTRY.GetName] refuses a loan from [INITIATOR_COUNTRY.GetName]"),
        "spec_seek_loan": ("Seek a Loan", "Seek a Loan", "Asks another government to lend us money, repaid weekly with interest.",
                           f"We borrow up to #v {our_size}#!, a year of our income, and repay it with #v {our_rate}#! interest a year over #v {TERM}#! years{parts(tc, me, 'their', 'our')}."
                           f"[AddLocalizationIf({crisis(tc)}, 'SPEC_SD_SEEK_CRISIS')]{rights('SPEC_SD_RIGHTS_SEEK')}",
                           "agrees to lend to us", "refuses to lend to us", "A loan requested",
                           "[INITIATOR_COUNTRY.GetName] asks us to lend them money, repaid weekly with interest.",
                           "[TARGET_COUNTRY.GetName] lends to [INITIATOR_COUNTRY.GetName]",
                           "[TARGET_COUNTRY.GetName] refuses to lend to [INITIATOR_COUNTRY.GetName]"),
    }
    out = ""
    for key, (name, propose, desc, tt, yes, no, note, note_desc, tp_yes, tp_no) in actions.items():
        out += (f' {key}: "{name}"\n {key}_action_name: "{name}"\n {key}_action_propose_name: "{propose}"\n'
                f' {key}_desc: "{desc}"\n {key}_tt: "{tt}"\n'
                f' {key}_proposal_accepted_name: "[TARGET_COUNTRY.GetName] {yes}"\n'
                f' {key}_proposal_accepted_desc: "[TARGET_COUNTRY.GetName] {yes}."\n'
                f' {key}_proposal_declined_name: "[TARGET_COUNTRY.GetName] {no}"\n'
                f' {key}_proposal_declined_desc: "[TARGET_COUNTRY.GetName] {no}."\n'
                f' {key}_proposal_notification_name: "{note}"\n {key}_proposal_notification_desc: "{note_desc}"\n'
                f' {key}_proposal_third_party_accepted_name: "{tp_yes}"\n {key}_proposal_third_party_accepted_desc: "{tp_yes}."\n'
                f' {key}_proposal_third_party_declined_name: "{tp_no}"\n {key}_proposal_third_party_declined_desc: "{tp_no}."\n')
    # the Banking tab's list (loans_block): OUT a loan we made, read on the borrower; IN the loan we owe, read on us
    for kind, me in (("OUT", "Country.MakeScope"), ("IN", "GetPlayer.MakeScope")):
        val = lambda name: f"{me}.Var('{name}').GetValueWithDefault('(CFixedPoint)0')"
        lent, owed, total = val("spec_sd_lent"), val("spec_sd_owed"), val("spec_sd_total")
        rate = (f"Divide_CFixedPoint(Subtract_CFixedPoint(Divide_CFixedPoint({total}, Max_CFixedPoint({lent}, '(CFixedPoint)1')), "
                f"'(CFixedPoint)1'), '(CFixedPoint){TERM}')")
        whose = "Their" if kind == "OUT" else "Our"
        out += (f' SPEC_LOAN_LENT_{kind}: "#v @money![{lent}|D]#! at #v [{rate}|%1]#! a year"\n'
                f' SPEC_LOAN_LEFT_{kind}: "#v @money![{owed}|D]#! still owed, #v @money![{val("spec_sd_payment")}|D]#! a week"\n'
                f' SPEC_LOAN_MISSED_{kind}: "#N @money![{val("spec_sd_missed")}|D]#! in missed payments"\n'
                f' SPEC_LOAN_ROW_TT_{kind}: "#header A Loan {"to" if kind == "OUT" else "from"} [Country.GetName]#!\\n$TOOLTIP_DELIMITER$\\n'
                f'{"We lent" if kind == "OUT" else "We borrowed"} #v @money![{lent}|D]#! at #v [{rate}|%1]#! interest a year, repaid weekly over #v {TERM}#! years. '
                f'#v @money![{owed}|D]#! of the #v @money![{total}|D]#! due is still owed.\\n\\n'
                f"{whose} credit rating is #v [{me}.ScriptValue('spec_sd_rating_now')|0]#! out of 100."
                + (f" What our {pool} put up counts toward our [concept_spec_leverage] until it is repaid, and a default there would be felt here." if kind == "OUT" else "")
                + '"\n')
    out += (' SPEC_LOAN_KIND_OUT: "Borrows from us"\n SPEC_LOAN_KIND_IN: "Lends to us"\n'
            ' SPEC_H_LOANS: "Foreign Loans"\n'
            f' SPEC_H_LOANS_TT: "#header Foreign Loans#!\\n$TOOLTIP_DELIMITER$\\nLoans between our government and foreign powers, each repaid weekly over #v {TERM}#! years. '
            'Each charges the lender\'s [concept_spec_credit_policy] and a premium for the borrower\'s credit rating, fixed when it is made. '
            'A country\'s diplomacy panel can offer or seek one."\n'
            ' SPEC_LOAN_NONE: "#weak We have no loans with foreign powers. A country\'s diplomacy panel can offer or seek one.#!"\n')
    borrower, lender = "SCOPE.sCountry('spec_sd_borrower')", "SCOPE.sCountry('spec_sd_lender')"
    b_size = f"@money![{borrower}.MakeScope.ScriptValue('spec_sd_loan_size')|D]"
    b_rate = loan_rate(lender, borrower)
    return out + f""" SPEC_SD_POOL: "Our treasury lends up to #v {STAKE:.0%}#! of our reserves and our {pool} the rest."
 SPEC_SD_POOL_CRISIS: "Our treasury lends up to #v {STAKE:.0%}#! of our reserves. At the {crisis_rate} our {pool} lends nothing abroad."
 SPEC_SD_SEEK_CRISIS: " At the {crisis_rate} only their treasury lends, so the loan may be smaller."
 SPEC_SD_ASK_POOL: "Our treasury would lend what it can spare and our investors would put up the rest from the {pool}."
 SPEC_SD_ASK_POOL_CRISIS: "At the {crisis_rate} our investors lend nothing abroad, so our treasury would lend what it can spare."
 SPEC_SD_ACCEPT_NEED: "from #b needing the money#!"
 SPEC_SD_ACCEPT_SAFE: "from #b sound finances#!"
 SPEC_SD_ACCEPT_RISK: "from #b too much risk on their books#!"
 spec_sd_no_loan_tt: "Has no foreign loan to repay or collect"
 spec_sd_rating_tt: "Has a credit rating of at least #v {RATING_MIN}#! out of 100"
 spec_sd_free_to_lend_tt: "Owes no foreign loan and has fewer than #v {MAX_OUT}#! loans out"
 spec_sd_interest_tt: "Has [concept_interest] of at least #v $interest_tier_engaged$#! in the [concept_strategic_region] of the borrower's capital"
 spec_sd_reserves_tt: "Has gold reserves of at least #v {NEED:.0%}#! of the loan"
 spec_sd_loan: "Foreign Loan"
 spec_sd_loan_desc: "A loan from one government to another, repaid through weekly payments."
 spec_sd_loan_effects_desc: "• The borrower received the money when the treaty was signed. Weekly payments continue until the loan is repaid."
 spec_sd_loan_article_short_desc: "[SOURCE_COUNTRY.GetNameNoFormatting] has lent money to [TARGET_COUNTRY.GetNameNoFormatting]"
 je_spec_sd_foreign_loan: "Foreign Loan"
 je_spec_sd_foreign_loan_reason: "We owe a foreign government #bold @money![GetPlayer.MakeScope.ScriptValue('spec_sd_owed_now')|D]#!, paid at #bold @money![GetPlayer.MakeScope.ScriptValue('spec_sd_payment_now')|D]#! a week. Our credit rating is #bold [GetPlayer.MakeScope.ScriptValue('spec_sd_rating_now')|0]#! out of 100."
 spec_loans.1.t: "[{borrower}.GetName] Seeks a Loan"
 spec_loans.1.d: "The government of [{borrower}.GetName] needs money and would borrow up to #bold {b_size}#!, repaying it with #bold {b_rate}#! interest a year over {TERM} years{parts(lender, borrower, 'our', 'their')}. [SelectLocalization({crisis(lender)}, 'SPEC_SD_ASK_POOL_CRISIS', 'SPEC_SD_ASK_POOL')] A loan would bring steady payments{rights('SPEC_SD_RIGHTS_LEND')}, but until it is repaid what our investors lent counts toward our [concept_spec_leverage], and a default there would be felt here."
 spec_loans.1.f: "Money buys more friends than cannon."
 spec_loans.1.a: "Make them an offer."
 spec_loans.1.b: "We will not lend."
 spec_loans.2.t: "An Offer from [{lender}.GetName]"
 spec_loans.2.d: "[{lender}.GetName] offers us a loan of #bold @money![ROOT.GetCountry.Var('spec_sd_offer').GetValue|D]#!. We would repay #bold @money![ROOT.GetCountry.Var('spec_sd_offer_week').GetValue|D]#! a week for {TERM} years{rights('SPEC_SD_RIGHTS_OFFER')}."
 spec_loans.2.f: "Every loan has a price, and not all of it is interest."
 spec_loans.2.a: "We need the money."
 spec_loans.2.b: "We will not sell ourselves."
 spec_loans.3.t: "Our Foreign Debt"
 spec_loans.3.d: "Our default has ended, but we still owe a foreign government. We missed payments, and it expects us to honour the debt. We can keep paying, with a penalty on what we missed, or refuse to pay at all."
 spec_loans.3.f: "A nation's word is only as good as its last payment."
 spec_loans.3.a: "We will keep paying."
 spec_loans.3.b: "Repudiate the debt."
 spec_loans_3a_tt: "What we missed stays owed, with #N 10%#! added to it."
 spec_loans_3b_tt: "Our lender writes the loan off{rights('SPEC_SD_RIGHTS_LOSE')} and our credit rating falls so low that no power will lend to us for years.{own}"
 SPEC_SD_REPUDIATE_TRUST: " Our [concept_spec_exchange] loses #N {centres.PANIC_OVER_CUT:.0%}#! of its [concept_spec_trust]."
 SPEC_SD_RIGHTS_SEEK: " Their investors gain the right to build here."
 SPEC_SD_RIGHTS_LEND: " and open its economy to our investors"
 SPEC_SD_RIGHTS_OFFER: ", and their investors would gain the right to build here"
 SPEC_SD_RIGHTS_LOSE: ", its investors lose their rights here,"
"""
