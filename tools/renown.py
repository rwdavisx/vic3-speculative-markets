"""Renown (EXCHANGE_REPLAN 2.3, step 3 of the build order): the Exchange's currency. A ring fills each month by its
Standing and Trust, and by how its quoted goods' booms end; a full ring banks a point (at most BANK). Points buy a
speciality or a new charter. Country variables: spec_renown (the bank), spec_renown_ring (0 to RING).
Owner 2026-12-05: "yes, bugs, then polish, then batch 3"; the numbers are the replan's draft (5.1).
ponytail: the AI is asked for a point but never charged one (its yearly picks call the effects directly); charge it
when its Renown is worth watching. Swapping a speciality and Call on Our Name are not built."""
import tuning

ON = tuning.get("EXCHANGE_ON", 1) and tuning.get("EXCH_RENOWN_ON", 1)
RING = 100
BANK = tuning.get("RENOWN_BANK", 3)
START = tuning.get("RENOWN_START", 1)                 # a new Exchange's bank: its first speciality
BASE, PER_STAND = tuning.get("RENOWN_BASE", 1), tuning.get("RENOWN_PER_STAND", 1)   # the ring's gain a month
BAND = tuning.get("RENOWN_BAND", (0.5, 0.75, 1, 1.25))  # times this by Trust level, Distrusted to Trusted
QUOTE_GOOD, QUOTE_BAD = tuning.get("RENOWN_CORRECTION", 15), tuning.get("RENOWN_COLLAPSE", -20)  # a quoted good's boom ending
CALM_PANIC = tuning.get("RENOWN_PANIC", 10)           # a panic that ends leaving no Bad Debts
LOAN = tuning.get("RENOWN_LOAN", 10)                  # a foreign loan repaid to us
COST_SPECIALITY, COST_CHARTER = tuning.get("RENOWN_COST_SPECIALITY", 1), tuning.get("RENOWN_COST_CHARTER", 2)
COST_LEVEL = tuning.get("RENOWN_COST_LEVEL", 1)  # raising a speciality a level (centres.LEVELS_ON)
P = "Country.MakeScope"


def values(calm):
    """spec_renown_month: the ring's gain this month. calm is centres.CALM, full Trust."""
    if not ON:
        return ""
    bands = "".join(f"\t{'if' if i == 3 else 'else_if'} = {{\n\t\tlimit = {{ has_variable = spec_centre_trust var:spec_centre_trust >= {calm * i / 4:g} }}\n"
                    f"\t\tmultiply = {BAND[i]:g}\n\t}}\n" for i in (3, 2, 1)) + f"\telse = {{\n\t\tmultiply = {BAND[0]:g}\n\t}}\n"
    return (f"spec_renown_month = {{\n\tvalue = {BASE:g}\n\tif = {{\n\t\tlimit = {{ has_variable = spec_exch_stand }}\n"
            f"\t\tadd = {{ value = var:spec_exch_stand multiply = {PER_STAND:g} }}\n\t}}\n{bands}}}\n\n") + bar_value()


def bar_value():
    """spec_renown_bar: the bank and the share of the next point earned, for the Overview's bar."""
    return (f"spec_renown_bar = {{\n\tvalue = {START:g}\n\tif = {{\n\t\tlimit = {{ has_variable = spec_renown }}\n"
            f"\t\tvalue = var:spec_renown\n\t\tadd = {{ value = var:spec_renown_ring divide = {RING} }}\n\t}}\n}}\n\n") if ON else ""


def effects():
    """spec_renown_add: the ring moves by AMOUNT (a full ring banks a point while there is room, an empty one stays at
    0). spec_renown_spend: N points leave the bank."""
    if not ON:
        return ""
    return f"""spec_renown_init = {{
	if = {{
		limit = {{ NOT = {{ has_variable = spec_renown }} }}
		set_variable = {{ name = spec_renown value = {START:g} }}
		set_variable = {{ name = spec_renown_ring value = 0 }}
	}}
}}

spec_renown_add = {{
	spec_renown_init = yes
	change_variable = {{ name = spec_renown_ring add = $AMOUNT$ }}
	if = {{
		limit = {{ var:spec_renown_ring >= {RING} var:spec_renown < {BANK:g} }}
		change_variable = {{ name = spec_renown add = 1 }}
		change_variable = {{ name = spec_renown_ring add = -{RING} }}
	}}
	set_variable = {{ name = spec_renown_ring value = {{ value = var:spec_renown_ring min = 0 max = {RING} }} }}
}}

spec_renown_spend = {{
	spec_renown_init = yes
	set_variable = {{ name = spec_renown value = {{ value = var:spec_renown subtract = $N$ min = 0 }} }}
}}

"""


def month(t):
    """In the ranking pass, for each founded Exchange."""
    return f"{t}spec_renown_add = {{ AMOUNT = spec_renown_month }}\n" if ON else ""


def add(amount, t):
    """The ring moves by amount, on an Exchange (has spec_centre_trust)."""
    return f"{t}spec_renown_add = {{ AMOUNT = {amount:g} }}\n" if ON and amount else ""


