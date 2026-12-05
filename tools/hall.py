"""The Hall (EXCHANGE_REPLAN 2.5): the Exchange's building, five levels. Each level above the first is a place on the
Board (a quoted good) and raises where Trust rests. Raising it costs weeks of income, takes MONTHS, and needs Financial
District levels in the seat and a Standing. Moving the seat drops it a level. Country variables: spec_hall (1 to 5),
spec_hall_build (months left), spec_board_slots (the Board's places, read by exchanges.py).
Owner 2026-12-05: "Yes" to building the Hall next; the numbers are the replan's draft (5.1).
An Exchange first seen without a Hall gets 1 + its Standing, so a save keeps its Board slots.
ponytail: the AI pays nothing: its Hall follows its Standing. No toast when a Hall is finished. No paintings yet."""
import tuning

ON = tuning.get("EXCHANGE_ON", 1) and tuning.get("EXCH_HALL_ON", 1)
NAMES = ["Coffee House", "Exchange Hall", "Bourse", "Grand Bourse", "Palace of Commerce"]
TOP = len(NAMES)
NEED_FD = tuning.get("HALL_NEED_FD", (2, 5, 10, 20))        # Financial District levels in the seat, to raise from level 1, 2, 3, 4
NEED_STAND = tuning.get("HALL_NEED_STAND", (0, 1, 2, 3))    # the Standing each needs
WEEKS = tuning.get("HALL_WEEKS", (8, 12, 16, 20))           # weeks of income each costs
MONTHS = tuning.get("HALL_MONTHS", 12)
REST = tuning.get("HALL_REST", 4)                           # Trust's resting point, for each level above the first
MERCHANT = tuning.get("HALL_MERCHANT_SLOT", 1)              # a Merchants' Bourse's extra place (charter 1)
STAND_WORDS = ["Provincial", "National", "International", "World Centre"]
P = "Country.MakeScope"
SLOTS = "spec_board_slots" if ON else "spec_exch_stand"     # the country variable the Board's places are read from


def values():
    if not ON:
        return ""
    cost = "".join(f"\t{'if' if i == 0 else 'else_if'} = {{\n\t\tlimit = {{ spec_hall_lv = {i + 1} }}\n\t\tmultiply = {w:g}\n\t}}\n"
                   for i, w in enumerate(WEEKS)) + "\telse = {\n\t\tmultiply = 0\n\t}\n"
    return (f"""# the Hall (hall.py)
spec_hall_lv = {{
	value = 1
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
			text = spec_hall_fd_{NEED_FD[i]}_tt
			exists = var:spec_exch_seat
			var:spec_exch_seat = {{ spec_seat_fd >= {NEED_FD[i]} }}
		}}
""" + (f"""		custom_tooltip = {{
			text = spec_hall_stand_{NEED_STAND[i]}_tt
			has_variable = spec_exch_stand
			var:spec_exch_stand >= {NEED_STAND[i]}
		}}
""" if NEED_STAND[i] else "") + "\t}\n" for i in range(TOP - 1))
    return f"""
spec_can_hall_raise = {{
	has_variable = spec_centre_trust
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
		limit = {{ has_variable = spec_hall var:spec_hall > 1 }}
		change_variable = {{ name = spec_hall add = -1 }}
	}}
	set_variable = {{ name = spec_board_slots value = spec_board_slots_v }}
}}

"""


