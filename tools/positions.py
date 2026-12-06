"""Company tools (owner 2026-12-05, "Approve all"): the state guarantees its own companies, and our Exchange's
speculators buy stakes, sell short and buy options to buy, in companies at home or abroad.

A company's share price is BASE plus its prosperity (script spec_pos_price in company scope, GUI Company.GetProsperity).
Guarantee (own companies, at most GU_MAX, free, GU_MONTHS long): the building types of its company type get GU_TP
throughput in our country, from a country static modifier per set of building types (spec_gu<s>_<i>), applied and
removed by its index (spec_gu_t_<s>), so the removal works after a disband. Each month its prosperity is below LINE the
treasury pays gdp x GU_PAY / 12 x the gap / LINE. A term ending at LINE or more gives GU_TRUST Trust.
Stake (any company, COST of our GDP): a monthly dividend of DIVIDEND a year at prosperity 100; sold any time for the
amount x price now / price paid. Short (foreign only, COST of our GDP as margin): closed for the amount x (2 - price
now / price at open), no floor; a blue chip shorted stays Fragile. Option (PREMIUM of our GDP): for OPTION_MONTHS we may
buy a COST stake at the price when bought; at the end it lapses. At most MAX stakes, shorts and options, one per
company (the company's spec_pos_by list holds who has one). All need an Exchange. A company gone: its guarantee ends, a
stake or short settles at BASE, an option lapses.
AI, yearly: with an Exchange and AI_RESERVE stakes' worth of gold, it guarantees its most prosperous company and buys a
stake in a random foreign blue chip. It never shorts or buys options.

Slots on the country: guarantees spec_gu_co_<s>, spec_gu_m_<s> (months left), spec_gu_t_<s> (modifier index);
positions spec_pos_k_<n> (1 stake, 2 short, 3 option), spec_pos_co_<n>, spec_pos_px_<n> (price paid, at open, the
strike), spec_pos_amt_<n> (what was put in, an option's stake), spec_pos_m_<n> (an option's months left).
spec_pos_any marks a country with any, so the monthly pulse skips the rest."""
import re
import sys

import bluechips
import companies
import tuning
from game_path import GAME
from market_tab import W, ind, header, block

BASE = 50                                          # the share price at prosperity 0
GU_MAX = tuning.get("POS_GU_MAX", 2)               # guarantees at once
GU_MONTHS = tuning.get("POS_GU_MONTHS", 60)        # a guarantee's term
GU_TP = tuning.get("POS_GU_TP", 0.05)              # throughput for its building types in our country
GU_PAY = tuning.get("POS_GU_PAY", 0.01)            # of our GDP a year, paid at prosperity 0
LINE = tuning.get("POS_GU_LINE", 50)               # the treasury pays below this prosperity; a term ending at it or more earns Trust
GU_TRUST = tuning.get("POS_GU_TRUST", 3)
COST = tuning.get("POS_COST", 0.02)                # of our GDP: a stake, a short's margin, an option's stake
DIVIDEND = tuning.get("POS_DIVIDEND", 0.05)        # a stake's yearly dividend at prosperity 100
RELATIONS = tuning.get("POS_RELATIONS", 15)        # with the owner: a foreign stake +, a short -
PREMIUM = tuning.get("POS_PREMIUM", 0.002)         # of our GDP, an option's price
OPTION_MONTHS = tuning.get("POS_OPTION_MONTHS", 24)
MAX = tuning.get("POS_MAX", 5)                     # stakes, shorts and options at once
AI_RESERVE = tuning.get("POS_AI_RESERVE", 3)       # stakes' worth of gold an AI keeps before it buys

STAKE, SHORT, OPTION = 1, 2, 3
SLOTS = range(1, MAX + 1)
GUS = range(1, GU_MAX + 1)
EXCH = bluechips.EXCH
ME = "GetPlayer.MakeScope"
ICONS = {"guarantee": "gfx/interface/icons/ig_trait_icons/treasury_bonds.dds",
         "stake": "gfx/interface/icons/invention_icons/joint_stock_companies.dds",
         "short": "gfx/interface/icons/generic_icons/trend_down.dds",
         "option": "gfx/interface/icons/generic_icons/trend_up.dds"}


def groups(game=GAME):
    """[(building types, company types)]: each set of building types with a throughput modifier, the company types
    owning it. ponytail: vanilla's modifier types only; a mod's building type without one in vanilla is skipped."""
    known = set()
    for f in (game / "common/modifier_type_definitions").glob("*.txt"):
        known |= set(re.findall(r"^(building_\w+?)_throughput_add\s*=", f.read_text(encoding="utf-8-sig"), re.M))
    out = {}
    for co, bts in sorted(companies._companies(game).items()):
        key = tuple(sorted({b for b in bts if b in known and b.removeprefix("building_") not in companies.NO_THROUGHPUT}))
        if key:
            out.setdefault(key, []).append(co)
    return sorted(out.items())


# -- script ------------------------------------------------------------------------------------------------

