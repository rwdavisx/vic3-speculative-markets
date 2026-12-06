"""The Hall (EXCHANGE_REPLAN 2.5): the Exchange's building, five levels. Each level above the first is a place on the
Board (a quoted good) and raises where Trust rests. Raising it costs weeks of income, takes MONTHS, and needs a finance
technology (TECH), a Standing and, in the seat, a share of the Financial District levels of the world's largest (world(); owner 2026-12-05: districts
grow on their own over the game and no one builds them, so a share of the largest, not a fixed count). Moving the seat
drops it a level. Country variables: spec_hall (1 to 5), spec_hall_build (months left), spec_board_slots (the Board's
places, read by exchanges.py). Global: spec_fd_top, spec_hall_fd_1..4 (the levels each raise calls for).
Owner 2026-12-05: "Yes" to building the Hall next; the numbers are the replan's draft (5.1).
An Exchange first seen without a Hall gets 1 + its Standing, so a save keeps its Board slots, but no Hall its finance
technologies have not opened.
The AI raises its Hall under the same rules and cost, once its savings cover it. ponytail: no toast when a Hall is
finished."""
import tuning

ON = tuning.get("EXCHANGE_ON", 1) and tuning.get("EXCH_HALL_ON", 1)
NAMES = ["Coffee House", "Exchange Hall", "Bourse", "Grand Bourse", "Palace of Commerce"]
TOP = len(NAMES)
# owner 2026-12-05: "much harder to obtain and also locked behind finance technologies to help pace / gate it with
# game progress", then "make the requirements harder" (tuned in tuning.json, "They should be added to tuning"). Each
# raise needs a finance technology, an era apart (the first three are the Lending Limit's, leverage.LADDER_TECHS)
TECH = tuning.get("HALL_TECH", ("central_banking", "investment_banks", "international_exchange_standards",
                                "modern_financial_instruments"))
FD_SHARE = tuning.get("HALL_FD_SHARE", (0.1, 0.25, 0.5, 0.75))  # the seat's Financial Districts as a share of the world's largest, to raise from level 1, 2, 3, 4
SHARE_WORDS = {0.1: "a tenth of", 0.25: "a quarter of", 0.5: "half", 0.75: "three quarters of", 0.9: "nine tenths of"}
NEED_FD = lambda i: f"[GetGlobalVariable('spec_hall_fd_{i}').GetValue|0]"  # the levels to raise from level i, for the loc
NEED_STAND = tuning.get("HALL_NEED_STAND", (0, 1, 2, 3))    # the Standing each needs
WEEKS = tuning.get("HALL_WEEKS", (8, 12, 16, 20))           # weeks of income each costs
MONTHS = tuning.get("HALL_MONTHS", 12)
REST = tuning.get("HALL_REST", 4)                           # Trust's resting point, for each level above the first
MERCHANT = tuning.get("HALL_MERCHANT_SLOT", 1)              # a Merchants' Bourse's extra place (charter 1)
STAND_WORDS = ["Provincial", "National", "International", "World Centre"]
P = "Country.MakeScope"
# each Hall's flavour, the last line of its tooltip in vanilla's #lore style: one sentence, of the period
LORE = ["Brokers meet over coffee and seal their bargains with a handshake.",
        "A hall of our own at last, with a bell to open the day and a Board upon the wall.",
        "Colonnades and a great trading floor, raised to be seen from across the square.",
        "A landmark of the city, where the prices of half a continent are cried each morning.",
        "Marble, copper and glass. The merchants of the world set their watches by its bell."]
SLOTS = "spec_board_slots" if ON else "spec_exch_stand"     # the country variable the Board's places are read from