def need(n, t="\t", free=""):
    """A trigger's lines: n points in the bank (an Exchange from before Renown holds START)."""
    if not ON:
        return ""
    old = f"{t}\t\tAND = {{\n{t}\t\t\tNOT = {{ has_variable = spec_renown }}\n{t}\t\t\talways = {'yes' if START >= n else 'no'}\n{t}\t\t}}\n"
    return (f"{t}custom_tooltip = {{\n{t}\ttext = spec_renown_need_{n}_tt\n{t}\tOR = {{\n"
            f"{t}\t\tAND = {{\n{t}\t\t\thas_variable = spec_renown\n{t}\t\t\tvar:spec_renown >= {n}\n{t}\t\t}}\n{old}" + (f"{t}\t\t{free}\n" if free else "") + f"{t}\t}}\n{t}}}\n")


def spend(n, t="\t\t"):
    return f"{t}spec_renown_spend = {{ N = {n} }}\n" if ON else ""


def ring():
    """The middle of the specialities (centres.names_ring), as vanilla's mandate ring between the principles
    (power_bloc_panel.gui:1556): how far the next Renown is won."""
    pct = f"{P}.Var('spec_renown_ring').GetValueWithDefault('(CFixedPoint)0')"
    return f"""widget = {{
	size = {{ 120 120 }}
	parentanchor = vcenter
	tooltip = "SPEC_H_RENOWN_TT"
	icon = {{
		size = {{ 100% 100% }}
		texture = "gfx/interface/power_blocs/powerbloc_progressbar_frame.dds"
	}}
	round_progress_default = {{
		size = {{ 80% 80% }}
		parentanchor = center
		value = "[FixedPointToFloat(Divide_CFixedPoint({pct}, '(CFixedPoint){RING}'))]"
	}}
	flowcontainer = {{
		parentanchor = center
		direction = vertical
		icon = {{
			size = {{ 30 30 }}
			parentanchor = hcenter
			texture = "gfx/interface/icons/generic_icons/prestige.dds"
		}}
		textbox = {{
			parentanchor = hcenter
			autoresize = yes
			align = nobaseline
			using = fontsize_large
			text = "SPEC_RENOWN_PCT"
		}}
	}}
}}
"""


def hand():
    """Under the specialities, as vanilla's count of mandates under the principles: the Renown we hold."""
    return """textbox = {
	parentanchor = hcenter
	autoresize = yes
	align = nobaseline
	using = fontsize_large
	text = "SPEC_RENOWN_HAND"
	tooltip = "SPEC_H_RENOWN_TT"
}
"""


def loc():
    if not ON:
        return ""
    bank = f"[{P}.Var('spec_renown').GetValueWithDefault('(CFixedPoint){START:g}')|0]"
    ring = f"[{P}.Var('spec_renown_ring').GetValueWithDefault('(CFixedPoint)0')|0]"
    return (' SPEC_H_RENOWN: "[concept_spec_renown]"\n'
            ' concept_spec_renown: "Renown"\n'
            ' concept_spec_renown_desc: "The name a [concept_country]\'s [concept_spec_exchange] has made for itself in the counting houses of the world. '
            'It grows month by month, and sooner for a house of high Standing that keeps its [concept_spec_trust]. $concept_spec_renown$ is spent to take up a '
            f'speciality, to raise one a level or to trade under a new charter. No Exchange can keep more than #v {BANK:g}#! in hand."\n'
            f' SPEC_RENOWN_PCT: "#v {ring}%#!"\n'
            f' SPEC_RENOWN_HAND: "We hold #v {bank}#! of #v {BANK:g}#! [concept_spec_renown]"\n'
            ' SPEC_H_RENOWN_TT: "#header Renown#!\\n$TOOLTIP_DELIMITER$\\n'
            f"The name our [concept_spec_exchange] has made for itself abroad. A speciality taken up or raised a level costs us #v {COST_SPECIALITY}#! Renown, and a new charter "
            f"#v {COST_CHARTER}#!. We can keep #v {BANK:g}#! in hand, and win no more until some is spent.\\n\\n"
            f"The next is #v {ring}%#! won and grows by #P [{P}.ScriptValue('spec_renown_month')|+=1]%#! a month. "
            "A higher Standing and greater [concept_spec_trust] bring it sooner.#indent_newline:3 "
            f"\\n#P +{QUOTE_GOOD:g}%#! when a boom in a quoted good ends in a [concept_spec_correction]"
            f"\\n#N {QUOTE_BAD:g}%#! when it ends in a [concept_spec_collapse]"
            f"\\n#P +{CALM_PANIC:g}%#! when a [concept_spec_financial_panic] passes and leaves no [concept_spec_bad_debts]"
            f"\\n#P +{LOAN:g}%#! when a foreign power repays what we lent#!\"\n"
            + "".join(f' spec_renown_need_{n}_tt: "We have #v {n}#! [concept_spec_renown] in hand"\n' for n in sorted({COST_SPECIALITY, COST_CHARTER, COST_LEVEL})))


if __name__ == "__main__":
    assert "spec_renown_month" in values(120) and values(120).count("multiply") == 5 and "else = {" in values(120)
    assert "var:spec_renown >= 2" in need(2) and "always = no" in need(2) and "always = yes" in need(1)
    assert effects().count("$AMOUNT$") == 1 and "min = 0" in effects()
    print("renown ok")
