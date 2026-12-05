"""Founding an Exchange (D-012). An Exchange exists only once founded: fourteen stand at the 1836 start, others are
founded from the Overview tab (Banking, a law that lets private markets trade, and a Financial District in our capital
or in our market's capital if we own it) and cost bureaucracy by Standing while they last, as a power bloc costs its
leader influence. Closing ends the upkeep and resets the Exchange; founding again waits CLOSED_YEARS. Saves from
before this keep every Exchange they had (migrate)."""
import tuning

ON = tuning.get("EXCHANGE_ON", 1) and tuning.get("EXCH_FOUND_ON", 1)
UPKEEP = [tuning.get(f"EXCH_UPKEEP_{i}", b) for i, b in enumerate((50, 150, 300, 500))]  # bureaucracy, Provincial..World Centre
# = 1 / 3 / 6 / 10 Government Administration levels on Horizontal Drawer Cabinets (+50 each); every country's base is +100
CLOSED_YEARS = tuning.get("EXCH_CLOSED_YEARS", 5)
AI_CHANCE = tuning.get("EXCH_AI_FOUND_CHANCE", 25)  # % a year an eligible AI country founds one
# the Exchanges trading in 1836, by country (one each): London, Paris, Amsterdam, Brussels, New York, Berlin,
# Frankfurt, Hamburg, Vienna, St Petersburg, Madrid, Lisbon, Copenhagen, Osaka's Dojima
HISTORIC = ["GBR", "FRA", "NET", "BEL", "USA", "PRU", "FRM", "HAM", "AUS", "RUS", "SPA", "POR", "DEN", "JAP"]
FOUNDED = "Country.MakeScope.Var('spec_exch_on').IsSet"  # the GUI's test, in a Country context
CLOSING = "spec_exch_closing"  # GetVariableSystem: the popup's Close button asks to confirm
MODS = [f"spec_exch_upkeep_{i}" for i in range(4)]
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


def month(t):
    """In the ranking pass, for each founded Exchange: the upkeep of its Standing."""
    if not ON:
        return ""
    u = t + "\t"
    out = ""
    for i in range(4):
        at = "NOT = { has_variable = spec_exch_stand }" if i == 0 else ""
        lim = (f"OR = {{ {at} var:spec_exch_stand = 0 }}" if i == 0 else f"var:spec_exch_stand = {i}")
        out += (f"{t}if = {{\n{u}limit = {{ {lim} }}\n"
                f"{u}if = {{\n{u}\tlimit = {{ NOT = {{ has_modifier = {MODS[i]} }} }}\n{u}\tadd_modifier = {{ name = {MODS[i]} }}\n{u}}}\n{t}}}\n"
                f"{t}else_if = {{\n{u}limit = {{ has_modifier = {MODS[i]} }}\n{u}remove_modifier = {MODS[i]}\n{t}}}\n")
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
""" for m, n in zip(MODS + SPEC_MODS, UPKEEP + [sum(SPEC_COST[:n]) for n in range(1, 5)])) if ON else ""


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
				bureaucracy >= {UPKEEP[0]:g}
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
		bureaucracy >= {UPKEEP[0]:g}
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
}}
"""


def close_row(w):
    """The Overview's foot: close the Exchange, asked twice, as vanilla asks before leaving a power bloc."""
    from market_tab import sg
    ask = f"GetVariableSystem.Exists('{CLOSING}')"
    btn = lambda vis, key, click, tt, use="default_button": f"""		button = {{
			visible = "[{vis}]"
			size = {{ {(w - 20) // 2} 38 }}
			using = {use}
			text = "{key}"
			tooltip = "{tt}"
{click}		}}
"""
    yes = (f"\t\t\tonclick = \"{sg('exch_close', 'Execute')}\"\n\t\t\tonclick = \"[GetVariableSystem.Clear('{CLOSING}')]\"\n"
           "\t\t\tonclick = \"[GetVariableSystem.Clear('spec_exch_design')]\"\n")
    return f"""widget = {{
	visible = "[{FOUNDED}]"
	size = {{ {w} 58 }}
	flowcontainer = {{
		parentanchor = bottom|hcenter
		spacing = 10
{btn(f"Not({ask})", "SPEC_CLOSE_BTN", f"			onclick = \"[GetVariableSystem.Set('{CLOSING}', '1')]\"\n", "SPEC_CLOSE_BTN_TT")}\
{btn(ask, "SPEC_CLOSE_YES", yes, "SPEC_CLOSE_BTN_TT", "default_button_action")}\
{btn(ask, "SPEC_CLOSE_NO", f"			onclick = \"[GetVariableSystem.Clear('{CLOSING}')]\"\n", "SPEC_CLOSE_NO_TT")}	}}
}}
""" if ON else ""


def loc():
    if not ON:
        return ""
    E = "[concept_spec_exchange]"
    return (f' SPEC_FOUND_H: "No Exchange"\n'
            f' SPEC_FOUND_D: "Our merchants still settle their bills in coffee houses and counting rooms. A chartered {E} '
            f'would give them a floor, a list of quoted goods and a name the world can trust."\n'
            f' SPEC_FOUND_UPKEEP: "An {E} costs #N -{UPKEEP[0]:g}#! [concept_bureaucracy] while it stands #v Provincial#!, '
            f'and more as its Standing rises, to #N -{UPKEEP[3]:g}#! as a #v World Centre#!."\n'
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
            f'It costs #N -{UPKEEP[0]:g}#! [concept_bureaucracy] to begin with."\n'
            f' alert_spec_found_alert_action: "$SPEC_FINANCE$"\n'
            f' SPEC_CLOSE_BTN: "Close the Exchange"\n'
            f' SPEC_CLOSE_BTN_TT: "#header Close the Exchange#!\\nThe bell rings for the last time and the brokers go back to their coffee houses. '
            f'Its upkeep ends, and its Trust, charter, specialities and quoted goods are lost with it. We could not found another for #v {CLOSED_YEARS}#! years."\n'
            f' SPEC_CLOSE_YES: "Close It"\n'
            f' SPEC_CLOSE_NO: "Keep It"\n'
            f' SPEC_CLOSE_NO_TT: "Keep our {E} open"\n'
            + "".join(f' {m}: "Exchange Upkeep"\n {m}_desc: "The commissioners, the register of brokers and the '
                      f'settlement office that keep our {E} in good order."\n' for m in MODS)
            + "".join(f' {m}: "Exchange Specialities"\n {m}_desc: "The clerks, correspondents and agents our {E} keeps '
                      f'for the specialities it holds."\n' for m in SPEC_MODS))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
    assert len(HISTORIC) == 14 and len(set(HISTORIC)) == 14
    assert all(f"c:{t} ?= {{ spec_exch_found = yes }}" in on_actions() for t in HISTORIC)
    assert month("\t").count("add_modifier") == 8 and "var:spec_exch_stand = 3" in month("\t")
    assert "var:spec_pursue_n = 4" in month("\t")
    # four Standings, then 1..4 specialities summed: 25, 75, 150, 250
    assert [float(x.split("=")[1].split("#")[0]) for x in modifiers().split("\n") if "cost_add" in x][4:] == [25, 75, 150, 250]
    print("founding ok")