def values():
    if not ON:
        return ""
    cost = "".join(f"\t{'if' if i == 0 else 'else_if'} = {{\n\t\tlimit = {{ spec_hall_lv = {i + 1} }}\n\t\tmultiply = {w:g}\n\t}}\n"
                   for i, w in enumerate(WEEKS)) + "\telse = {\n\t\tmultiply = 0\n\t}\n"
    return (f"""# the Hall (hall.py)
spec_hall_lv = {{
	value = 1  # every country trades in a Coffee House (owner 2026-12-05); founding opens an Exchange Hall
	if = {{
		limit = {{ has_variable = spec_exch_on }}
		value = 2
	}}
	if = {{
		limit = {{ has_variable = spec_hall }}
		value = var:spec_hall
	}}
}}

spec_board_slots_v = {{
	value = spec_hall_lv
	subtract = 1
	if = {{
		limit = {{ var:spec_exch_known ?= 1 }}
		add = {MERCHANT:g}
	}}
}}

spec_hall_cost = {{
	value = fixed_income
{cost}	min = 0
}}

spec_hall_cost_neg = {{
	value = spec_hall_cost
	multiply = -1
}}

# the Overview's bar: the level, and the share built of the next
spec_hall_bar = {{
	value = spec_hall_lv
	if = {{
		limit = {{ has_variable = spec_hall_build }}
		add = {{ value = {MONTHS} subtract = var:spec_hall_build divide = {MONTHS} }}
	}}
}}

""")


def triggers():
    if not ON:
        return ""
    by = "".join(f"""	{'trigger_if' if i == 0 else 'trigger_else_if'} = {{
		limit = {{ spec_hall_lv = {i + 1} }}
		custom_tooltip = {{
			text = spec_hall_tech_{i + 1}_tt
			has_technology_researched = {TECH[i]}
		}}
		custom_tooltip = {{
			text = spec_hall_fd_{i + 1}_tt
			exists = var:spec_exch_seat
			has_global_variable = spec_hall_fd_{i + 1}
			var:spec_exch_seat = {{ spec_seat_fd >= global_var:spec_hall_fd_{i + 1} }}
		}}
""" + (f"""		custom_tooltip = {{
			text = spec_hall_stand_{NEED_STAND[i]}_tt
			has_variable = spec_exch_stand
			var:spec_exch_stand >= {NEED_STAND[i]}
		}}
""" if NEED_STAND[i] else "") + "\t}\n" for i in range(TOP - 1))
    return f"""
spec_can_hall_raise = {{
	hidden_trigger = {{  # the track is only drawn with both, so its requirement lines leave them out
		has_variable = spec_centre_trust
		has_variable = spec_hall
	}}
	custom_tooltip = {{
		text = spec_hall_idle_tt
		NOT = {{ has_variable = spec_hall_build }}
	}}
	custom_tooltip = {{
		text = spec_hall_top_tt
		spec_hall_lv < {TOP}
	}}
{by}}}
"""


def effects():
    if not ON:
        return ""
    return f"""spec_hall_raise = {{
	add_treasury = spec_hall_cost_neg
	set_variable = {{ name = spec_hall_build value = {MONTHS} }}
}}

# the seat moves: the old building is left behind
spec_hall_drop = {{
	if = {{
		limit = {{ has_variable = spec_hall_build }}
		remove_variable = spec_hall_build
	}}
	if = {{
		limit = {{ has_variable = spec_hall var:spec_hall > 2 }}  # never below the Exchange Hall founding gave
		change_variable = {{ name = spec_hall add = -1 }}
	}}
	set_variable = {{ name = spec_board_slots value = spec_board_slots_v }}
}}

"""


def world(t="\t"):
    """In spec_rank_centres before the countries: the most Financial District levels in any state of the world, and
    the levels each raise calls for in the seat, a share of those rounded up and never below 1."""
    if not ON:
        return ""
    u = t + "\t"
    return (f"{t}# the Hall (hall.py): the world's largest Financial District, and the share of it each Hall calls for\n"
            f"{t}set_global_variable = {{ name = spec_fd_top value = 0 }}\n"
            f"{t}ordered_state = {{\n{u}limit = {{ has_building = building_financial_district }}\n{u}order_by = spec_seat_fd\n"
            f"{u}set_global_variable = {{ name = spec_fd_top value = spec_seat_fd }}\n{t}}}\n"
            + "".join(f"{t}set_global_variable = {{ name = spec_hall_fd_{i} value = {{ value = global_var:spec_fd_top multiply = {s:g} ceiling = yes min = 1 }} }}\n"
                      for i, s in enumerate(FD_SHARE, 1)))


