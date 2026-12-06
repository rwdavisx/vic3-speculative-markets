"""Founding an Exchange (D-012). An Exchange exists only once founded: fourteen stand at the 1836 start, others are
founded from the Overview tab (Banking, a law that lets private markets trade, and a Financial District in our capital
or in our market's capital if we own it) and cost bureaucracy by Standing while they last, as a power bloc costs its
leader influence. Closing ends the upkeep and resets the Exchange; founding again waits CLOSED_YEARS. Saves from
before this keep every Exchange they had (migrate)."""
import tuning

ON = tuning.get("EXCHANGE_ON", 1) and tuning.get("EXCH_FOUND_ON", 1)
# owner 2026-12-05: "map beurocracy cost to the hall level.. not provincial -> world centre", then "it should scale like
# an institution.. whatever that cost is.. shoudl be relatively equal weight". Was 50 / 150 / 300 / 500 by Standing
# (Provincial..World Centre). Now each Hall above the Coffee House costs what an institution level costs, which vanilla
# scales by the incorporated population (Dev Diary 8; the engine keeps its formula, forum figures ~140 a level for a
# great power). ponytail: UPKEEP_PER per 100,000 incorporated people a level is a stand-in, to set against one
# institution level read in game
UPKEEP_PER = tuning.get("EXCH_UPKEEP_PER_100K", 0.5)
UPKEEP = [tuning.get(f"EXCH_UPKEEP_{i}", b) for i, b in enumerate((50, 150, 300, 500))]  # the old modifiers', kept so saves load
CLOSED_YEARS = tuning.get("EXCH_CLOSED_YEARS", 5)
AI_CHANCE = tuning.get("EXCH_AI_FOUND_CHANCE", 25)  # % a year an eligible AI country founds one
# the Exchanges trading in 1836, by country (one each): London, Paris, Amsterdam, Brussels, New York, Berlin,
# Frankfurt, Hamburg, Vienna, St Petersburg, Madrid, Lisbon, Copenhagen, Osaka's Dojima
HISTORIC = ["GBR", "FRA", "NET", "BEL", "USA", "PRU", "FRM", "HAM", "AUS", "RUS", "SPA", "POR", "DEN", "JAP"]
FOUNDED = "Country.MakeScope.Var('spec_exch_on').IsSet"  # the GUI's test, in a Country context
CLOSING = "spec_exch_closing"  # GetVariableSystem: the popup's Close button asks to confirm
UPKEEP_MOD = "spec_exch_upkeep"  # +1 bureaucracy cost, added monthly with the multiplier spec_exch_upkeep_v
MODS = [UPKEEP_MOD] + [f"spec_exch_upkeep_{i}" for i in range(4)]  # the old by-Standing ones only come off
# owner 2026-12-03: "make the player pay more beurocracy for each specialty they take.. each one costing a bit more":
# the 1st..4th speciality held (centres.NAMES, in order) add these; new, no old values
SPEC_COST = [tuning.get(f"EXCH_SPEC_UPKEEP_{i}", b) for i, b in enumerate((25, 50, 75, 100), 1)]
SPEC_MODS = [f"spec_exch_spec_upkeep_{n}" for n in range(1, 5)]  # n held: the first n costs together
FD = ("OR = {\n\t\t\tcapital = { has_building = building_financial_district }\n"
      "\t\t\tmarket_capital ?= {\n\t\t\t\towner = root\n\t\t\t\thas_building = building_financial_district\n\t\t\t}\n\t\t}")


def gate():
    """The monthly ranking pass's limit: only a founded Exchange is an Exchange."""
    return " has_variable = spec_exch_on" if ON else ""


def migrate():
    """Once, in the ranking pass: a save from before founding keeps the Exchanges it has. A new game sets the flag at
    its start, so this never runs there."""
    return ("""	if = {
		limit = { NOT = { has_global_variable = spec_exch_found_v1 } }
		set_global_variable = spec_exch_found_v1
		every_country = {
			limit = { has_variable = spec_centre_trust }
			set_variable = spec_exch_on
		}
	}
""") if ON else ""