def values():
    slot = lambda n: f"""spec_pos_now_{n} = {{  # its share price now, {BASE} once the company is gone
	value = {BASE}
	if = {{
		limit = {{ has_variable = spec_pos_co_{n} exists = var:spec_pos_co_{n} }}
		var:spec_pos_co_{n} = {{ add = prosperity }}
	}}
}}
spec_pos_value_{n} = {{  # what closing it pays: a stake its shares, a short its margin and the fall, an option nothing
	value = 0
	if = {{
		limit = {{ var:spec_pos_k_{n} ?= {STAKE} }}
		value = spec_pos_now_{n}
		multiply = var:spec_pos_amt_{n}
		divide = var:spec_pos_px_{n}
	}}
	else_if = {{
		limit = {{ var:spec_pos_k_{n} ?= {SHORT} }}
		value = spec_pos_now_{n}
		divide = var:spec_pos_px_{n}
		multiply = -1
		add = 2
		multiply = var:spec_pos_amt_{n}
	}}
}}
spec_pos_gain_{n} = {{  # against what we put in; an option's, what buying its stake now would gain
	value = 0
	if = {{
		limit = {{ var:spec_pos_k_{n} ?= {SHORT} }}
		value = spec_pos_value_{n}
		subtract = var:spec_pos_amt_{n}
	}}
	else_if = {{
		limit = {{ has_variable = spec_pos_k_{n} }}
		value = spec_pos_now_{n}
		multiply = var:spec_pos_amt_{n}
		divide = var:spec_pos_px_{n}
		subtract = var:spec_pos_amt_{n}
	}}
}}
spec_pos_dividend_{n} = {{  # a month: the amount x {DIVIDEND:g} / 12 x prosperity / 100
	value = 0
	if = {{
		limit = {{ var:spec_pos_k_{n} ?= {STAKE} has_variable = spec_pos_co_{n} exists = var:spec_pos_co_{n} }}
		var:spec_pos_co_{n} = {{ add = prosperity }}
		multiply = var:spec_pos_amt_{n}
		divide = {round(1200 / DIVIDEND)}
	}}
}}
"""
    gu = lambda s: f"""spec_gu_pay_{s} = {{  # a month: gdp x {GU_PAY:g} / 12 x ({LINE} - prosperity) / {LINE}
	value = 0
	if = {{
		limit = {{ has_variable = spec_gu_co_{s} exists = var:spec_gu_co_{s} }}
		value = {LINE}
		var:spec_gu_co_{s} = {{ subtract = prosperity }}
		min = 0
		multiply = gdp
		divide = {round(12 * LINE / GU_PAY)}
	}}
}}
"""
    return (f"# Company tools (positions.py)\n"
            f"spec_pos_price = {{  # company scope: its share price\n\tvalue = prosperity\n\tadd = {BASE}\n}}\n"
            f"spec_pos_cost = {{  # a stake, a short's margin, an option's stake\n\tvalue = gdp\n\tmultiply = {COST:g}\n}}\n"
            f"spec_pos_premium = {{\n\tvalue = gdp\n\tmultiply = {PREMIUM:g}\n}}\n"
            f"spec_gu_pay_max = {{  # the most a guarantee pays a month\n\tvalue = gdp\n\tdivide = {round(12 / GU_PAY)}\n}}\n"
            + "".join(slot(n) for n in SLOTS) + "".join(gu(s) for s in GUS))


def triggers():
    free = lambda name, ns: "OR = { " + " ".join(f"NOT = {{ has_variable = {name.format(n)} }}" for n in ns) + " }"
    return (f"# Company tools (positions.py)\n"
            f"spec_pos_room = {{ {free('spec_pos_k_{}', SLOTS)} }}\n"
            f"spec_gu_room = {{ {free('spec_gu_co_{}', GUS)} }}\n"
            "# country scope, with scope:spec_co: we hold no stake, short or option in it\n"
            "spec_pos_new = { scope:spec_co = { NOT = { is_target_in_variable_list = { name = spec_pos_by target = root } } } }\n"
            "# company scope, for the AI: a blue chip root holds nothing in\n"
            "spec_pos_ai_pick = { has_variable = spec_blue_chip NOT = { is_target_in_variable_list = { name = spec_pos_by target = root } } }\n")


# each requirement: its tooltip line and its trigger (country scope, scope:spec_co the company)
REQ = {"exch": ("SPEC_POS_REQ_EXCH", EXCH),
       "own": ("SPEC_POS_REQ_OWN", "scope:spec_co = { owner = root }"),
       "foreign": ("SPEC_POS_REQ_FOREIGN", "scope:spec_co = { NOT = { owner = root } }"),
       "gu_room": ("SPEC_POS_REQ_GU_ROOM", "spec_gu_room = yes"),
       "gu_new": ("SPEC_POS_REQ_GU_NEW", "scope:spec_co = { NOT = { has_variable = spec_gu } }"),
       "room": ("SPEC_POS_REQ_ROOM", "spec_pos_room = yes"),
       "new": ("SPEC_POS_REQ_NEW", "spec_pos_new = yes"),
       "cost": ("SPEC_POS_REQ_COST", "gold_reserves >= spec_pos_cost"),
       "premium": ("SPEC_POS_REQ_COST", "gold_reserves >= spec_pos_premium")}
ACTIONS = {"guarantee": ("exch", "own", "gu_room", "gu_new"),
           "stake": ("exch", "room", "new", "cost"),
           "short": ("exch", "foreign", "room", "new", "cost"),
           "option": ("exch", "room", "new", "premium")}


def _sgui(name, reqs, effect, saved=True):
    """A scripted GUI whose is_valid lists each requirement as a tooltip line, met or not (BuildTooltip), and whose
    effect checks them again, as the click can come a frame after the state changed."""
    lines = "".join(f"\t\tcustom_tooltip = {{ text = {key} {trigger} }}\n" for key, trigger in reqs)
    plain = " ".join(trigger for _, trigger in reqs)
    return (f"spec_sgui_{name} = {{\n\tscope = country\n" + ("\tsaved_scopes = { spec_co }\n" if saved else "")
            + f"\tis_valid = {{\n{lines}\t}}\n\teffect = {{\n\t\tif = {{\n\t\t\tlimit = {{ {plain} }}\n"
            f"{ind(effect, 3)}\t\t}}\n\t}}\n}}\n")