def month(t):
    """In the ranking pass, for each founded Exchange."""
    if not ON:
        return ""
    u, w = t + "\t", t + "\t\t"
    # never past the Halls its finance technologies open (owner 2026-12-06: countries started above an Exchange Hall
    # "because they dont have the techs researched yet"): each level above the Exchange Hall needs TECH[1], TECH[2]..
    cap = " ".join(f"{'if' if i == 1 else 'else_if'} = {{ limit = {{ NOT = {{ has_technology_researched = {TECH[i]} }} }} max = {i + 1} }}"
                   for i in range(1, TOP - 1))
    first = f"value = 1 if = {{ limit = {{ has_variable = spec_exch_stand }} add = var:spec_exch_stand }} min = 2 {cap}"
    # on its second pass: a new game's first pass runs before the Standings are given (France a World Centre in a Coffee House).
    # Founding gives an Exchange Hall (owner 2026-12-05: "founding .. bumps you up to the first level after coffee
    # house hall"), so an older save's Exchange in a Coffee House moves up
    return (f"{t}if = {{\n{u}limit = {{ NOT = {{ has_variable = spec_hall }} has_variable = spec_hall_seen }}\n{u}set_variable = {{ name = spec_hall value = {{ {first} }} }}\n{t}}}\n"
            f"{t}if = {{\n{u}limit = {{ has_variable = spec_hall var:spec_hall < 2 }}\n{u}set_variable = {{ name = spec_hall value = 2 }}\n"
            f"{u}remove_variable = spec_hall_build  # the masons' raise to it is done by that\n{t}}}\n"
            f"{t}set_variable = spec_hall_seen\n"
            f"{t}if = {{\n{u}limit = {{ has_variable = spec_hall_build }}\n{u}change_variable = {{ name = spec_hall_build add = -1 }}\n"
            f"{u}if = {{\n{w}limit = {{ var:spec_hall_build <= 0 }}\n{w}remove_variable = spec_hall_build\n"
            f"{w}if = {{\n{w}\tlimit = {{ spec_hall_lv < {TOP} }}\n{w}\tset_variable = {{ name = spec_hall value = {{ value = spec_hall_lv add = 1 }} }}\n{w}}}\n{u}}}\n{t}}}\n"
            # the AI raises it as the player does, under the same rules and cost, when its savings cover the cost
            # (owner 2026-12-05: "The AI should pay too"). ponytail: no reserve kept back; add one if AIs run dry after
            f"{t}if = {{\n{u}limit = {{ is_player = no spec_can_hall_raise = yes in_default = no gold_reserves >= spec_hall_cost }}\n"
            f"{u}spec_hall_raise = yes\n{t}}}\n"
            f"{t}set_variable = {{ name = spec_board_slots value = spec_board_slots_v }}\n")


def rest_part():
    """centres.rest_parts: Trust's resting point, for each level above the first."""
    return [("hall", "has_variable = spec_hall var:spec_hall > 1", f"value = var:spec_hall subtract = 1 multiply = {REST:g}")] if ON and REST else []


def sgui():
    return """
spec_sgui_hall_raise = {
	scope = country
	is_valid = { spec_can_hall_raise = yes }
	effect = { spec_hall_raise = yes }
}
""" if ON else ""


def _name(lv_expr, key="SPEC_HALL_N_"):
    """Localization picks for a level 1..TOP held in lv_expr: its name, or with key SPEC_HALL_A_ its name after "A"."""
    picks = "".join(f"SelectLocalization(LessThan_CFixedPoint({lv_expr}, '(CFixedPoint){i + 0.5:g}'), '{key}{i}', " for i in range(1, TOP))
    return f"[{picks}'{key}{TOP}'{')' * (TOP - 1)}]"


def seat_name(scope):
    """The seat line's start (exchanges.hero): "A Grand Bourse" for the Hall of the Exchange in scope."""
    return _name(f"{scope}.ScriptValue('spec_hall_lv')", "SPEC_HALL_A_")


TRACK_X, NODE, OURS, BAND = 33, 44, 58, 360  # the track's line under the rank badge; a Hall's disc, ours larger; the dark band