def values():
    """One Hall level's upkeep (an institution level's: the incorporated population), and the Exchange's in all."""
    if not ON:
        return ""
    import hall
    levels = "value = spec_hall_lv subtract = 1" if hall.ON else "value = 1 if = { limit = { has_variable = spec_exch_stand } add = var:spec_exch_stand }"
    return f"""# the Exchange's upkeep (founding.py)
spec_exch_upkeep_one = {{
	value = 0
	every_scope_state = {{
		limit = {{ is_incorporated = yes }}
		add = state_population
	}}
	divide = 100000
	multiply = {UPKEEP_PER:g}
	# to the nearest ten (owner 2026-12-06 "Round to tens": the odd figures read as random)
	divide = 10
	round = yes
	multiply = 10
	min = 10
}}

spec_exch_upkeep_v = {{
	value = spec_exch_upkeep_one
	multiply = {{ {levels} }}
}}

"""


def month(t):
    """In the ranking pass, for each founded Exchange: the upkeep of its Hall, as a modifier with this month's
    multiplier (the population moves); the old by-Standing modifiers come off older saves."""
    if not ON:
        return ""
    u = t + "\t"
    out = (f"{t}if = {{\n{u}limit = {{ has_modifier = {UPKEEP_MOD} }}\n{u}remove_modifier = {UPKEEP_MOD}\n{t}}}\n"
           f"{t}add_modifier = {{\n{u}name = {UPKEEP_MOD}\n{u}multiplier = spec_exch_upkeep_v\n{t}}}\n")
    out += "".join(f"{t}if = {{\n{u}limit = {{ has_modifier = {m} }}\n{u}remove_modifier = {m}\n{t}}}\n" for m in MODS[1:])
    for n, m in enumerate(SPEC_MODS, 1):  # the specialities held
        out += (f"{t}if = {{\n{u}limit = {{ has_variable = spec_pursue_n var:spec_pursue_n = {n} }}\n"
                f"{u}if = {{\n{u}\tlimit = {{ NOT = {{ has_modifier = {m} }} }}\n{u}\tadd_modifier = {{ name = {m} }}\n{u}}}\n{t}}}\n"
                f"{t}else_if = {{\n{u}limit = {{ has_modifier = {m} }}\n{u}remove_modifier = {m}\n{t}}}\n")
    return out


def modifiers():
    return "".join(f"""
{m} = {{
	icon = gfx/interface/icons/timed_modifier_icons/modifier_documents_negative.dds
	country_bureaucracy_cost_add = {n:g}  # usage, not generation (owner 2026-12-02)
}}
""" for m, n in zip(MODS + SPEC_MODS, [1] + UPKEEP + [sum(SPEC_COST[:n]) for n in range(1, 5)])) if ON else ""


def triggers():
    return f"""
spec_can_exch_found = {{
	custom_tooltip = {{
		text = spec_found_have_tt
		NOT = {{ has_variable = spec_exch_on }}
		NOT = {{ has_variable = spec_centre_trust }}  # an older save's Exchange in the month before migrate
	}}
	custom_tooltip = {{
		text = spec_found_market_tt
		spec_law_mult > 0
	}}
	has_technology_researched = banking
	custom_tooltip = {{
		text = spec_found_fd_tt
		{FD}
	}}
	custom_tooltip = {{
		text = spec_found_wait_tt
		NOT = {{ has_variable = spec_exch_closed }}
	}}
}}

spec_can_exch_close = {{
	has_variable = spec_exch_on
}}
""" if ON else ""