def sguis():
    out = "# Company tools (positions.py): the four actions on scope:spec_co, then each slot's\n"
    out += "".join(_sgui(f"pos_{a}", [REQ[r] for r in reqs], "spec_gu_take = yes\n" if a == "guarantee" else f"spec_pos_{a} = yes\n")
                   for a, reqs in ACTIONS.items())
    for n in SLOTS:
        out += _sgui(f"pos_close_{n}", [("SPEC_POS_REQ_HELD", f"has_variable = spec_pos_k_{n}")], f"spec_pos_close = {{ N = {n} }}\n", False)
        out += _sgui(f"pos_exercise_{n}", [("SPEC_POS_REQ_HELD", f"var:spec_pos_k_{n} ?= {OPTION}"),
                                           ("SPEC_POS_REQ_STAKE", f"gold_reserves >= var:spec_pos_amt_{n}")],
                     f"spec_pos_exercise = {{ N = {n} }}\n", False)
    for s in GUS:
        out += _sgui(f"gu_end_{s}", [("SPEC_POS_REQ_HELD", f"has_variable = spec_gu_co_{s}")], f"spec_gu_end = {{ S = {s} }}\n", False)
    return out


def effects():
    gs = groups()
    start = "".join(f"\t{'if' if i == 1 else 'else_if'} = {{\n\t\tlimit = {{ scope:spec_co = {{ OR = {{ "
                    + " ".join(f"is_company_type = company_type:{c}" for c in cos) + " } } }\n"
                    f"\t\tset_variable = {{ name = spec_gu_t_$S$ value = {i} }}\n\t\tadd_modifier = {{ name = spec_gu$S$_{i} }}\n\t}}\n"
                    for i, (_, cos) in enumerate(gs, 1))
    stop = "".join(f"\t{'if' if i == 1 else 'else_if'} = {{\n\t\tlimit = {{ var:spec_gu_t_$S$ = {i} }}\n"
                   f"\t\tremove_modifier = spec_gu$S$_{i}\n\t}}\n" for i in range(1, len(gs) + 1))
    first = lambda test, call: "".join(f"\t{'if' if n == 1 else 'else_if'} = {{\n\t\tlimit = {{ NOT = {{ has_variable = {test.format(n)} }} }}\n"
                                       f"\t\t{call.format(n)}\n\t}}\n" for n in (GUS if "gu" in test else SLOTS))
    owner = lambda value: (f"\tif = {{\n\t\tlimit = {{ scope:spec_co = {{ NOT = {{ owner = root }} }} }}\n"
                           f"\t\tchange_relations = {{ country = scope:spec_co.owner value = {value} }}\n\t}}\n")
    co = lambda v: f"has_variable = {v} exists = var:{v}"
    trust = bluechips._gain(GU_TRUST, "\t\t\t\t")
    return f"""# Company tools (positions.py). Country scope unless marked; scope:spec_co the company acted on.

# a guarantee in slot $S$
spec_gu_start = {{
	set_variable = {{ name = spec_gu_co_$S$ value = scope:spec_co }}
	set_variable = {{ name = spec_gu_m_$S$ value = {GU_MONTHS} }}
	set_variable = {{ name = spec_gu_t_$S$ value = 0 }}
	set_variable = spec_pos_any
	scope:spec_co = {{ set_variable = spec_gu }}
	# its company type's building types: a set with no throughput modifier keeps index 0 and no modifier
{start}}}
spec_gu_take = {{
{first("spec_gu_co_{}", "spec_gu_start = {{ S = {} }}")}}}
spec_gu_end = {{
{stop}	if = {{
		limit = {{ {co("spec_gu_co_$S$")} }}
		var:spec_gu_co_$S$ = {{ remove_variable = spec_gu }}
	}}
	remove_variable = spec_gu_co_$S$
	remove_variable = spec_gu_m_$S$
	remove_variable = spec_gu_t_$S$
}}
spec_gu_month = {{
	if = {{
		limit = {{ has_variable = spec_gu_co_$S$ }}
		if = {{
			limit = {{ NOT = {{ exists = var:spec_gu_co_$S$ }} }}
			spec_gu_end = {{ S = $S$ }}
		}}
		else = {{
			add_treasury = {{ value = spec_gu_pay_$S$ multiply = -1 }}
			change_variable = {{ name = spec_gu_m_$S$ add = -1 }}
			if = {{
				limit = {{ var:spec_gu_m_$S$ <= 0 }}
				if = {{
					limit = {{ {EXCH} var:spec_gu_co_$S$ = {{ prosperity >= {LINE} }} }}
{ind(trust, 1)}				}}
				spec_gu_end = {{ S = $S$ }}
			}}
		}}
	}}
}}

# a stake, short or option ($K$) in slot $N$
spec_pos_open = {{
	set_variable = {{ name = spec_pos_k_$N$ value = $K$ }}
	set_variable = {{ name = spec_pos_co_$N$ value = scope:spec_co }}
	set_variable = {{ name = spec_pos_px_$N$ value = scope:spec_co.spec_pos_price }}
	set_variable = {{ name = spec_pos_amt_$N$ value = spec_pos_cost }}
	set_variable = {{ name = spec_pos_m_$N$ value = {OPTION_MONTHS} }}
	set_variable = spec_pos_any
	scope:spec_co = {{ add_to_variable_list = {{ name = spec_pos_by target = root }} }}
}}
spec_pos_buy = {{
{first("spec_pos_k_{}", "spec_pos_open = {{ N = {} K = $K$ }}")}}}
spec_pos_stake = {{
	add_treasury = {{ value = spec_pos_cost multiply = -1 }}
	spec_pos_buy = {{ K = {STAKE} }}
{owner(RELATIONS)}}}
spec_pos_short = {{
	add_treasury = {{ value = spec_pos_cost multiply = -1 }}
	spec_pos_buy = {{ K = {SHORT} }}
{owner(-RELATIONS)}	scope:spec_co = {{
		if = {{
			limit = {{ has_variable = spec_blue_chip }}
			spec_pos_fragile = yes
		}}
	}}
}}
spec_pos_option = {{
	add_treasury = {{ value = spec_pos_premium multiply = -1 }}
	spec_pos_buy = {{ K = {OPTION} }}
}}
spec_pos_close = {{  # sell a stake, close a short, let an option lapse; a company gone settles at {BASE}
	add_treasury = spec_pos_value_$N$
	if = {{
		limit = {{ {co("spec_pos_co_$N$")} }}
		var:spec_pos_co_$N$ = {{ remove_list_variable = {{ name = spec_pos_by target = root }} }}
	}}
	remove_variable = spec_pos_k_$N$
	remove_variable = spec_pos_co_$N$
	remove_variable = spec_pos_px_$N$
	remove_variable = spec_pos_amt_$N$
	remove_variable = spec_pos_m_$N$
}}
spec_pos_exercise = {{  # the option's stake, bought at its strike
	add_treasury = {{ value = var:spec_pos_amt_$N$ multiply = -1 }}
	set_variable = {{ name = spec_pos_k_$N$ value = {STAKE} }}
	if = {{
		limit = {{ {co("spec_pos_co_$N$")} var:spec_pos_co_$N$ = {{ NOT = {{ owner = root }} }} }}
		change_relations = {{ country = var:spec_pos_co_$N$.owner value = {RELATIONS} }}
	}}
}}
spec_pos_month = {{
	if = {{
		limit = {{ has_variable = spec_pos_k_$N$ }}
		if = {{
			limit = {{ OR = {{ NOT = {{ has_variable = spec_pos_co_$N$ }} NOT = {{ exists = var:spec_pos_co_$N$ }} }} }}
			spec_pos_close = {{ N = $N$ }}
		}}
		else_if = {{
			limit = {{ var:spec_pos_k_$N$ = {STAKE} }}
			add_treasury = spec_pos_dividend_$N$
		}}
		else_if = {{
			limit = {{ var:spec_pos_k_$N$ = {SHORT} }}
			var:spec_pos_co_$N$ = {{
				if = {{
					limit = {{ has_variable = spec_blue_chip }}
					spec_pos_fragile = yes
				}}
			}}
		}}
		else = {{
			change_variable = {{ name = spec_pos_m_$N$ add = -1 }}
			if = {{
				limit = {{ var:spec_pos_m_$N$ <= 0 }}
				spec_pos_close = {{ N = $N$ }}
			}}
		}}
	}}
}}
# company scope: Fragile past the next monthly pulse, never shortening a longer spell (a Bear Raid's)
spec_pos_fragile = {{
	set_local_variable = {{ name = spec_pos_until value = {{ value = game_date add = 35 }} }}
	if = {{
		limit = {{ OR = {{ NOT = {{ has_variable = spec_bc_fragile }} var:spec_bc_fragile < local_var:spec_pos_until }} }}
		{bluechips.timed_status("spec_bc_fragile", 35)}
	}}
}}
"""