def track(y0, y1, own=True):
    """The five Halls down the painting's left edge under the world rank badge, from the Coffee House at the foot to the
    Palace of Commerce at the head (exchanges.hero; owner 2026-12-05: option C of three mockups, "more polished and well
    padded and aligned ... without text etc clashing with background"). Laid out as vanilla's institution level track
    (politics_panel_institutions.gui:740): each Hall on a disc (circle_bg_simple, those not yet raised on the dark one),
    joined by a vertical bar that fills from the foot to ours, and on toward the next while the masons work. Ours stands
    larger with its name beside it; the next carries its name in grey, the months left, or vanilla's plus button that
    raises it (own). The painting darkens toward the edge under them, as vanilla's banners fade, so the words read
    against any painting. y0, y1: the track's top and foot. own=False: another's Exchange, without the button or the
    tooltips that speak of us."""
    import icons
    lv = f"{P}.ScriptValue('spec_hall_lv')"
    build = f"{P}.Var('spec_hall_build')"
    cmp = lambda op, n: f"{op}_CFixedPoint({lv}, '(CFixedPoint){n:g}')"
    at = lambda i: f"And({cmp('GreaterThan', i - 0.5)}, {cmp('LessThan', i + 0.5)})"
    gui = lambda f: f"GetScriptedGui('spec_sgui_hall_raise').{f}(GuiScope.SetRoot({P}).End)"
    pitch = (y1 - y0) / TOP
    cy = lambda i: round(y0 + pitch * (TOP - i + 0.5))
    x = TRACK_X
    tip = lambda key: f'\ttooltip = "{key}"\n' if own else ""

    def disc(vis, size, rim, pic, extra="", over=""):
        return f"""	widget = {{
		visible = "[{vis}]"
		size = {{ 100% 100% }}
		icon = {{
			size = {{ {size} {size} }}
			parentanchor = center
			texture = "gfx/interface/backgrounds/round_button_bg.dds"
		}}
		icon = {{
			size = {{ {size} {size} }}
			parentanchor = center
			using = {rim}
		}}
		icon = {{
			size = {{ {size - 4} {size - 4} }}
			parentanchor = center
			texture = "{pic}"
{extra}		}}
{over}	}}
"""

    # owner 2026-12-05: a Hall not yet ours looks locked and dark; the next one's lock gives way to the button that
    # raises it once it can be raised, and while the masons work a ring fills round it over the months
    grey = "\t\t\talpha = 0.4\n\t\t\tcolor = { 0.35 0.35 0.35 1 }\n"
    lock = """		icon = {
			size = { 22 22 }
			parentanchor = center
			texture = "gfx/interface/buttons/button_icons/lock.dds"
		}
"""
    can = f"And(Country.IsLocalPlayer, {gui('IsValid')})"
    ring = f"""		round_progress_default = {{
			size = {{ {NODE + 8} {NODE + 8} }}
			parentanchor = center
			value = "[FixedPointToFloat(Divide_CFixedPoint(Subtract_CFixedPoint('(CFixedPoint){MONTHS}', {build}.GetValue), '(CFixedPoint){MONTHS}'))]"
		}}
"""
    plus = f"""		button_icon_plus_action = {{
			size = {{ 28 28 }}
			parentanchor = center
			onclick = "[{gui('Execute')}]"
			tooltip = "SPEC_HALL_RAISE_TT"
		}}
"""

    def node(i):
        pic = icons.path(f"hallicon_{i}")
        idle = f"And({at(i - 1)}, Not({build}.IsSet))"
        return (f"widget = {{\n\tposition = {{ {x - OURS // 2} {cy(i) - OURS // 2} }}\n\tsize = {{ {OURS} {OURS} }}\n"
                + tip(f"SPEC_HALL_SEG_TT_{i}")
                + disc(at(i), OURS, "circle_bg_simple", pic)
                + disc(cmp("GreaterThan", i + 0.5), NODE, "circle_bg_simple", pic)
                + disc(f"Or({cmp('LessThan', i - 1.5)}, " + (f"And({idle}, Not({can})))" if own else f"{idle})"),
                       NODE, "circle_bg_simple_dark", pic, grey, lock)
                + (disc(f"And({idle}, {can})", NODE, "circle_bg_simple_dark", pic, grey, plus) if own else "")
                + disc(f"And({at(i - 1)}, {build}.IsSet)", NODE, "circle_bg_simple_dark", pic, "\t\t\talpha = 0.7\n", ring)
                + "}\n")

    # ours: its name beside it, in the header's colour and size
    names = "".join(f"""textbox = {{
	visible = "[{at(i)}]"
	position = {{ {x + OURS // 2 + 10} {cy(i)} }}
	widgetanchor = left|vcenter
	autoresize = yes
	align = nobaseline
	using = fontsize_large
	default_format = "#header"
	text = "SPEC_HALL_N_{i}"
{tip("SPEC_H_HALL_TT")}}}
""" for i in range(1, TOP + 1))
    # the next: its name in grey, and the months left while it rises (the button that raises it is on its disc)
    nexts = "".join(f"""flowcontainer = {{
	visible = "[{at(i - 1)}]"
	position = {{ {x + NODE // 2 + 10} {cy(i)} }}
	widgetanchor = left|vcenter
	direction = vertical
	ignoreinvisible = yes
	textbox = {{
		autoresize = yes
		align = nobaseline
		default_format = "#grey"
		text = "SPEC_HALL_N_{i}"
{tip(f"SPEC_HALL_SEG_TT_{i}")}	}}
	textbox = {{
		visible = "[{build}.IsSet]"
		autoresize = yes
		align = nobaseline
		using = fontsize_small
		text = "SPEC_HALL_RISING_N"
{tip("SPEC_HALL_RISING_TT")}	}}
}}
""" for i in range(2, TOP + 1))
    fill = (f"FixedPointToFloat(Divide_CFixedPoint(Subtract_CFixedPoint({P}.ScriptValue('spec_hall_bar'), '(CFixedPoint)1'), "
            f"'(CFixedPoint){TOP - 1}'))")
    return f"""widget = {{
	size = {{ {BAND} {y1 + 8} }}
	alwaystransparent = yes
	icon = {{
		size = {{ {BAND} {y1 + 8} }}
		texture = "gfx/interface/backgrounds/white.dds"
		color = {{ 0.04 0.04 0.05 1 }}
		alpha = 0.8
		modify_texture = {{
			texture = "gfx/interface/masks/fade_horizontal_right.dds"
			spriteType = Corneredstretched
			spriteborder = {{ 0 0 }}
			blend_mode = alphamultiply
		}}
	}}
	default_progressbar_horizontal = {{
		position = {{ {x - 4} {cy(TOP)} }}
		size = {{ 8 {cy(1) - cy(TOP)} }}
		blockoverride "direction" {{
			direction = vertical
		}}
		blockoverride "values" {{
			min = 0
			max = 1
			value = "[{fill}]"
		}}
	}}
""" + "".join("\t" + l + "\n" if l else "\n" for n in [node(i) for i in range(1, TOP + 1)] + [names, nexts] for l in n.splitlines()) + "}\n"