def effects():
    """spec_exch_found opens it at once: Respected Trust (more after long calm, as the ranking pass would give it),
    Provincial; the month's ranking fills in the rest. spec_exch_close takes everything (centres' spec_exch_clear)."""
    if not ON:
        return ""
    import centres
    calm = centres.CALM
    return f"""spec_exch_found = {{
	set_variable = spec_exch_on
	set_variable = {{ name = spec_centre_trust value = {calm / 2:g} }}
	if = {{
		limit = {{ has_variable = spec_calm }}
		set_variable = {{ name = spec_centre_trust value = {{ value = var:spec_calm min = {calm / 2:g} max = {calm:g} }} }}
	}}
	set_variable = {{ name = spec_exch_stand value = 0 }}
	# the ranking pass keeps an Exchange only with spec_conf, which the country's own monthly pulse sets: a starter
	# founded at the game's start would be cleared if the global pulse came first
	if = {{
		limit = {{ NOT = {{ has_variable = spec_conf }} }}
		set_variable = {{ name = spec_conf value = {tuning.get("CONF_START", 55):g} }}
		set_variable = {{ name = spec_stance value = 0 }}
	}}
}}

spec_exch_close = {{
	remove_variable = spec_exch_on
	set_variable = {{ name = spec_exch_closed years = {CLOSED_YEARS} }}
	spec_exch_clear = yes
}}

"""


def sguis():
    return "".join(f"""
spec_sgui_exch_{k} = {{
	scope = country
	is_valid = {{ spec_can_exch_{k} = yes }}
	effect = {{
		spec_exch_{k} = yes
		post_notification = spec_exch_{"founded" if k == "found" else "closed"}
	}}
}}
""" for k in ("found", "close")) if ON else ""


def on_actions():
    """The 1836 Exchanges at the start, the flag that tells migrate a game began with founding; the AI founds once a
    year at AI_CHANCE when it can and has the Provincial upkeep to spare."""
    if not ON:
        return ""
    start = "".join(f"\t\tc:{tag} ?= {{ spec_exch_found = yes }}\n" for tag in HISTORIC)
    return f"""on_game_started = {{
	on_actions = {{ spec_exch_start }}
}}

spec_exch_start = {{
	effect = {{
		set_global_variable = spec_exch_found_v1
{start}	}}
}}

on_yearly_pulse_country = {{
	on_actions = {{ spec_exch_ai_found }}
}}

spec_exch_ai_found = {{
	effect = {{
		if = {{
			limit = {{
				is_player = no
				spec_can_exch_found = yes
				bureaucracy >= spec_exch_upkeep_one
			}}
			random = {{
				chance = {AI_CHANCE:g}
				spec_exch_found = yes
				if = {{
					limit = {{ country_rank >= rank_value:major_power }}
					save_scope_as = spec_note_src
					every_country = {{
						limit = {{ is_player = yes }}
						post_notification = spec_exch_founded_abroad
					}}
				}}
			}}
		}}
	}}
}}
"""


def alert():
    """An alert while we could found an Exchange and have the Provincial upkeep to spare; its row opens the Overview
    (journal.ALERT_TABS)."""
    return f"""
spec_found_alert = {{
	script_context = player_country
	texture = "gfx/interface/icons/alert_icons/can_establish_company.dds"

	valid = {{
		spec_can_exch_found = yes
		bureaucracy >= spec_exch_upkeep_one
	}}

	open_panel = journal
	type = alert
	color = yellow
}}
""" if ON else ""