def on_actions():
    month = "".join(f"\t\t\tspec_gu_month = {{ S = {s} }}\n" for s in GUS) + "".join(f"\t\t\tspec_pos_month = {{ N = {n} }}\n" for n in SLOTS)
    held = " ".join([f"has_variable = spec_gu_co_{s}" for s in GUS] + [f"has_variable = spec_pos_k_{n}" for n in SLOTS])
    return f"""# Company tools (positions.py)
on_monthly_pulse_country = {{
	on_actions = {{ spec_pos_monthly }}
}}
on_yearly_pulse_country = {{
	on_actions = {{ spec_pos_yearly }}
}}
spec_pos_monthly = {{
	effect = {{
		if = {{
			limit = {{ has_variable = spec_pos_any }}
{month}			if = {{
				limit = {{ NOR = {{ {held} }} }}
				remove_variable = spec_pos_any
			}}
		}}
	}}
}}
# the AI guarantees its most prosperous company and buys into a foreign blue chip; it never shorts or buys options
spec_pos_yearly = {{
	effect = {{
		if = {{
			limit = {{
				is_player = no
				{EXCH}
				gold_reserves >= {{ value = spec_pos_cost multiply = {AI_RESERVE} }}
			}}
			if = {{
				limit = {{ spec_gu_room = yes any_company = {{ NOT = {{ has_variable = spec_gu }} }} }}
				ordered_company = {{
					limit = {{ NOT = {{ has_variable = spec_gu }} }}
					order_by = prosperity
					save_scope_as = spec_co
				}}
				spec_gu_take = yes
			}}
			if = {{
				limit = {{ spec_pos_room = yes }}
				random_country = {{
					limit = {{ NOT = {{ this = root }} any_company = {{ spec_pos_ai_pick = yes }} }}
					random_company = {{
						limit = {{ spec_pos_ai_pick = yes }}
						save_scope_as = spec_co
						root = {{ spec_pos_stake = yes }}
					}}
				}}
			}}
		}}
	}}
}}
"""


def modifiers():
    out = "# Company tools (positions.py): a guarantee's throughput, one per slot and set of building types\n"
    for s in GUS:
        for i, (bts, _) in enumerate(groups(), 1):
            out += f"spec_gu{s}_{i} = {{\n\ticon = {ICONS['guarantee']}\n" + "".join(f"\t{b}_throughput_add = {GU_TP:g}\n" for b in bts) + "}\n"
    return out