def loc():
    if not ON:
        return ""
    lv = f"{P}.ScriptValue('spec_hall_lv')"
    nxt = f"Add_CFixedPoint({lv}, '(CFixedPoint)1')"
    build = f"{P}.Var('spec_hall_build')"
    weeks = "[" + "".join(f"SelectLocalization(LessThan_CFixedPoint({lv}, '(CFixedPoint){i + 1.5:g}'), 'SPEC_HALL_W_{i}', " for i in range(TOP - 2)) \
            + f"'SPEC_HALL_W_{TOP - 2}'" + ")" * (TOP - 2) + "]"
    fd = "[GetBuildingType('building_financial_district').GetName]"
    share = lambda i: f"{SHARE_WORDS.get(FD_SHARE[i], f'{FD_SHARE[i] * 100:g} percent of')} the world's largest"
    tech = lambda i: f"[GetTechnology('{TECH[i]}').GetName]"
    # each Hall above the Coffee House costs one institution level's Bureaucracy (founding.values, spec_exch_upkeep_one);
    # owner 2026-12-06 "i thought we added beaurocracy and i dont see it in tooltip"
    one = f"{P}.ScriptValue('spec_exch_upkeep_one')"
    upkeep = lambda n: f"#N [Multiply_CFixedPoint({one}, '(CFixedPoint){n}')|0]#! [concept_bureaucracy]"
    needs = lambda i: (f"{tech(i)}, a {fd} of level #v {NEED_FD(i + 1)}#! or more in our seat ({share(i)})"
                       + (f", #v {STAND_WORDS[NEED_STAND[i]]}#! Standing" if NEED_STAND[i] else "")
                       + f", #v {WEEKS[i]:g}#! weeks of our income and {upkeep(1)} more")
    steps = "".join(f"\\n#v {NAMES[i + 1]}#! calls for {needs(i)}" for i in range(TOP - 1))
    from exchanges import QG, QGS, BOARD
    goods = lambda n: f"#v {n}#! {QG if n == 1 else QGS} on our {BOARD}"
    return ("".join(f' SPEC_HALL_N_{i}: "{n}"\n' for i, n in enumerate(NAMES, 1))
            + "".join(f' SPEC_HALL_W_{i}: "{w:g}"\n' for i, w in enumerate(WEEKS))
            + ' concept_spec_hall: "Hall"\n'
            f' concept_spec_hall_desc: "The roof a [concept_country]\'s [concept_spec_exchange] trades under. Most begin in the back room of a #v {NAMES[0]}#!, '
            f'and the greatest end in a #v {NAMES[-1]}#!. Each grander Hall gives the {BOARD} room for one more {QG} and raises the resting point of its [concept_spec_trust]."\n'
            + "".join(f' SPEC_HALL_A_{i}: "{"An" if n[0] in "AEIOU" else "A"} {n}"\n' for i, n in enumerate(NAMES, 1))
            + f' SPEC_HALL_RISING_N: "#bold [{build}.GetValue|0] [SelectLocalization(GreaterThan_CFixedPoint({build}.GetValue, \'(CFixedPoint)1\'), \'SPEC_HALL_MONTHS\', \'SPEC_HALL_MONTH\')]#!"\n'
            ' SPEC_HALL_MONTHS: "months"\n SPEC_HALL_MONTH: "month"\n'
            f' SPEC_HALL_RISING_TT: "#header {_name(nxt)}#!\\n$TOOLTIP_DELIMITER$\\nThe masons are at work, and its doors open in #v [{build}.GetValue|0]#! [SelectLocalization(GreaterThan_CFixedPoint({build}.GetValue, \'(CFixedPoint)1\'), \'SPEC_HALL_MONTHS\', \'SPEC_HALL_MONTH\')]."\n'
            + f' SPEC_HALL_SEG_TT_1: "#header {NAMES[0]}#!\\n$TOOLTIP_DELIMITER$\\n{goods(0)}\\n$TOOLTIP_DELIMITER$\\n#lore {LORE[0]}#!"\n'
            + "".join(f' SPEC_HALL_SEG_TT_{i + 1}: "#header {NAMES[i]}#!\\n$TOOLTIP_DELIMITER$\\n{goods(i)}\\n#P +{REST * i:g}#! to the resting point of our [concept_spec_trust]'
                      f'\\nCosts {upkeep(i)}'
                      # the next Hall's needs as vanilla's met and unmet lines, while it is next and no work runs (owner
                      # 2026-12-05 "if some condition needs to be true and its not.. show it"); a later one's in a sentence
                      # the Exchange Hall comes with founding (owner 2026-12-05), not with a raise
                      + ("\\n$TOOLTIP_DELIMITER$\\nFounding our [concept_spec_exchange] opens it." if i == 1 else
                         f"\\n$TOOLTIP_DELIMITER$\\n[SelectLocalization(And(EqualTo_CFixedPoint({lv}, '(CFixedPoint){i}'), Not({build}.IsSet)), 'SPEC_HALL_SEG_REQ', 'SPEC_HALL_SEG_CALLS_{i + 1}')]")
                      + f'\\n$TOOLTIP_DELIMITER$\\n#lore {LORE[i]}#!"\n SPEC_HALL_SEG_CALLS_{i + 1}: "It calls for {needs(i - 1)}."\n'
                      for i in range(1, TOP))
            + f" SPEC_HALL_SEG_REQ: \"[GetScriptedGui('spec_sgui_hall_raise').IsValidTooltip(GuiScope.SetRoot({P}).End)]\"\n"
            # each level's needs in one short line, for the Board's locked places (exchanges.board); the share, the cost
            # and the seat are in its tooltip (owner 2026-12-05: "way too long when locked")
            + "".join(f' SPEC_HALL_CALLS_{i + 1}: "Needs {tech(i - 1)}, a level #v {NEED_FD(i)}#! {fd}'
                      + (f" and #v {STAND_WORDS[NEED_STAND[i - 1]]}#! Standing" if NEED_STAND[i - 1] else "") + '"\n'
                      for i in range(1, TOP)) +
            f' SPEC_H_HALL_TT: "#header {_name(lv)}#!\\n$TOOLTIP_DELIMITER$\\nThe roof our [concept_spec_exchange] trades under. Each [concept_spec_hall] grander than a '
            f'#v {NAMES[0]}#! gives our {BOARD} room for one more {QG} and adds #P +{REST:g}#! to the resting point of our [concept_spec_trust], '
            f'and costs {upkeep(1)}, as much as a level of an [concept_institution].\\n\\n'
            f'A new Hall takes #v {MONTHS}#! months to raise. Should our Exchange move its seat, the old building stays behind with any work the masons have begun, and our Hall falls a level.'
            f'#indent_newline:3 {steps}#!"\n'
            f' SPEC_HALL_RAISE_TT: "#header Raise the Hall#!\\nThe masons need #v {MONTHS}#! months to raise our #v {_name(nxt)}#!. When its doors open our {BOARD} gains room for one more {QG}, '
            f'and the resting point of our [concept_spec_trust] rises by #P {REST:g}#!. The work costs #v {weeks}#! weeks of our income, '
            f"#v @money![{P}.ScriptValue('spec_hall_cost')|D]#!, and the new Hall costs {upkeep(1)} more for as long as it stands."
            # what stands in the way, only while something does: the cost is in the sentence, and the engine's own line
            # for it read "loses -3488589.19"
            f"[AddLocalizationIf(Not(GetScriptedGui('spec_sgui_hall_raise').IsValid(GuiScope.SetRoot({P}).End)), 'SPEC_HALL_RAISE_WHY')]\"\n"
            f" SPEC_HALL_RAISE_WHY: \"\\n$TOOLTIP_DELIMITER$\\n[GetScriptedGui('spec_sgui_hall_raise').IsValidTooltip(GuiScope.SetRoot({P}).End)]\"\n"
            ' spec_hall_idle_tt: "We are not already raising a Hall"\n'
            f' spec_hall_top_tt: "Our Hall is not yet a #v {NAMES[-1]}#!"\n'
            + "".join(f' spec_hall_tech_{i + 1}_tt: "We have researched {tech(i)}"\n' for i in range(TOP - 1))
            + "".join(f' spec_hall_fd_{i + 1}_tt: "Our seat has a {fd} of level #v {NEED_FD(i + 1)}#! or more ({share(i)})"\n' for i in range(TOP - 1))
            + "".join(f' spec_hall_stand_{s}_tt: "Our [concept_spec_exchange] holds #v {STAND_WORDS[s]}#! Standing or better"\n' for s in sorted(set(NEED_STAND)) if s))