def month(t):
    """In the ranking pass, for each founded Exchange."""
    if not ON:
        return ""
    u, w = t + "\t", t + "\t\t"
    first = "value = 1 if = { limit = { has_variable = spec_exch_stand } add = var:spec_exch_stand }"
    # on its second pass: a new game's first pass runs before the Standings are given (France a World Centre in a Coffee House)
    return (f"{t}if = {{\n{u}limit = {{ NOT = {{ has_variable = spec_hall }} has_variable = spec_hall_seen }}\n{u}set_variable = {{ name = spec_hall value = {{ {first} }} }}\n{t}}}\n"
            f"{t}set_variable = spec_hall_seen\n"
            # ponytail: the AI's Hall follows its Standing, free; make it pay when its treasury is worth modelling
            f"{t}if = {{\n{u}limit = {{ is_player = no has_variable = spec_hall has_variable = spec_exch_stand var:spec_hall <= var:spec_exch_stand }}\n"
            f"{u}set_variable = {{ name = spec_hall value = {{ value = var:spec_exch_stand add = 1 }} }}\n{t}}}\n"
            f"{t}if = {{\n{u}limit = {{ has_variable = spec_hall_build }}\n{u}change_variable = {{ name = spec_hall_build add = -1 }}\n"
            f"{u}if = {{\n{w}limit = {{ var:spec_hall_build <= 0 }}\n{w}remove_variable = spec_hall_build\n"
            f"{w}if = {{\n{w}\tlimit = {{ spec_hall_lv < {TOP} }}\n{w}\tset_variable = {{ name = spec_hall value = {{ value = spec_hall_lv add = 1 }} }}\n{w}}}\n{u}}}\n{t}}}\n"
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


def _name(lv_expr):
    """Localization picks for a level 1..TOP held in lv_expr."""
    picks = "".join(f"SelectLocalization(LessThan_CFixedPoint({lv_expr}, '(CFixedPoint){i + 0.5:g}'), 'SPEC_HALL_N_{i}', " for i in range(1, TOP))
    return f"[{picks}'SPEC_HALL_N_{TOP}'{')' * (TOP - 1)}]"


def strip():
    """exchanges.stat_strip's arguments: a place on the bar for each level above the first, the one being built filling;
    under it the button that raises the Hall."""
    bar = f"{P}.ScriptValue('spec_hall_bar')"
    segs = [(f"Subtract_CFixedPoint({bar}, '(CFixedPoint){i:g}')",
             f"And(GreaterThanOrEqualTo_CFixedPoint({bar}, '(CFixedPoint){i:g}'), LessThan_CFixedPoint({bar}, '(CFixedPoint){i + 1:g}'))",
             f"SPEC_HALL_SEG_TT_{i + 1}") for i in range(TOP)]  # all five, so 4 lit reads as the 4/5 beside it
    sg = lambda f: f"[GetScriptedGui('spec_sgui_hall_raise').{f}(GuiScope.SetRoot({P}).End)]"
    below = f"""button = {{
	visible = "[LessThan_CFixedPoint({P}.ScriptValue('spec_hall_lv'), '(CFixedPoint){TOP - 0.5:g}')]"
	parentanchor = hcenter
	size = {{ 240 34 }}
	using = default_button
	align = center|nobaseline
	text = "SPEC_HALL_RAISE"
	enabled = "{sg('IsValid')}"
	onclick = "{sg('Execute')}"
	tooltip = "SPEC_HALL_RAISE_TT"
}}
widget = {{
	size = {{ 10 6 }}
}}
"""
    import icons
    lv = f"{P}.ScriptValue('spec_hall_lv')"
    pics = [(f"And(GreaterThan_CFixedPoint({lv}, '(CFixedPoint){i - 0.5:g}'), LessThan_CFixedPoint({lv}, '(CFixedPoint){i + 0.5:g}'))",
             icons.path(f"hallicon_{i}")) for i in range(1, TOP + 1)]
    return (pics, "SPEC_H_HALL", "SPEC_HALL_NAME", "SPEC_HALL_NUM", segs, "SPEC_H_HALL_TT", below)


def row(w):
    """Overview: the Hall held, the one being built, and the button that raises it."""
    sg = lambda f: f"[GetScriptedGui('spec_sgui_hall_raise').{f}(GuiScope.SetRoot({P}).End)]"
    return f"""flowcontainer = {{
	direction = vertical
	parentanchor = hcenter
	spacing = 6
	textbox = {{
		parentanchor = hcenter
		max_width = {w - 30}
		autoresize = yes
		multiline = yes
		align = center|nobaseline
		text = "SPEC_HALL_LINE"
		tooltip = "SPEC_H_HALL_TT"
	}}
	button = {{
		visible = "[LessThan_CFixedPoint({P}.ScriptValue('spec_hall_lv'), '(CFixedPoint){TOP - 0.5:g}')]"
		parentanchor = hcenter
		size = {{ 240 34 }}
		using = default_button
		align = center|nobaseline
		text = "SPEC_HALL_RAISE"
		enabled = "{sg('IsValid')}"
		onclick = "{sg('Execute')}"
		tooltip = "SPEC_HALL_RAISE_TT"
	}}
}}
"""


def loc():
    if not ON:
        return ""
    lv = f"{P}.ScriptValue('spec_hall_lv')"
    nxt = f"Add_CFixedPoint({lv}, '(CFixedPoint)1')"
    build = f"{P}.Var('spec_hall_build')"
    slots = f"[{P}.ScriptValue('spec_board_slots_v')|0]"
    weeks = "[" + "".join(f"SelectLocalization(LessThan_CFixedPoint({lv}, '(CFixedPoint){i + 1.5:g}'), 'SPEC_HALL_W_{i}', " for i in range(TOP - 2)) \
            + f"'SPEC_HALL_W_{TOP - 2}'" + ")" * (TOP - 2) + "]"
    steps = "".join(f"\\n#v {NAMES[i + 1]}#! needs #v {NEED_FD[i]}#! [GetBuildingType('building_financial_district').GetName] levels in the seat"
                    + (f" and #v {STAND_WORDS[NEED_STAND[i]]}#! Standing" if NEED_STAND[i] else "") + f", and costs #v {WEEKS[i]:g}#! weeks of income"
                    for i in range(TOP - 1))
    return ("".join(f' SPEC_HALL_N_{i}: "{n}"\n' for i, n in enumerate(NAMES, 1))
            + "".join(f' SPEC_HALL_W_{i}: "{w:g}"\n' for i, w in enumerate(WEEKS))
            + " SPEC_H_HALL: \"[Concept('concept_spec_hall','The Hall')]\"\n"
            ' concept_spec_hall: "Hall"\n'
            f' concept_spec_hall_desc: "The building a [concept_country]\'s [concept_spec_exchange] trades in, from a #v {NAMES[0]}#! to a '
            f'#v {NAMES[-1]}#!. Each level lets its Board quote one more good, and its [concept_spec_trust] rests higher."\n'
            f' SPEC_HALL_NAME: "{_name(lv)}[AddLocalizationIf({build}.IsSet, \'SPEC_HALL_BUILDING\')]"\n'
            f' SPEC_HALL_NUM: "#v [{lv}|0]#!/{TOP}"\n'
            + f' SPEC_HALL_SEG_TT_1: "#header {NAMES[0]}#!\\n$TOOLTIP_DELIMITER$\\nWhere an [concept_spec_exchange] begins. Its Board can quote no goods."\n'
            + "".join(f' SPEC_HALL_SEG_TT_{i + 1}: "#header {NAMES[i]}#!\\n$TOOLTIP_DELIMITER$\\nOur Board can quote #v {i}#! goods, and [concept_spec_trust] rests #P {REST * i:g}#! higher.'
                      f'\\nIt needs #v {NEED_FD[i - 1]}#! [GetBuildingType(\'building_financial_district\').GetName] levels in the seat'
                      + (f" and #v {STAND_WORDS[NEED_STAND[i - 1]]}#! Standing" if NEED_STAND[i - 1] else "") + f', and costs #v {WEEKS[i - 1]:g}#! weeks of income."\n'
                      for i in range(1, TOP)) +
            ' SPEC_H_HALL_TT: "#header The Hall#!\\n$TOOLTIP_DELIMITER$\\nThe building our [concept_spec_exchange] trades in. Each level above a '
            f'#v {NAMES[0]}#! lets our Board quote one more good, and [concept_spec_trust] rests #P {REST:g}#! higher. '
            f'A new Hall takes #v {MONTHS}#! months to build. Moving the seat leaves the building behind, and the Hall drops a level.'
            f'#indent_newline:3 {steps}#!"\n'
            f' SPEC_HALL_LINE: "Our Exchange trades in a #v {_name(lv)}#!, and can quote #v {slots}#! goods.'
            f"[AddLocalizationIf({build}.IsSet, 'SPEC_HALL_BUILDING')]\"\n"
            f' SPEC_HALL_BUILDING: " #grey ({_name(nxt)} in [{build}.GetValue|0] months)#!"\n'
            ' SPEC_HALL_RAISE: "Raise the Hall"\n'
            f' SPEC_HALL_RAISE_TT: "#header Raise the Hall#!\\nA #v {_name(nxt)}#! opens after #v {MONTHS}#! months. Our Board can then quote one more good, '
            f'and [concept_spec_trust] rests #P {REST:g}#! higher. It costs #v {weeks}#! weeks of income, '
            f"#v @money![{P}.ScriptValue('spec_hall_cost')|D]#!.\\n$TOOLTIP_DELIMITER$\\n"
            f"[GetScriptedGui('spec_sgui_hall_raise').BuildTooltip(GuiScope.SetRoot({P}).End)]\"\n"
            ' spec_hall_idle_tt: "No Hall is being built"\n'
            f' spec_hall_top_tt: "It is not yet a #v {NAMES[-1]}#!"\n'
            + "".join(f' spec_hall_fd_{n}_tt: "The seat has at least #v {n}#! [GetBuildingType(\'building_financial_district\').GetName] levels"\n' for n in sorted(set(NEED_FD)))
            + "".join(f' spec_hall_stand_{s}_tt: "Our [concept_spec_exchange] is of #v {STAND_WORDS[s]}#! Standing or better"\n' for s in sorted(set(NEED_STAND)) if s))


if __name__ == "__main__":
    for s in (values(), triggers(), effects(), month("\t"), sgui(), row(540), strip()[-1]):
        assert s.count("{") == s.count("}"), s
    assert triggers().count("trigger_else_if") == TOP - 2 and "spec_hall_stand_0_tt" not in triggers() + loc()
    assert values().count("multiply = ") == TOP + 1 and month("").count("value = spec_hall_lv add = 1") == 1
    assert loc().count("SPEC_HALL_N_") >= TOP and "[[" not in loc()
    print("hall ok")