# -- interface ---------------------------------------------------------------------------------------------

SCOPE = f"GuiScope.SetRoot({ME}).AddScope('spec_co', Company.MakeScope).End"
PLAIN = f"GuiScope.SetRoot({ME}).End"
PICK = "GetVariableSystem.HasValue('spec_pos_pick', Company.GetCompanyType.GetKey)"
PRICE = f"Add_CFixedPoint(Company.GetProsperity, '(CFixedPoint){BASE}')"


def sg(name, call, scope=SCOPE):
    return f"GetScriptedGui('spec_sgui_{name}').{call}({scope})"


def toggle():
    """For a row of the Companies section, under its Strength: opens the row's action strip, or closes it."""
    one = lambda vis, click: f"""button_icon_round_action = {{
	size = {{ 22 22 }}
	parentanchor = bottom|hcenter
	position = {{ 0 -5 }}
	visible = "[{vis}]"
	onclick = "[{click}]"
	tooltip = "SPEC_POS_TOGGLE_TT"
	blockoverride "icon_size" {{ size = {{ 70% 70% }} }}
	blockoverride "icon" {{
		texture = "{ICONS['stake']}"
	}}
}}
"""
    return (one(f"Not({PICK})", "GetVariableSystem.Set('spec_pos_pick', Company.GetCompanyType.GetKey)")
            + one(PICK, "GetVariableSystem.Clear('spec_pos_pick')"))


SHOWN = {"guarantee": "Company.GetCountry.IsLocalPlayer", "short": "Not(Company.GetCountry.IsLocalPlayer)"}


def strip():
    """Under an open row: a labelled button for each action that fits the company. A button that cannot act says why
    in its tooltip, each requirement met or not."""
    btn = lambda a: f"""button = {{
	using = default_button
	size = {{ 150 32 }}
{f'	visible = "[{SHOWN[a]}]"' + chr(10) if a in SHOWN else ""}	enabled = "[{sg('pos_' + a, 'IsValid')}]"
	onclick = "[{sg('pos_' + a, 'Execute')}]"
	tooltip = "SPEC_POS_{a.upper()}_TT"
	icon = {{
		position = {{ 8 0 }}
		size = {{ 24 24 }}
		parentanchor = vcenter
		texture = "{ICONS[a]}"
	}}
	textbox = {{
		position = {{ 38 0 }}
		size = {{ 108 32 }}
		parentanchor = vcenter
		align = left|nobaseline
		elide = right
		text = "SPEC_POS_{a.upper()}"
	}}
}}
"""
    return f"""widget = {{
	visible = "[{PICK}]"
	size = {{ {W} 44 }}
	background = {{
		using = entry_bg_simple
	}}
	flowcontainer = {{
		parentanchor = center
		spacing = 8
		ignoreinvisible = yes
{ind("".join(btn(a) for a in ACTIONS), 2)}	}}
}}
"""


def _button(key, vis, name, tip):
    return f"""button = {{
	using = default_button
	size = {{ 74 28 }}
{f'	visible = "[{vis}]"' + chr(10) if vis else ""}	enabled = "[{sg(name, 'IsValid', PLAIN)}]"
	onclick = "[{sg(name, 'Execute', PLAIN)}]"
	tooltip = "{tip}"
	text = "{key}"
}}
"""


def _row(shown, company, kind, figure, figure_tip, buttons):
    return f"""widget = {{
	visible = "[{shown}]"
	size = {{ {W} 46 }}
	background = {{
		using = entry_bg_simple
	}}
	widget = {{
		datacontext = "[{company}]"
		size = {{ 276 46 }}
		icon = {{
			position = {{ 8 0 }}
			size = {{ 36 36 }}
			parentanchor = vcenter
			texture = "[Company.GetCompanyType.GetIcon]"
		}}
		flowcontainer = {{
			position = {{ 52 0 }}
			parentanchor = vcenter
			direction = vertical
			textbox = {{
				size = {{ 220 20 }}
				align = left|nobaseline
				using = elide_fontsize_min
				default_format = "#header"
				text = "[Company.GetNameNoFormatting]"
			}}
			textbox = {{
				size = {{ 220 18 }}
				align = left|nobaseline
				using = fontsize_small
				elide = right
				text = "{kind}"
			}}
		}}
	}}
	textbox = {{
		position = {{ 276 0 }}
		size = {{ 94 46 }}
		parentanchor = vcenter
		align = right|nobaseline
		text = "{figure}"
		tooltip = "{figure_tip}"
	}}
	flowcontainer = {{
		position = {{ -8 0 }}
		parentanchor = right|vcenter
		spacing = 4
		ignoreinvisible = yes
{ind(buttons, 2)}	}}
}}
"""