def card(w):
    """The Overview without an Exchange, as vanilla's Form Power Bloc: a painting, what an Exchange is, its upkeep, and
    the button (its tooltip lists what is missing)."""
    import icons
    from market_tab import sg
    pic = "picture_charter_1" if icons.has("picture_charter_1") else "picture_rival"
    return f"""flowcontainer = {{
	visible = "[Not({FOUNDED})]"
	direction = vertical
	parentanchor = hcenter
	spacing = 12
	widget = {{
		size = {{ {w} 230 }}
		parentanchor = hcenter
		background = {{
			texture = "{icons.DIR}/{pic}_banner.dds"
			using = fade_top_illus
		}}
		widget = {{
			size = {{ 100% 70 }}
			parentanchor = bottom
			background = {{
				using = dark_area
			}}
			textbox = {{
				size = {{ 100% 100% }}
				align = center|nobaseline
				using = fontsize_xxl
				default_format = "#header"
				text = "SPEC_FOUND_H"
			}}
		}}
	}}
	textbox = {{
		parentanchor = hcenter
		max_width = {w - 30}
		autoresize = yes
		multiline = yes
		align = center|nobaseline
		text = "SPEC_FOUND_D"
	}}
	textbox = {{
		parentanchor = hcenter
		max_width = {w - 30}
		autoresize = yes
		multiline = yes
		align = center|nobaseline
		text = "SPEC_FOUND_UPKEEP"
	}}
	button = {{
		parentanchor = hcenter
		size = {{ {w - 60} 50 }}
		using = default_button_action
		enabled = "{sg('exch_found', 'IsValid')}"
		onclick = "{sg('exch_found', 'Execute')}"
		tooltip = "SPEC_FOUND_BTN_TT"
		text = "SPEC_FOUND_BTN"
	}}
{_ind(_previews(w), 1)}}}
"""


COL = 96  # a preview column: a Hall's or a charter's picture and name


def _col(tt, pic, name, sub="", dim=False, lock=False, size=56):
    """One preview column: a picture on vanilla's round disc (the Hall track's look, hall.track), its name, a line."""
    grey = "\t\talpha = 0.4\n\t\tcolor = { 0.35 0.35 0.35 1 }\n" if dim else ""
    padlock = """	icon = {
		size = { 22 22 }
		parentanchor = center
		texture = "gfx/interface/buttons/button_icons/lock.dds"
	}
""" if lock else ""
    line = f"""textbox = {{
	parentanchor = hcenter
	max_width = {COL}
	autoresize = yes
	multiline = yes
	align = center|nobaseline
	using = fontsize_small
	text = "{sub}"
}}
""" if sub else ""
    return f"""flowcontainer = {{
	direction = vertical
	minimumsize = {{ {COL} 0 }}
	spacing = 2
	tooltip = "{tt}"
	widget = {{
		size = {{ {size} {size} }}
		parentanchor = hcenter
		icon = {{
			size = {{ 100% 100% }}
			texture = "gfx/interface/backgrounds/round_button_bg.dds"
		}}
		icon = {{
			size = {{ 100% 100% }}
			using = {"circle_bg_simple_dark" if dim else "circle_bg_simple"}
		}}
		icon = {{
			size = {{ {size - 4} {size - 4} }}
			parentanchor = center
			texture = "{pic}"
{grey}		}}
{padlock}	}}
	textbox = {{
		parentanchor = hcenter
		max_width = {COL}
		autoresize = yes
		multiline = yes
		align = center|nobaseline
		using = fontsize_small
		default_format = "{'#grey' if dim else '#header'}"
		text = "{name}"
	}}
{_ind(line, 1)}}}
"""


