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


def _name(lv_expr, key="SPEC_HALL_N_"):
    """Localization picks for a level 1..TOP held in lv_expr: its name, or with key SPEC_HALL_A_ its name after "A"."""
    picks = "".join(f"SelectLocalization(LessThan_CFixedPoint({lv_expr}, '(CFixedPoint){i + 0.5:g}'), '{key}{i}', " for i in range(1, TOP))
    return f"[{picks}'{key}{TOP}'{')' * (TOP - 1)}]"


def seat_name(scope):
    """The seat line's start (exchanges.hero): "A Grand Bourse" for the Hall of the Exchange in scope."""
    return _name(f"{scope}.ScriptValue('spec_hall_lv')", "SPEC_HALL_A_")


CELL_W, CELL_H = 62, 60  # a Hall's place in the ladder


def ladder(own=True):
    """The foot of the Exchange's plaque, under its name and seat (exchanges.hero; owner 2026-12-05: the Hall
    "integrated into the top panel", and a band of its own "feels a bit disconnected and weird"): the five Halls stand
    on a gold rule, ours the largest, those behind us lit, those ahead greyed. The next carries vanilla's upgrade arrow
    and raises it on a click (own); while the masons work it stands half lit with the months left on a badge.
    own=False: another's Exchange, seen in its popup, without the arrow or the tooltips that speak of us."""
    import icons
    lv = f"{P}.ScriptValue('spec_hall_lv')"
    build = f"{P}.Var('spec_hall_build')"
    cmp = lambda op, x: f"{op}_CFixedPoint({lv}, '(CFixedPoint){x:g}')"
    gui = lambda f: f"GetScriptedGui('spec_sgui_hall_raise').{f}(GuiScope.SetRoot({P}).End)"
    pic = lambda vis, tex, size, extra="": f"""	icon = {{
		visible = "[{vis}]"
		size = {{ {size} {size} }}
		position = {{ 0 -2 }}
		parentanchor = bottom|hcenter
		texture = "{tex}"
{extra}	}}
"""
    badge = lambda vis, tex, tt, text="": f"""	widget = {{
		visible = "[{vis}]"
		size = {{ 24 24 }}
		position = {{ 0 -2 }}
		parentanchor = right|bottom
		tooltip = "{tt}"
		icon = {{
			size = {{ 100% 100% }}
			texture = "{tex}"
		}}
""" + (f"""		textbox = {{
			size = {{ 100% 100% }}
			align = center|nobaseline
			fontsize = 13
			text = "{text}"
		}}
""" if text else "") + "	}\n"
    def cell(i):
        tex = icons.path(f"hallicon_{i}")
        ours = f"And({cmp('GreaterThan', i - 0.5)}, {cmp('LessThan', i + 0.5)})"
        nxt = f"And({cmp('GreaterThan', i - 1.5)}, {cmp('LessThan', i - 0.5)})"
        rising = f"And({nxt}, {build}.IsSet)"
        out = (pic(ours, tex, 58) + pic(cmp("GreaterThan", i + 0.5), tex, 44)
               + pic(f"And({cmp('LessThan', i - 0.5)}, Not({rising}))", tex, 44, '		alpha = 0.6\n		color = { 0.45 0.45 0.45 1 }\n')
               + pic(rising, tex, 44, "		alpha = 0.8\n"))
        if own and i > 1:
            # the next Hall raises it; its tooltip has the cost and what stands in the way
            out += f"""	button = {{
		visible = "[And(Country.IsLocalPlayer, And({nxt}, Not({build}.IsSet)))]"
		size = {{ 100% 100% }}
		enabled = "[{gui('IsValid')}]"
		onclick = "[{gui('Execute')}]"
		tooltip = "SPEC_HALL_RAISE_TT"
	}}
""" + badge(f"And(Country.IsLocalPlayer, And({nxt}, {gui('IsValid')}))", "gfx/interface/icons/generic_icons/upgrade_arrow.dds",
            "SPEC_HALL_RAISE_TT")
        if i > 1:
            out += badge(rising, "gfx/interface/backgrounds/round_button_bg.dds", "SPEC_HALL_RISING_TT" if own else "", "SPEC_HALL_RISING_N")
        tt = f'	tooltip = "SPEC_HALL_SEG_TT_{i}"\n' if own else ""
        return f"widget = {{\n	size = {{ {CELL_W} {CELL_H} }}\n{tt}{out}}}\n"
    rw = TOP * CELL_W + (TOP - 1) * 4
    rule = """	icon = {
		size = { %d 3 }
		position = { 0 -2 }
		parentanchor = bottom|hcenter
		texture = "gfx/interface/backgrounds/divider_gold.dds"
		modify_texture = {
			texture = "gfx/interface/masks/fade_horizontal_center.dds"
			spriteType = Corneredstretched
			spriteborder = { 0 0 }
			blend_mode = alphamultiply
		}
	}
""" % (rw + 60)
    cells = "".join(cell(i) for i in range(1, TOP + 1))
    return f"""widget = {{
	size = {{ {rw + 60} {CELL_H} }}
	parentanchor = hcenter
{rule}	flowcontainer = {{
		parentanchor = hcenter
		spacing = 4
{"".join(chr(9) * 2 + l + chr(10) for l in cells.splitlines())}	}}
}}
"""