def positions():
    """Our Positions, under the companies while the window shows our own country: each guarantee, then each stake,
    short and option, with what it is worth now and its buttons."""
    var = lambda n: f"{ME}.Var('{n}')"
    is_k = lambda n, k: f"EqualTo_CFixedPoint({var(f'spec_pos_k_{n}')}.GetValueWithDefault('(CFixedPoint)0'), '(CFixedPoint){k}')"
    rows = "".join(_row(f"{var(f'spec_gu_co_{s}')}.IsSet", f"{var(f'spec_gu_co_{s}')}.GetCompany", f"SPEC_GU_KIND_{s}",
                        f"SPEC_GU_PAY_{s}", "SPEC_GU_PAY_TT", _button("SPEC_POS_END", "", f"gu_end_{s}", "SPEC_POS_END_TT"))
                   for s in GUS)
    rows += "".join(_row(f"{var(f'spec_pos_k_{n}')}.IsSet", f"{var(f'spec_pos_co_{n}')}.GetCompany", f"SPEC_POS_KIND_{n}",
                         f"SPEC_POS_GAIN_{n}", f"SPEC_POS_GAIN_{n}_TT",
                         _button("SPEC_POS_SELL", is_k(n, STAKE), f"pos_close_{n}", f"SPEC_POS_SELL_TT_{n}")
                         + _button("SPEC_POS_CLOSE", is_k(n, SHORT), f"pos_close_{n}", f"SPEC_POS_CLOSE_TT_{n}")
                         + _button("SPEC_POS_EXERCISE", is_k(n, OPTION), f"pos_exercise_{n}", f"SPEC_POS_EXERCISE_TT_{n}")
                         + _button("SPEC_POS_LAPSE", is_k(n, OPTION), f"pos_close_{n}", "SPEC_POS_LAPSE_TT"))
                    for n in SLOTS)
    none = "Not(" + _or([f"{var(f'spec_gu_co_{s}')}.IsSet" for s in GUS] + [f"{var(f'spec_pos_k_{n}')}.IsSet" for n in SLOTS]) + ")"
    body = f"""flowcontainer = {{
	direction = vertical
	parentanchor = hcenter
	ignoreinvisible = yes
	spacing = 2
{ind(rows, 1)}}}
textbox = {{
	size = {{ {W} 30 }}
	parentanchor = hcenter
	visible = "[{none}]"
	align = center|nobaseline
	text = "SPEC_POS_NONE"
}}
"""
    return f"""flowcontainer = {{
	direction = vertical
	parentanchor = hcenter
	visible = "[Country.IsLocalPlayer]"
{ind(block(header("SPEC_H_POSITIONS"), body), 1)}}}
"""


def _or(tests):
    out = tests[-1]
    for t in reversed(tests[:-1]):
        out = f"Or({t}, {out})"
    return out


PANEL_ANCHOR = "\t\t\t\t\t\t\t\t### DISBAND COMPANY\n"


def panel_patch(gui):
    """Vanilla's companies panel (gui/companies_panel.gui) with our three actions for our own companies as round icon
    buttons before Disband, in type company_item, as the disband button is drawn."""
    if gui.count(PANEL_ANCHOR) != 1:
        sys.exit(f"companies_panel.gui changed, can't find: {PANEL_ANCHOR!r}")
    btn = lambda a: f"""### {a.upper()} (Speculative Markets, positions.py)
button_icon_round_action = {{
	size = {{ 26 26 }}
	onclick = "[{sg('pos_' + a, 'Execute')}]"
	enabled = "[{sg('pos_' + a, 'IsValid')}]"
	tooltip = "SPEC_POS_{a.upper()}_TT"
	blockoverride "icon_size" {{ size = {{ 70% 70% }} }}
	blockoverride "icon" {{
		texture = "{ICONS[a]}"
	}}
}}
"""
    ours = "".join(btn(a) for a in ACTIONS if a != "short")
    return gui.replace(PANEL_ANCHOR, ind(ours, 8) + PANEL_ANCHOR)


# -- localization --------------------------------------------------------------------------------------------