def _previews(w):
    """Below the button, what an Exchange would bring (owner 2026-12-05: "that tiering of halls should be visible on the
    found an exchange section.. and speculation should be visible there too the same way", then "Both" of a locked
    specialities preview and the market's speculation): the Halls from our Coffee House up, founding's Exchange Hall
    next and the rest locked; the charters and the paths, locked; the speculation in our market, which runs without one."""
    import hall, icons, centres
    from market_tab import block, vhead, tier_scale, SCALE_H
    row = lambda cols, gap=8: f"flowcontainer = {{\n\tparentanchor = hcenter\n\tspacing = {gap}\n{_ind(cols, 1)}}}\n"
    out = ""
    if hall.ON:
        halls = "".join(_col(f"SPEC_HALL_SEG_TT_{i}", icons.path(f"hallicon_{i}"), f"SPEC_HALL_N_{i}",
                             {1: "SPEC_FOUND_HALL_NOW", 2: "SPEC_FOUND_HALL_NEXT"}.get(i, ""), dim=i > 2, lock=i > 2)
                        for i in range(1, hall.TOP + 1))
        out += block(vhead("SPEC_FOUND_H_HALLS"), row(halls, 6))
    if centres.NAMES_ON:
        charters = "".join(_col(f"SPEC_FOUND_CHARTER_TT_{n}", f"gfx/interface/icons/{tex}.dds", f"SPEC_FOUND_CHARTER_{n}", dim=True, size=48)
                           for n, tex in centres.CARDS)
        paths = "".join(f"""icon = {{
	size = {{ 36 36 }}
	alpha = 0.6
	texture = "{centres.ICON(k)}"
	tooltip = "SPEC_FOUND_PATH_TT_{k}"
}}
""" for k, *_ in centres.NAMES)
        intro = f"""textbox = {{
	parentanchor = hcenter
	max_width = {w - 30}
	autoresize = yes
	multiline = yes
	align = center|nobaseline
	text = "SPEC_FOUND_SPECS_D"
}}
"""
        out += block(vhead("SPEC_FOUND_H_SPECS"), intro + row(charters, 6) + row(paths, 8), gap=10)
    out += block(vhead("SPEC_FOUND_H_SPECU"), f"""widget = {{
	parentanchor = hcenter
	size = {{ {w - 40} {SCALE_H} }}
{_ind(tier_scale(w - 40), 1)}}}
""")
    return out


def _ind(text, n):
    from market_tab import ind
    return ind(text, n)


def footer(vis):
    """The Finance window's foot on the Overview, as the power bloc panel's Leave button (power_bloc_panel.gui:472, its
    "fixed_bottom"): Close the Exchange, which opens close_popup_type to confirm (owner 2026-12-05 "click it and the
    little notification window pops up in the middle getting player confirmation")."""
    if not ON:
        return ""
    # vanilla's own structure and sizes (power_bloc_panel.gui:249): an unsized divider stretched the window (owner
    # 2026-12-05 "its way too wide now and not vanilla size")
    return f"""flowcontainer = {{
	visible = "[And({FOUNDED}, {vis})]"
	direction = vertical
	spacing = 5
	divider_clean = {{
		size = {{ 554 4 }}  # vanilla's @panel_width_plus_14 (block_windows.gui), per file
	}}
	background = {{
		using = dark_area
	}}
	widget = {{
		size = {{ 5 5 }}
	}}
	button = {{
		using = default_button_action
		parentanchor = hcenter
		size = {{ 520 50 }}
		using = fontsize_large
		text = "SPEC_CLOSE_BTN"
		tooltip = "SPEC_CLOSE_BTN_TT"
		onclick = "[GetVariableSystem.Set('{CLOSING}', '1')]"
	}}
	widget = {{
		size = {{ 5 5 }}
	}}
}}
"""