if __name__ == "__main__":
    for s in (values(), triggers(), effects(), world(), month("\t"), sgui(), track(70, 332), track(70, 332, False)):
        assert s.count("{") == s.count("}"), s
    assert world().count("name = spec_hall_fd_") == TOP - 1 and triggers().count("global_var:spec_hall_fd_") == TOP - 1
    assert "(half the world's largest)" in loc() and "spec_hall_fd_4_tt" in loc()
    assert triggers().count("trigger_else_if") == TOP - 2 and "spec_hall_stand_0_tt" not in triggers() + loc()
    assert triggers().count("has_technology_researched") == TOP - 1 == len(TECH) and loc().count("spec_hall_tech_") == TOP - 1
    assert values().count("multiply = ") == TOP + 1 and month("").count("value = spec_hall_lv add = 1") == 1
    assert loc().count("SPEC_HALL_N_") >= TOP and "[[" not in loc()
    assert "spec_sgui_hall_raise" not in track(70, 332, False) and "tooltip" not in track(70, 332, False)
    assert track(70, 332).count("hallicon_") == 5 * TOP and track(70, 332).count("button_icon_plus_action") == TOP
    assert track(70, 332, False).count("lock.dds") == TOP and "round_progress_default" in track(70, 332, False)
    assert "SPEC_HALL_MONTHS" in loc()
    assert month("").count("max = ") == TOP - 2 and f"{TECH[1]} }} }} max = 2" in month("")  # a first Hall stops at the techs
    assert "SPEC_HALL_A_2: \"An Exchange Hall\"" in loc() and "'SPEC_HALL_A_5'" in seat_name("GetPlayer.MakeScope")
    print("hall ok")