def loc():
    sv = lambda n: f"{ME}.ScriptValue('{n}')"
    var = lambda n: f"{ME}.Var('{n}').GetValueWithDefault('(CFixedPoint)0')"
    money = lambda x: f"@money!#v [{x}|D]#!"
    why = lambda a: f"\\n\\n[{sg('pos_' + a, 'BuildTooltip')}]"
    price = f"#v [{PRICE}|0]#!"
    out = (" SPEC_POS_TOGGLE_TT: \"#header Shares in [Company.GetNameNoFormatting]#!\\n$TOOLTIP_DELIMITER$\\n"
           f"Its share price is {price}, #v {BASE}#! plus its [concept_prosperity]. Click to see what we can do with its shares.\"\n"
           " SPEC_POS_GUARANTEE: \"Guarantee\"\n SPEC_POS_STAKE: \"Buy a Stake\"\n SPEC_POS_SHORT: \"Sell Short\"\n SPEC_POS_OPTION: \"Option to Buy\"\n"
           " SPEC_POS_GUARANTEE_TT: \"#header State Guarantee#!\\n$TOOLTIP_DELIMITER$\\n"
           f"The state stands behind [Company.GetNameNoFormatting] for #v {GU_MONTHS // 12}#! years. Its buildings in our country get "
           f"#P +{GU_TP * 100:g}%#! [concept_throughput]. While its [concept_prosperity] is below #v {LINE}#!, our treasury pays up to "
           f"{money(sv('spec_gu_pay_max'))} a month to keep it going, more the lower it falls.\\n\\n"
           f"If it ends the term at #v {LINE}#! [concept_prosperity] or more, our [concept_spec_exchange] gains #P {GU_TRUST}#! [concept_spec_trust]. "
           f"We can guarantee #v {GU_MAX}#! companies at once.{why('guarantee')}\"\n"
           " SPEC_POS_STAKE_TT: \"#header Buy a Stake#!\\n$TOOLTIP_DELIMITER$\\n"
           f"We buy {money(sv('spec_pos_cost'))} of shares in [Company.GetNameNoFormatting] at a share price of {price}. Each month it pays "
           f"us a dividend, up to #v {DIVIDEND * 100:g}%#! a year by its [concept_prosperity]. We can sell whenever we like, for what the shares are worth then."
           "[AddLocalizationIf(Not(Company.GetCountry.IsLocalPlayer), 'SPEC_POS_STAKE_FOREIGN')]"
           f"{why('stake')}\"\n"
           f" SPEC_POS_STAKE_FOREIGN: \"\\n\\n[Company.GetCountry.GetName] will think better of us for it, #P +{RELATIONS}#! [concept_relations].\"\n"
           " SPEC_POS_SHORT_TT: \"#header Sell Short#!\\n$TOOLTIP_DELIMITER$\\n"
           f"Our speculators bet against [Company.GetNameNoFormatting], putting up {money(sv('spec_pos_cost'))} as margin at a share price of {price}. "
           "When we close the bet we get the margin back with what the price has fallen, or less what it has risen. "
           "Should the price double we lose it all, and beyond that we pay more.\\n\\n"
           f"[Company.GetCountry.GetName] will resent it, #N -{RELATIONS}#! [concept_relations]. A [concept_spec_blue_chip] we bet against stays "
           f"#N Fragile#! while we do.{why('short')}\"\n"
           " SPEC_POS_OPTION_TT: \"#header Option to Buy#!\\n$TOOLTIP_DELIMITER$\\n"
           f"For {money(sv('spec_pos_premium'))} we buy the right to buy {money(sv('spec_pos_cost'))} of shares in [Company.GetNameNoFormatting] "
           f"at today's share price of {price}, at any time in the next #v {OPTION_MONTHS}#! months. If the price rises we buy cheap. "
           f"If not, we let it lapse and lose only what we paid.{why('option')}\"\n"
           " SPEC_POS_REQ_EXCH: \"We have an [concept_spec_exchange]\"\n"
           " SPEC_POS_REQ_OWN: \"It is one of our companies\"\n"
           " SPEC_POS_REQ_FOREIGN: \"It is a foreign company\"\n"
           f" SPEC_POS_REQ_GU_ROOM: \"We guarantee fewer than #v {GU_MAX}#! companies\"\n"
           " SPEC_POS_REQ_GU_NEW: \"We do not guarantee it already\"\n"
           f" SPEC_POS_REQ_ROOM: \"We hold fewer than #v {MAX}#! stakes, shorts and options\"\n"
           " SPEC_POS_REQ_NEW: \"We hold no stake, short or option in it\"\n"
           " SPEC_POS_REQ_COST: \"We have the [concept_gold_reserves] to pay for it\"\n"
           " SPEC_POS_REQ_STAKE: \"We have the [concept_gold_reserves] to buy the stake\"\n"
           " SPEC_POS_REQ_HELD: \"We still hold it\"\n"
           " SPEC_H_POSITIONS: \"Our Positions\"\n"
           " SPEC_H_POSITIONS_TT: \"#header Our Positions#!\\n$TOOLTIP_DELIMITER$\\nThe companies our state guarantees, and the stakes, "
           "shorts and options we hold. To start one, open the shares of a company under its Strength.\"\n"
           " SPEC_POS_NONE: \"#low We guarantee no companies and hold no shares#!\"\n"
           " SPEC_POS_SELL: \"Sell\"\n SPEC_POS_CLOSE: \"Close\"\n SPEC_POS_EXERCISE: \"Buy\"\n SPEC_POS_LAPSE: \"Let Lapse\"\n SPEC_POS_END: \"End\"\n"
           " SPEC_POS_LAPSE_TT: \"Give up the option. What we paid for it is lost.\"\n"
           f" SPEC_POS_END_TT: \"End the guarantee now. Its buildings lose the [concept_throughput], and it earns our [concept_spec_exchange] no [concept_spec_trust].\"\n"
           f" SPEC_GU_PAY_TT: \"While its [concept_prosperity] is below #v {LINE}#!, our treasury pays up to {money(sv('spec_gu_pay_max'))} a month to "
           "keep it going, more the lower it falls.\"\n"
           " SPEC_GU_FREE: \"#P No cost#!\"\n")
    for s in GUS:
        pay = sv(f"spec_gu_pay_{s}")
        out += (f" SPEC_GU_KIND_{s}: \"State Guarantee, #v [{var(f'spec_gu_m_{s}')}|0]#! months left\"\n"
                f" SPEC_GU_PAY_{s}: \"[SelectLocalization(GreaterThan_CFixedPoint({pay}, '(CFixedPoint)0'), 'SPEC_GU_PAY_NOW_{s}', 'SPEC_GU_FREE')]\"\n"
                f" SPEC_GU_PAY_NOW_{s}: \"#N @money![{pay}|D]#! a month\"\n")
    for n in SLOTS:
        px, now, amt = f"#v [{var(f'spec_pos_px_{n}')}|0]#!", f"#v [{sv(f'spec_pos_now_{n}')}|0]#!", var(f"spec_pos_amt_{n}")
        k = var(f"spec_pos_k_{n}")
        pick = lambda keys: ("[SelectLocalization(EqualTo_CFixedPoint(" + k + f", '(CFixedPoint){SHORT}'), '{keys[1]}', "
                             f"SelectLocalization(EqualTo_CFixedPoint({k}, '(CFixedPoint){OPTION}'), '{keys[2]}', '{keys[0]}'))]")
        out += (f" SPEC_POS_KIND_{n}: \"{pick([f'SPEC_POS_KIND_{n}_{x}' for x in (1, 2, 3)])}\"\n"
                f" SPEC_POS_KIND_{n}_1: \"Stake bought at {px}, now {now}\"\n"
                f" SPEC_POS_KIND_{n}_2: \"Short opened at {px}, now {now}\"\n"
                f" SPEC_POS_KIND_{n}_3: \"Option at {px}, now {now}, #v [{var(f'spec_pos_m_{n}')}|0]#! months left\"\n"
                f" SPEC_POS_GAIN_{n}: \"@money![{sv(f'spec_pos_gain_{n}')}|v+=D]\"\n"
                f" SPEC_POS_GAIN_{n}_TT: \"{pick([f'SPEC_POS_GAIN_{n}_TT_{x}' for x in (1, 2, 3)])}\"\n"
                f" SPEC_POS_GAIN_{n}_TT_1: \"Our shares are worth {money(sv(f'spec_pos_value_{n}'))}. We paid {money(amt)} for them.\"\n"
                f" SPEC_POS_GAIN_{n}_TT_2: \"Closing the bet now returns {money(sv(f'spec_pos_value_{n}'))} of the {money(amt)} we put up.\"\n"
                f" SPEC_POS_GAIN_{n}_TT_3: \"What buying its stake of {money(amt)} at {px} would gain us today.\"\n"
                f" SPEC_POS_SELL_TT_{n}: \"Sell our shares for {money(sv(f'spec_pos_value_{n}'))}.\"\n"
                f" SPEC_POS_CLOSE_TT_{n}: \"Close the bet. Our treasury gets @money![{sv(f'spec_pos_value_{n}')}|v+=D] back.\"\n"
                f" SPEC_POS_EXERCISE_TT_{n}: \"Buy {money(amt)} of shares at {px}. Today they are at {now}."
                f"\\n\\n[{sg(f'pos_exercise_{n}', 'BuildTooltip', PLAIN)}]\"\n")
    # the guarantee's country modifiers
    for s in GUS:
        out += "".join(f" spec_gu{s}_{i}: \"State Guarantee\"\n" for i in range(1, len(groups()) + 1))
    return out