def close_popup_type():
    """The confirmation in the middle of the screen, as vanilla's confirmation window (popups.gui:156): what closing
    costs, Keep It and Close It. A popup of our own: PopupManager.AskConfirmation takes vanilla commands only."""
    if not ON:
        return ""
    from market_tab import sg
    return f"""type spec_close_popup = default_popup {{
	datacontext = "[GetPlayer]"
	blockoverride "window_header_name" {{
		text = "SPEC_CLOSE_BTN"
	}}
	blockoverride "header_close_button_visibility" {{
		visible = yes
	}}
	blockoverride "header_close_button" {{
		visible = yes
		onclick = "[GetVariableSystem.Clear('{CLOSING}')]"
	}}
	blockoverride "content" {{
		flowcontainer = {{
			direction = vertical
			resizeparent = yes
			margin_top = 80
			margin_bottom = 40
			margin_left = 60
			margin_right = 60
			spacing = 24
			textbox = {{
				parentanchor = hcenter
				minimumsize = {{ 400 -1 }}
				maximumsize = {{ 400 -1 }}
				autoresize = yes
				multiline = yes
				align = center|nobaseline
				text = "SPEC_CLOSE_POP_D"
			}}
			flowcontainer = {{
				parentanchor = hcenter
				spacing = 10
				button = {{
					using = default_button
					size = {{ 180 42 }}
					text = "SPEC_CLOSE_NO"
					tooltip = "SPEC_CLOSE_NO_TT"
					onclick = "[GetVariableSystem.Clear('{CLOSING}')]"
				}}
				button = {{
					using = default_button_action
					using = confirm_button_sound
					size = {{ 180 42 }}
					text = "SPEC_CLOSE_YES"
					enabled = "{sg('exch_close', 'IsValid')}"
					onclick = "{sg('exch_close', 'Execute')}"
					onclick = "[GetVariableSystem.Clear('{CLOSING}')]"
					onclick = "[GetVariableSystem.Clear('spec_exch_design')]"
				}}
			}}
		}}
	}}
}}
""" if ON else ""


def _preview_loc(E):
    """The Found an Exchange card's previews (_previews): the Halls, the charters and paths, the speculation."""
    import centres
    T = centres.TITLE
    CHARTERS = "[Concept('concept_spec_charter','$concept_spec_charters|q$')]" if centres.NAMES_ON else "charters"
    SPECIALITIES = "[Concept('concept_spec_speciality','$concept_spec_specialities|q$')]" if centres.NAMES_ON else "specialities"
    out = (' SPEC_FOUND_H_HALLS: "Halls"\n'
           f' SPEC_FOUND_H_HALLS_TT: "#header Halls#!\\nEvery country\'s merchants meet in a Coffee House. Founding an {E} '
           f'raises ours to an Exchange Hall, and each grander [concept_spec_hall] is raised from there."\n'
           ' SPEC_FOUND_HALL_NOW: "Ours now"\n SPEC_FOUND_HALL_NEXT: "With founding"\n'
           ' SPEC_FOUND_H_SPECS: "Specialities"\n'
           f' SPEC_FOUND_H_SPECS_TT: "#header Specialities#!\\nAn {E} is granted one of five {CHARTERS}. Each favours two '
           f'{SPECIALITIES} and bars a third, and every speciality is a path to {"[concept_spec_renown]" if __import__("renown").ON else "Renown"}."\n'
           f' SPEC_FOUND_SPECS_D: "None of this is open to us until we found an {E}."\n'
           ' SPEC_FOUND_H_SPECU: "Speculation"\n'
           f' SPEC_FOUND_H_SPECU_TT: "#header Speculation#!\\nConfidence in our market rises and falls with or without an {E}."\n')
    if centres.NAMES_ON:
        out += "".join(f' SPEC_FOUND_CHARTER_{n}: "{name}"\n SPEC_FOUND_CHARTER_TT_{n}: "#header {name}#!\\n#lore {centres.CHARTER_LORE[n]}#!'
                       f'\\n$TOOLTIP_DELIMITER$\\nIt favours #v {T[a]}#! and #v {T[b]}#!, and bars #v {T[bar]}#!."\n'
                       for n, (name, (a, b), bar) in centres.CHARTERS.items())
        out += "".join(f' SPEC_FOUND_PATH_TT_{k}: "#header {title}#!\\n#lore {centres.FLAVOR[k]}#!"\n' for k, title, _ in centres.NAMES)
    return out