def loc():
    if not ON:
        return ""
    lv = f"{P}.ScriptValue('spec_hall_lv')"
    nxt = f"Add_CFixedPoint({lv}, '(CFixedPoint)1')"
    build = f"{P}.Var('spec_hall_build')"
    weeks = "[" + "".join(f"SelectLocalization(LessThan_CFixedPoint({lv}, '(CFixedPoint){i + 1.5:g}'), 'SPEC_HALL_W_{i}', " for i in range(TOP - 2)) \
            + f"'SPEC_HALL_W_{TOP - 2}'" + ")" * (TOP - 2) + "]"
    fd = "[GetBuildingType('building_financial_district').GetName]"
    needs = lambda i: (f"#v {NEED_FD[i]}#! levels of {fd} in our seat"
                       + (f", #v {STAND_WORDS[NEED_STAND[i]]}#! Standing" if NEED_STAND[i] else "") + f" and #v {WEEKS[i]:g}#! weeks of our income")
    steps = "".join(f"\\n#v {NAMES[i + 1]}#! calls for {needs(i)}" for i in range(TOP - 1))
    goods = lambda n: f"#v {n}#! good{'s' * (n != 1)} quoted on our Board"
    return ("".join(f' SPEC_HALL_N_{i}: "{n}"\n' for i, n in enumerate(NAMES, 1))
            + "".join(f' SPEC_HALL_W_{i}: "{w:g}"\n' for i, w in enumerate(WEEKS))
            + " SPEC_H_HALL: \"[Concept('concept_spec_hall','The Hall')]\"\n"
            ' concept_spec_hall: "Hall"\n'
            f' concept_spec_hall_desc: "The roof a [concept_country]\'s [concept_spec_exchange] trades under. Most begin in the back room of a #v {NAMES[0]}#!, '
            f'and the greatest end in a #v {NAMES[-1]}#!. Each grander Hall gives the Board room for one more quoted good and raises the resting point of its [concept_spec_trust]."\n'
            + "".join(f' SPEC_HALL_A_{i}: "{"An" if n[0] in "AEIOU" else "A"} {n}"\n' for i, n in enumerate(NAMES, 1))
            + f' SPEC_HALL_RISING_N: "#v [{build}.GetValue|0]#!"\n'
            f' SPEC_HALL_RISING_TT: "#header {_name(nxt)}#!\\n$TOOLTIP_DELIMITER$\\nThe masons are at work, and its doors open in #v [{build}.GetValue|0]#! months."\n'
            + f' SPEC_HALL_SEG_TT_1: "#header {NAMES[0]}#!\\n$TOOLTIP_DELIMITER$\\n{goods(0)}\\n$TOOLTIP_DELIMITER$\\n#lore {LORE[0]}#!"\n'
            + "".join(f' SPEC_HALL_SEG_TT_{i + 1}: "#header {NAMES[i]}#!\\n$TOOLTIP_DELIMITER$\\n{goods(i)}\\n#P +{REST * i:g}#! to the resting point of our [concept_spec_trust]'
                      f'\\n$TOOLTIP_DELIMITER$\\nIt calls for {needs(i - 1)}.\\n$TOOLTIP_DELIMITER$\\n#lore {LORE[i]}#!"\n'
                      for i in range(1, TOP))
            # each level's needs alone, for the Board's locked places (exchanges.board)
            + "".join(f' SPEC_HALL_CALLS_{i + 1}: "It calls for {needs(i - 1)}."\n' for i in range(1, TOP)) +
            ' SPEC_H_HALL_TT: "#header The Hall#!\\n$TOOLTIP_DELIMITER$\\nThe roof our [concept_spec_exchange] trades under. Each Hall grander than a '
            f'#v {NAMES[0]}#! gives our Board room for one more quoted good and adds #P +{REST:g}#! to the resting point of our [concept_spec_trust].\\n\\n'
            f'A new Hall takes #v {MONTHS}#! months to raise. Should the Exchange move its seat, the old building stays behind and the Hall falls a level.'
            f'#indent_newline:3 {steps}#!"\n'
            f' SPEC_HALL_RAISE_TT: "#header Raise the Hall#!\\nThe masons need #v {MONTHS}#! months to raise a #v {_name(nxt)}#!. When its doors open our Board gains room for one more quoted good, '
            f'and the resting point of our [concept_spec_trust] rises by #P {REST:g}#!. The work costs #v {weeks}#! weeks of our income, '
            f"#v @money![{P}.ScriptValue('spec_hall_cost')|D]#!."
            # what stands in the way, only while something does: the cost is in the sentence, and the engine's own line
            # for it read "loses -3488589.19"
            f"[AddLocalizationIf(Not(GetScriptedGui('spec_sgui_hall_raise').IsValid(GuiScope.SetRoot({P}).End)), 'SPEC_HALL_RAISE_WHY')]\"\n"
            f" SPEC_HALL_RAISE_WHY: \"\\n$TOOLTIP_DELIMITER$\\n[GetScriptedGui('spec_sgui_hall_raise').IsValidTooltip(GuiScope.SetRoot({P}).End)]\"\n"
            ' spec_hall_idle_tt: "We are not already raising a Hall"\n'
            f' spec_hall_top_tt: "Our Hall is not yet a #v {NAMES[-1]}#!"\n'
            + "".join(f' spec_hall_fd_{n}_tt: "Our seat has at least #v {n}#! levels of {fd}"\n' for n in sorted(set(NEED_FD)))
            + "".join(f' spec_hall_stand_{s}_tt: "Our [concept_spec_exchange] holds #v {STAND_WORDS[s]}#! Standing or better"\n' for s in sorted(set(NEED_STAND)) if s))


if __name__ == "__main__":
    for s in (values(), triggers(), effects(), month("\t"), sgui(), ladder(), ladder(False)):
        assert s.count("{") == s.count("}"), s
    assert triggers().count("trigger_else_if") == TOP - 2 and "spec_hall_stand_0_tt" not in triggers() + loc()
    assert values().count("multiply = ") == TOP + 1 and month("").count("value = spec_hall_lv add = 1") == 1
    assert loc().count("SPEC_HALL_N_") >= TOP and "[[" not in loc()
    assert "spec_sgui_hall_raise" not in ladder(False) and "SPEC_HALL_SEG_TT" not in ladder(False)
    assert ladder().count("hallicon_") == 4 * TOP and ladder().count("upgrade_arrow") == TOP - 1
    assert "SPEC_HALL_A_2: \"An Exchange Hall\"" in loc() and "'SPEC_HALL_A_5'" in seat_name("GetPlayer.MakeScope")
    print("hall ok")