def build(write):
    write("common/script_values/spec_pos_values.txt", values())
    write("common/scripted_triggers/spec_pos_triggers.txt", triggers())
    write("common/scripted_effects/spec_pos_effects.txt", effects())
    write("common/scripted_guis/spec_pos_sguis.txt", sguis())
    write("common/static_modifiers/spec_pos_modifiers.txt", modifiers())
    write("common/on_actions/spec_pos_on_actions.txt", on_actions())
    write("gui/companies_panel.gui", panel_patch((GAME / "gui/companies_panel.gui").read_text(encoding="utf-8-sig")))


if __name__ == "__main__":
    gs = groups()
    text = loc()
    files = {"values": values(), "triggers": triggers(), "effects": effects(), "sguis": sguis(), "modifiers": modifiers(),
             "on_actions": on_actions(), "panel": panel_patch((GAME / "gui/companies_panel.gui").read_text(encoding="utf-8-sig")),
             "gui": toggle() + strip() + positions()}
    for name, f in files.items():
        assert f.count("{") == f.count("}"), name
        assert not re.search(r"[=<>] -?\d+\.\d{5,}\b", f), name  # the game misreads long decimals
    # every company type owning a throughput building is on the ladder once, every set has its modifier in each slot
    on = [c for _, cos in gs for c in cos]
    assert len(on) == len(set(on)) and len(gs) > 50, len(gs)
    assert files["effects"].count("is_company_type = ") == len(on)
    assert files["modifiers"].count("_throughput_add = ") == GU_MAX * sum(len(b) for b, _ in gs)
    assert not any(f"building_{b}_throughput" in files["modifiers"] for b in companies.NO_THROUGHPUT)
    # the numbers approved 2026-12-05
    assert (BASE, GU_MAX, GU_MONTHS, GU_TP, GU_PAY, LINE, GU_TRUST) == (50, 2, 60, 0.05, 0.01, 50, 3)
    assert (COST, DIVIDEND, RELATIONS, PREMIUM, OPTION_MONTHS, MAX) == (0.02, 0.05, 15, 0.002, 24, 5)
    assert "divide = 24000" in files["values"] and "divide = 60000" in files["values"] and "divide = 1200" in files["values"]
    # what closing pays: a stake at price now / paid, a short at 2 - now / at open (no floor), an option nothing
    stake = lambda amt, px, now: amt * now / px
    short = lambda amt, px, now: amt * (2 - now / px)
    assert stake(100, 100, 150) == 150 and short(100, 100, 150) == 50 and short(100, 100, 250) == -50
    # the actions and their requirements, each a tooltip line; the panel gets no short (our own companies only)
    for a, reqs in ACTIONS.items():
        block_ = files["sguis"].split(f"spec_sgui_pos_{a} = {{")[1].split("\n}\n")[0]
        assert block_.count("custom_tooltip") == len(reqs) and "saved_scopes = { spec_co }" in block_, a
    assert "pos_short" not in files["panel"] and files["panel"].count("button_icon_round_action") == 4
    assert "foreign" in ACTIONS["short"] and "own" in ACTIONS["guarantee"] and all("exch" in r for r in ACTIONS.values())
    # every key the GUI and loc name is defined; shown text in the game's voice, no colons, semicolons or dashes
    keys = set(re.findall(r"^ ([\w.]+):", text, re.M))
    used = set(re.findall(r'"(SPEC_[A-Z0-9_]+)"', "".join(files.values()))) | set(re.findall(r"'(SPEC_[A-Z0-9_]+)'", text))
    used |= set(re.findall(r"text = (SPEC_[A-Z0-9_]+)", files["sguis"]))
    assert used <= keys, sorted(used - keys)
    assert len(keys) == text.count("\n"), "a duplicate key"
    for line in text.splitlines():
        shown = re.sub(r"\[[^\]]*\]|#\w+|@\w+!|\$\w+\$|\\n", "", line.split(":", 1)[1])
        assert not re.search(r"[:;]| - |–|—", shown), line
    print("ok", len(gs), "building sets")