def loc():
    if not ON:
        return ""
    E = "[concept_spec_exchange]"
    return (f' SPEC_FOUND_H: "No Exchange"\n'
            f' SPEC_FOUND_D: "Our merchants still settle their bills in coffee houses and counting rooms. A chartered {E} '
            f'would give them a floor, a list of {__import__("exchanges").QGS} and a name the world can trust."\n'
            f' SPEC_FOUND_UPKEEP: "An {E} costs [concept_bureaucracy] as an [concept_institution] does, more in a more populous country. '
            f"Each [concept_spec_hall] grander than a Coffee House costs us #N -[Country.MakeScope.ScriptValue('spec_exch_upkeep_one')|0]#!.\"\n"
            f' SPEC_FOUND_BTN: "Found an Exchange"\n'
            f' SPEC_FOUND_BTN_TT: "#header Found an Exchange#!\\n$SPEC_FOUND_UPKEEP$'
            f'\\n\\n[GetScriptedGui(\'spec_sgui_exch_found\').BuildTooltip(GuiScope.SetRoot(Country.MakeScope).End)]"\n'
            f' spec_found_have_tt: "We have no {E} yet"\n'
            f' spec_found_market_tt: "Our economy lets private markets trade"\n'
            f' spec_found_fd_tt: "A $building_financial_district$ in our capital, or in our market\'s capital if it is ours"\n'
            f' spec_found_wait_tt: "We did not close an {E} in the last #v {CLOSED_YEARS}#! years"\n'
            f' alert_spec_found_alert_name: "Can Found an Exchange"\n spec_found_alert_setting_name: "Can Found an Exchange"\n'
            f' alert_spec_found_alert_desc: "We have researched $banking$, built a $building_financial_district$ and have the spare [concept_bureaucracy] to found an {E}."\n'
            f' alert_spec_found_alert_hint: "Use #v Found an Exchange#! on the #bold Overview#! tab of the #bold $SPEC_FINANCE$#! window. '
            f'It costs [concept_bureaucracy] as an [concept_institution] does."\n'
            f' alert_spec_found_alert_action: "$SPEC_FINANCE$"\n'
            f' SPEC_CLOSE_BTN: "Close the Exchange"\n'
            f' SPEC_CLOSE_BTN_TT: "#header Close the Exchange#!\\n$SPEC_CLOSE_POP_D$"\n'
            f' SPEC_CLOSE_POP_D: "The bell rings for the last time and the brokers go back to their coffee houses. '
            f'Its upkeep ends, and its [concept_spec_trust], charter, specialities and {__import__("exchanges").QGS} are lost with it. We could not found another for #v {CLOSED_YEARS}#! years."\n'
            f' SPEC_CLOSE_YES: "Close It"\n'
            f' SPEC_CLOSE_NO: "Keep It"\n'
            f' SPEC_CLOSE_NO_TT: "Keep our {E} open"\n'
            + _preview_loc(E)
            + "".join(f' {m}: "Exchange Upkeep"\n {m}_desc: "The commissioners, the register of brokers and the '
                      f'settlement office that keep our {E} in good order."\n' for m in MODS)
            + "".join(f' {m}: "Exchange Specialities"\n {m}_desc: "The clerks, correspondents and agents our {E} keeps '
                      f'for the specialities it holds."\n' for m in SPEC_MODS))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
    assert len(HISTORIC) == 14 and len(set(HISTORIC)) == 14
    assert all(f"c:{t} ?= {{ spec_exch_found = yes }}" in on_actions() for t in HISTORIC)
    # the Hall's upkeep once (with the month's multiplier), the four old ones only taken off, then the specialities' four
    assert month("\t").count("add_modifier") == 5 and "multiplier = spec_exch_upkeep_v" in month("\t")
    assert month("\t").count("remove_modifier = spec_exch_upkeep_") == 4 and "var:spec_pursue_n = 4" in month("\t")
    assert "every_scope_state" in values() and "spec_hall_lv subtract = 1" in values() and "spec_exch_upkeep_one" in alert()
    # +1 to multiply, the four old Standings', then 1..4 specialities summed: 25, 75, 150, 250
    assert [float(x.split("=")[1].split("#")[0]) for x in modifiers().split("\n") if "cost_add" in x] == [1, 50, 150, 300, 500, 25, 75, 150, 250]
    print("founding ok")
