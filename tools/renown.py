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


def strip():
    """exchanges.stat_strip's arguments: a place on the bar for each point the bank holds, the next filling."""
    bar = f"{P}.ScriptValue('spec_renown_bar')"
    segs = [(f"Subtract_CFixedPoint({bar}, '(CFixedPoint){i:g}')",
             f"And(GreaterThanOrEqualTo_CFixedPoint({bar}, '(CFixedPoint){i:g}'), LessThan_CFixedPoint({bar}, '(CFixedPoint){i + 1:g}'))",
             "SPEC_H_RENOWN_TT") for i in range(int(BANK))]
    return ("gfx/interface/icons/generic_icons/prestige.dds", "SPEC_H_RENOWN", "SPEC_RENOWN_NEXT", "SPEC_RENOWN_NUM", segs, "SPEC_H_RENOWN_TT")


def row(w):
    """Overview: one centred line, the bank and the ring."""
    return f"""textbox = {{
	parentanchor = hcenter
	max_width = {w - 30}
	autoresize = yes
	multiline = yes
	align = center|nobaseline
	text = "SPEC_RENOWN_LINE"
	tooltip = "SPEC_H_RENOWN_TT"
}}
"""


def loc():
    if not ON:
        return ""
    bank = f"[{P}.Var('spec_renown').GetValueWithDefault('(CFixedPoint){START:g}')|0]"
    ring = f"[{P}.Var('spec_renown_ring').GetValueWithDefault('(CFixedPoint)0')|0]"
    return (' SPEC_H_RENOWN: "[concept_spec_renown]"\n'
            ' concept_spec_renown: "Renown"\n'
            ' concept_spec_renown_desc: "What the world says of a [concept_country]\'s [concept_spec_exchange]. It is earned each month, faster at a higher '
            f'Standing and with more [concept_spec_trust], and spent to take a speciality, raise one a level or change the charter. An Exchange can hold #v {BANK:g}#!."\n'
            f' SPEC_RENOWN_NUM: "#v {bank}#!/{BANK:g}"\n'
            f' SPEC_RENOWN_NEXT: "#grey {ring}% to the next#!"\n'
            f' SPEC_RENOWN_LINE: "We hold #v {bank}#! Renown of #v {BANK:g}#!, and the next is #v {ring}%#! earned."\n'
            ' SPEC_H_RENOWN_TT: "#header Renown#!\\n$TOOLTIP_DELIMITER$\\n'
            f"What the world says of our [concept_spec_exchange]. Taking a speciality or raising its level spends #v {COST_SPECIALITY}#! Renown, and a new charter "
            f"#v {COST_CHARTER}#!. We can hold #v {BANK:g}#!, and earn no more while we do.\\n\\n"
            f"The next is #v {ring}%#! earned, and grows by #P [{P}.ScriptValue('spec_renown_month')|+=1]%#! a month. "
            "A higher Standing and more [concept_spec_trust] earn it faster.#indent_newline:3 "
            f"\\n#P +{QUOTE_GOOD:g}%#! when a quoted good's boom ends in a [concept_spec_correction]"
            f"\\n#N {QUOTE_BAD:g}%#! when one ends in a [concept_spec_collapse]"
            f"\\n#P +{CALM_PANIC:g}%#! when a [concept_spec_financial_panic] ends leaving no [concept_spec_bad_debts]"
            f"\\n#P +{LOAN:g}%#! when a foreign power repays our loan#!\"\n"
            + "".join(f' spec_renown_need_{n}_tt: "We hold #v {n}#! [concept_spec_renown]"\n' for n in sorted({COST_SPECIALITY, COST_CHARTER, COST_LEVEL})))


if __name__ == "__main__":
    assert "spec_renown_month" in values(120) and values(120).count("multiply") == 5 and "else = {" in values(120)
    assert "var:spec_renown >= 2" in need(2) and "always = no" in need(2) and "always = yes" in need(1)
    assert effects().count("$AMOUNT$") == 1 and "min = 0" in effects()
    print("renown ok")
