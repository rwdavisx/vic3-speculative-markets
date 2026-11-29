"""The Banking tab's Credit Network section (1.4.0), the first on the tab under the Charts expander (market_tab.tabs): what
credit does to our builders, the "so what" of everything under it.

    Credit Network                                              +1.3% construction   the section header: the net effect
    [icon]  +1.3%                                                          Growing   the net effect, large, and one word
            Construction Efficiency                                                  for what the network is doing
    [=======green=======|.red.|          (o) target                              ]   the network, what a panic now would
     Grows toward +3.4%                                -0.5% if a panic began now    take (red) and the mark it comes to rest at
       Network +1.3%     |     Debt Service -0.0%     |     Price of Credit x0.65    the three parts, each its own tooltip
     (!) Credit is getting expensive                                                 only while debt service outgrows it

Presentation only: every figure is a script value or variable of leverage.py (spec_credit_net*, spec_lev_carry_*,
spec_rate_part_*); the state word works the network's next monthly change out from them as leverage.NET_MONTHLY does, and
the mark is where that rule comes to rest at this month's leverage (script(): var:spec_credit_net_rest, display only)."""
import calc
import leverage
import market_tab as mt
from market_tab import P, W, BAR_W, BARS, CLEAR, FLAT, SLIDE, GAP, fx, v, sv, gt, ind, fill, framed_bar, block, header

ICON = __import__("icons").path("credit_network")
ON = bool(leverage.NETWORK and leverage.CARRY_ON)
ROW_H, ICON_SIZE, STAT_H = 60, 48, 30
SIDE = (W - BAR_W) // 2  # every row starts where the bar does
# the bar runs to HEADROOM x the larger of the network and its mark, so the mark always sits inside it
HEADROOM = 1.25
# the network counts as Settled while its next monthly change is under this (in tenths of a percent, as spec_credit_net)
STILL = 0.02

NET, CARRY, EFF = sv("spec_credit_net_pct"), sv("spec_lev_carry_pct"), sv("spec_credit_net_effect")
KEPT, CUT = sv("spec_credit_net_kept_pct"), sv("spec_credit_net_cut_pct")
# where the network comes to rest at this month's leverage, in the network's own shown units (percent of construction
# efficiency, less the share that goes to booming industries): script() keeps it monthly, in tenths of a percent as
# spec_credit_net; a country it has not reached yet reads the nominal target
REST = (f"Multiply_CFixedPoint(Multiply_CFixedPoint({P}.Var('spec_credit_net_rest').GetValueWithDefault({sv('spec_credit_net_to')}), "
        f"{fx(leverage.NET_STEP * 100 * (1 - leverage.NET_BOOM_SHARE if leverage.NET_BOOM else 1))}), {sv('spec_impact')})")
TOP = f"Max_CFixedPoint(Max_CFixedPoint({NET}, {REST}), {fx(0.1)})"
RATE, MKT, TRUST = sv("spec_lev_carry_rate"), sv("spec_lev_carry_rate_mkt"), sv("spec_lev_carry_trust")
LEV, NORMAL = sv("spec_lev_net_sv"), sv("spec_normal_limit")
LOSS = f"Subtract_CFixedPoint({NET}, {KEPT})"  # what a panic now would take, in points
DEAR = gt(sv("spec_credit_dear"))
FROZEN = f"Or({P}.Var('spec_panic').IsSet, {P}.Var('spec_crunch').IsSet)"
SHOWS = lambda x: f"GreaterThanOrEqualTo_CFixedPoint({x}, {fx(0.05)})"  # reads 0.1 or more at one decimal


def _next_change():
    """The network's change next month if it is calm, in tenths of a percent: leverage.NET_MONTHLY's own steps (keep
    1 - NET_DECAY, close NET_GAIN of the gap to the target, compound) on the variable it keeps."""
    raw = v("spec_credit_net")
    kept = f"Multiply_CFixedPoint({raw}, {fx(1 - leverage.NET_DECAY)})"
    gap = f"Subtract_CFixedPoint({sv('spec_credit_net_to')}, {kept})"
    if leverage.NET_DOWN != 1:
        gap = f"Select_CFixedPoint(LessThan_CFixedPoint({gap}, {fx(0)}), Multiply_CFixedPoint({gap}, {fx(leverage.NET_DOWN)}), {gap})"
    grown = (f"Multiply_CFixedPoint(Multiply_CFixedPoint({kept}, {sv('spec_credit_net_rate')}), "
             f"Subtract_CFixedPoint({fx(1)}, Divide_CFixedPoint({kept}, {fx(leverage.NET_CAP / leverage.NET_STEP)})))")
    return f"Subtract_CFixedPoint(Add_CFixedPoint(Add_CFixedPoint({kept}, Multiply_CFixedPoint({gap}, {fx(leverage.NET_GAIN)})), {grown}), {raw})"


CHANGE = _next_change() if ON else fx(0)
GROWING = f"GreaterThanOrEqualTo_CFixedPoint({CHANGE}, {fx(STILL)})"
FADING = f"LessThanOrEqualTo_CFixedPoint({CHANGE}, {fx(-STILL)})"


def by_state(prefix):
    """A loc key by what the network is doing: _FROZEN in a panic or under Bad Debts, _GROW toward its mark, _NONE with
    nothing to show yet, _FADE down to its mark, else _STILL, at it."""
    pick = lambda test, key, rest: f"SelectLocalization({test}, '{prefix}_{key}', {rest})"
    rest = pick(f"Not({SHOWS(NET)})", "NONE", pick(FADING, "FADE", f"'{prefix}_STILL'"))
    return f"[SelectLocalization({FROZEN}, '{prefix}_FROZEN', SelectLocalization({GROWING}, '{prefix}_GROW', {rest}))]"


def _of_top(x):
    """A share of the bar: the bar runs to HEADROOM x the network or its mark, whichever is larger."""
    return f"Divide_CFixedPoint({x}, Multiply_CFixedPoint({TOP}, {fx(HEADROOM)}))"


def script():
    """The mark's value, kept monthly on every country with a network: var:spec_credit_net_rest, where leverage.NET_MONTHLY's
    rule comes to rest at this month's leverage, in tenths of a percent. With kept = 1 - NET_DECAY, C = NET_CAP in tenths,
    g = NET_GAIN, r the compounding rate and T the target, a month's change is zero where
        r kept^2 N^2 + (1 - kept (1 - g + r)) C N - g C T = 0,
    so N = 2K / (B + S) (or (S - B) / 2A while B is negative: compounding outruns the decay), S the root of B^2 + 4AK by
    Newton's steps. Display only: nothing but the Credit Network section reads it (generate writes this through
    credit_ai.script). Checked against 20,000 months of the rule itself, 0.5 to 12 months of leverage, 2026-11-28."""
    if not ON:
        return {}
    kept, cap, num = 1 - leverage.NET_DECAY, leverage.NET_CAP / leverage.NET_STEP, leverage.num
    t = "\t"

    def solve(gain):
        newton = f"{t * 2}set_local_variable = {{ name = spec_nr_s value = {{ value = local_var:spec_nr_d divide = local_var:spec_nr_s add = local_var:spec_nr_s multiply = 0.5 }} }}\n"
        return (f"{t}set_local_variable = {{ name = spec_nr_b value = {{ value = 1 subtract = {num(gain)} add = spec_credit_net_rate multiply = {num(-kept)} add = 1 multiply = {num(cap)} }} }}\n"
                f"{t}set_local_variable = {{ name = spec_nr_k value = {{ value = spec_credit_net_to multiply = {num(gain * cap)} }} }}\n"
                f"{t}set_local_variable = {{ name = spec_nr_d value = {{ value = local_var:spec_nr_a multiply = local_var:spec_nr_k multiply = 4 "
                f"add = {{ value = local_var:spec_nr_b multiply = local_var:spec_nr_b }} min = 0 }} }}\n"
                f"{t}set_local_variable = {{ name = spec_nr_s value = 0 }}\n"
                f"{t}if = {{\n{t * 2}limit = {{ local_var:spec_nr_d > 0 }}\n"
                f"{t * 2}set_local_variable = {{ name = spec_nr_s value = {{ value = local_var:spec_nr_d divide = 40 add = 2 }} }}\n"
                + newton * 12 + f"{t}}}\n"
                f"{t}if = {{\n{t * 2}limit = {{ local_var:spec_nr_b < 0 local_var:spec_nr_a > 0 }}\n"
                f"{t * 2}set_local_variable = {{ name = spec_nr value = {{ value = local_var:spec_nr_s subtract = local_var:spec_nr_b divide = {{ value = local_var:spec_nr_a multiply = 2 }} }} }}\n{t}}}\n"
                f"{t}else_if = {{\n{t * 2}limit = {{ local_var:spec_nr_k > 0 }}\n"
                f"{t * 2}set_local_variable = {{ name = spec_nr value = {{ value = local_var:spec_nr_k multiply = 2 divide = {{ value = local_var:spec_nr_b add = local_var:spec_nr_s min = 0.001 }} }} }}\n{t}}}\n"
                f"{t}else = {{\n{t * 2}set_local_variable = {{ name = spec_nr value = 0 }}\n{t}}}\n")
    # above its target the network closes on it at NET_DOWN x the rate: the same equation with that gain
    above = "" if leverage.NET_DOWN == 1 else (
        f"{t}if = {{\n{t * 2}limit = {{ local_var:spec_nr > spec_credit_net_to }}\n"
        + "".join(t + line + "\n" for line in solve(leverage.NET_GAIN * leverage.NET_DOWN).splitlines()) + f"{t}}}\n")
    effect = (f"# where the Credit Network comes to rest at this month's leverage (credit_block.script), for its bar's mark\n"
              f"spec_net_rest_update = {{\n"
              f"{t}set_local_variable = {{ name = spec_nr_a value = {{ value = spec_credit_net_rate multiply = {num(kept * kept)} }} }}\n"
              + solve(leverage.NET_GAIN) + above
              + f"{t}set_variable = {{ name = spec_credit_net_rest value = {{ value = local_var:spec_nr min = 0 max = {num(cap)} }} }}\n}}\n")
    on_action = ("# the Credit Network bar's mark (credit_block.script): only an on_actions list on vanilla's on_action\n"
                 "on_monthly_pulse_country = {\n\ton_actions = { spec_net_rest_month }\n}\n\n"
                 "spec_net_rest_month = {\n\ttrigger = {\n\t\thas_variable = spec_credit_net\n\t}\n\teffect = {\n\t\tspec_net_rest_update = yes\n\t}\n}\n")
    return {"common/scripted_effects/spec_credit_block_effects.txt": effect,
            "common/on_actions/spec_credit_block_on_actions.txt": on_action}


def _bar():
    """The network on a scale that keeps its mark inside: red to the network, green over it to what a panic now would
    leave (so the red left showing is what it takes), and vanilla's goal marker where it comes to rest (REST)."""
    target = f"""progressbar = {{
	size = {{ 100% 100% }}
	visible = "[{SHOWS(REST)}]"
	progresstexture = "{CLEAR}"
	noprogresstexture = "{CLEAR}"
{ind(SLIDE, 1)}	min = 0
	max = 1
	value = "[FixedPointToFloat({_of_top(REST)})]"
	marker = {{
		widget = {{
			size = {{ 44 22 }}
			parentanchor = vcenter
			widgetanchor = center
			tooltip = "SPEC_NETB_REST_TT"
			icon = {{
				size = {{ 100% 100% }}
				texture = "{BARS}/progressbar_marker.dds"
			}}
		}}
	}}
}}
"""
    inner = fill("progressbar_bad", 1, _of_top(NET), gt(NET), alpha=0.6) + fill("progressbar_green", 1, _of_top(KEPT), gt(KEPT)) + target
    caption = lambda key, align, visible="": f"""	textbox = {{
		position = {{ 0 26 }}
		size = {{ {BAR_W} 18 }}
		align = {align}|nobaseline
		using = fontsize_small
		text = "{key}"
{visible}	}}
"""
    return f"""widget = {{
	size = {{ {BAR_W} 44 }}
	parentanchor = hcenter
	tooltip = "SPEC_NETB_BAR_TT"
	widget = {{
		size = {{ {BAR_W} 22 }}
{ind(framed_bar(BAR_W, 22, inner), 2)}	}}
{caption("SPEC_NETB_BAR_LEFT", "left")}{caption("SPEC_NETB_BAR_RIGHT", "right", f'{chr(9) * 2}visible = "[{SHOWS(NET)}]"{chr(10)}')}}}
"""


def _stats():
    """The parts of the net effect in one evenly spaced row, a thin divider between them, each with its own tooltip."""
    cells = [("SPEC_NETB_STAT_NET", "SPEC_NETB_NETWORK_TT"), ("SPEC_NETB_STAT_CARRY", "SPEC_EFFECT_CARRY_TT")] + (
        [("SPEC_NETB_PRICE", "SPEC_NETB_PRICE_TT")] if leverage.CARRY_RATE else [])
    cell_w = BAR_W // len(cells)
    cell = lambda key, tt: f"""widget = {{
	size = {{ {cell_w} {STAT_H} }}
	tooltip = "{tt}"
	textbox = {{
		size = {{ 100% 100% }}
		margin = {{ 6 0 }}
		align = center|nobaseline
		fontsize_min = 12
		elide = right
		text = "{key}"
	}}
}}
"""
    return f"""flowcontainer = {{
	parentanchor = hcenter
{ind("vertical_divider = {}\n".join(cell(*c) for c in cells), 1)}}}
"""


def section():
    """The Banking tab's first section (market_tab.tabs)."""
    if not ON:
        return ""
    lead = f"""widget = {{
	size = {{ {W} {ROW_H} }}
	tooltip = "SPEC_EFFECT_NET_TT"
	icon = {{
		size = {{ {ICON_SIZE} {ICON_SIZE} }}
		position = {{ {SIDE} 0 }}
		parentanchor = vcenter
		texture = "{ICON}"
	}}
	textbox = {{
		position = {{ {SIDE + ICON_SIZE + 12} 4 }}
		size = {{ 200 32 }}
		align = left|nobaseline
		using = fontsize_xxl
		text = "SPEC_NETB_NET"
	}}
	textbox = {{
		position = {{ {SIDE + ICON_SIZE + 12} 34 }}
		size = {{ 260 22 }}
		align = left|nobaseline
		elide = right
		fontsize_min = 12
		text = "SPEC_NETB_LABEL"
	}}
	textbox = {{
		position = {{ -{SIDE} 0 }}
		parentanchor = right|vcenter
		autoresize = yes
		align = right|nobaseline
		using = fontsize_large
		text = "SPEC_NETB_STATE"
	}}
}}
"""
    dear = f"""widget = {{
	size = {{ {BAR_W} 28 }}
	parentanchor = hcenter
	visible = "[{DEAR}]"
	flowcontainer = {{
		parentanchor = vcenter
		spacing = 6
		tooltip = "SPEC_CREDIT_DEAR_TT"
		icon = {{
			size = {{ 24 24 }}
			parentanchor = vcenter
			texture = "{mt.WARNING}"
		}}
		textbox = {{
			autoresize = yes
			parentanchor = vcenter
			align = left|nobaseline
			text = "SPEC_CREDIT_DEAR"
		}}
	}}
}}
"""
    # its own column, so the warning's row takes no room while it is hidden
    rows = f"""flowcontainer = {{
	direction = vertical
	parentanchor = hcenter
	spacing = {GAP}
	ignoreinvisible = yes
{ind(lead + _bar() + _stats() + dear, 1)}}}
"""
    return block(header("SPEC_H_NET", "SPEC_H_NET_RIGHT", "SPEC_EFFECT_NET_TT"), rows)


def normal_marker(width, months):
    """The Leverage scale's mark at Normal credit's ceiling (spec_normal_limit, out of `months`), its tooltip on a wider
    clear strip around the line so it can be hovered."""
    if not (leverage.ON and leverage.NORMAL_SHARE < 1):
        return ""
    return f"""progressbar = {{
	size = {{ 100% 100% }}
	progresstexture = "{CLEAR}"
	noprogresstexture = "{CLEAR}"
{ind(SLIDE, 1)}	min = 0
	max = {months}
	value = "[FixedPointToFloat({NORMAL})]"
	marker = {{
		widget = {{
			size = {{ 100% 100% }}
			icon = {{
				size = {{ 2 100% }}
				widgetanchor = right
				texture = "{FLAT}"
				color = {{ 0.85 0.9 1 0.95 }}
			}}
			icon = {{
				size = {{ 12 100% }}
				position = {{ 5 0 }}
				widgetanchor = right
				texture = "{CLEAR}"
				tooltip = "SPEC_EFFECT_NORMAL_TT"
			}}
		}}
	}}
}}
"""


def loc():
    if not ON:
        return ""
    pct = leverage.pct
    loose = "[Concept('concept_spec_credit_policy','$concept_spec_credit_policy_loose$')]"
    # the Carrying Cost's parts as breakdown lines, from the tuned values
    carry_lines = ((f"\\n#N -{pct(leverage.CARRY, 1)}#! for each month past #v {leverage.CARRY_FROM:g}#!" if leverage.CARRY else "")
                   + (f"\\n#N -{pct(leverage.CARRY_HI, 1)}#! for {'each month' if leverage.CARRY_HI_POW == 1 else 'the first month, and steeply more for each after it,'} "
                      f"past the #v [{NORMAL}|1]#! that Normal credit lends{'' if leverage.CARRY_ANY else ', under ' + loose}" if leverage.CARRY_HI and leverage.CARRY_HI_FROM < 0 else
                      f"\\n#N -{pct(leverage.CARRY_HI, 1)}#! more for each month past #v {leverage.CARRY_HI_FROM:g}#!" if leverage.CARRY_HI else "")
                   + (f"\\n#v x[{RATE}|2]#! from the Price of Credit" if leverage.CARRY_RATE else ""))
    # the price of credit's market terms, each a line while it moves the price (leverage.RATE, spec_rate_part_*)
    rate_rows = [(f"spec_rate_part_{k}", f"SPEC_NETB_RATE_{k.upper()}") for k, on in
                 (("conf", leverage.RATE["RATE_CONF"]), ("lax", leverage.RATE["RATE_LAX"]), ("panic", leverage.RATE["RATE_PANIC"]),
                  ("after", leverage.RATE["RATE_AFTER"])) if on]
    rate_words = {"conf": "[concept_spec_market_confidence]", "lax": "[concept_spec_lending_standards]", "panic": "the [concept_spec_financial_panic]",
                  "after": "the months after a [concept_spec_financial_panic]"}
    price = ", at a Price of Credit of $SPEC_NETB_PRICE_X$" if leverage.CARRY_RATE else ""
    boom = " A further share goes to the industries booming now." if leverage.NET_BOOM else ""
    months = f"#v [{LEV}|1]#! months of [concept_spec_leverage]"
    service = "[concept_spec_debt_service]"
    out = f""" SPEC_H_NET: "Credit Network"
 SPEC_H_NET_TT: "#header $concept_spec_credit_network$#!\\n$TOOLTIP_DELIMITER$\\n$concept_spec_credit_network_desc$"
 SPEC_H_NET_RIGHT: "$SPEC_NETB_NET$ construction"
 SPEC_NETB_LABEL: "Construction Efficiency"
 SPEC_NETB_NET: "[SelectLocalization({SHOWS(f'Abs_CFixedPoint({EFF})')}, SelectLocalization(LessThan_CFixedPoint({EFF}, {fx(0)}), 'SPEC_NETB_NET_NEG', 'SPEC_NETB_NET_POS'), 'SPEC_NETB_NET_ZERO')]"
 SPEC_NETB_NET_POS: "#P +[{EFF}|1]%#!"
 SPEC_NETB_NET_NEG: "#N [{EFF}|1]%#!"
 SPEC_NETB_NET_ZERO: "#v +0.0%#!"
 SPEC_NETB_NETWORK_V: "[SelectLocalization({SHOWS(NET)}, 'SPEC_NETB_NETWORK_V_POS', 'SPEC_NETB_NETWORK_V_ZERO')]"
 SPEC_NETB_NETWORK_V_POS: "#P +[{NET}|1]%#!"
 SPEC_NETB_NETWORK_V_ZERO: "#v +0.0%#!"
 SPEC_NETB_CARRY_V: "[SelectLocalization({SHOWS(CARRY)}, 'SPEC_NETB_CARRY_V_NEG', 'SPEC_NETB_CARRY_V_ZERO')]"
 SPEC_NETB_CARRY_V_NEG: "#N -[{CARRY}|1]%#!"
 SPEC_NETB_CARRY_V_ZERO: "#v -0.0%#!"
 SPEC_NETB_STATE: "{by_state('SPEC_NETB_STATE')}"
 SPEC_NETB_STATE_GROW: "#P Growing#!"
 SPEC_NETB_STATE_STILL: "#v Settled#!"
 SPEC_NETB_STATE_FADE: "#N Fading#!"
 SPEC_NETB_STATE_FROZEN: "#N Frozen#!"
 SPEC_NETB_STATE_NONE: "#v None Yet#!"
 SPEC_NETB_LINE: "{by_state('SPEC_NETB_LINE')}"
 SPEC_NETB_LINE_GROW: "Grows toward #P +[{REST}|1]%#! at {months}"
 SPEC_NETB_LINE_STILL: "Settled at its mark for {months}"
 SPEC_NETB_LINE_FADE: "Fades toward #v +[{REST}|1]%#! at {months}"
 SPEC_NETB_LINE_FROZEN: "Frozen while a [concept_spec_financial_panic] runs or [concept_spec_bad_debts] last"
 SPEC_NETB_LINE_NONE: "Grows in calm months as [concept_spec_leverage] rises"
 SPEC_EFFECT_NET_TT: "#header [concept_spec_credit_network]#!\\n$SPEC_NETB_NET$ Construction Efficiency\\n$TOOLTIP_DELIMITER$\\n$SPEC_NETB_NETWORK_V$ from the network\\n$SPEC_NETB_CARRY_V$ from {service}{price}\\n$TOOLTIP_DELIMITER$\\n$EFFECT_LIST_BULLET$$SPEC_NETB_LINE$\\n$EFFECT_LIST_BULLET$A [concept_spec_financial_panic] now would take #N [{CUT}|0]%#! of it\\n$TOOLTIP_DELIMITER$\\nThe banks, contractors and railway companies that gather around our credit in calm years speed up our builders."
 SPEC_NETB_STAT_NET: "Network $SPEC_NETB_NETWORK_V$"
 SPEC_NETB_STAT_CARRY: "Debt Service $SPEC_NETB_CARRY_V$"
 SPEC_NETB_NETWORK_TT: "#header Network#!\\n$SPEC_NETB_NETWORK_V$ Construction Efficiency\\n$TOOLTIP_DELIMITER$\\nWhat our [concept_spec_credit_network] gives the builders of every state.{boom}\\n\\n$SPEC_NETB_LINE$."
 SPEC_EFFECT_CARRY_TT: "#header {service}#!\\n$SPEC_NETB_CARRY_V$ Construction Efficiency\\n$TOOLTIP_DELIMITER$\\nTied up in servicing {months}.\\n{carry_lines}"
 SPEC_NETB_BAR_LEFT: "{by_state('SPEC_NETB_BAR')}"
 SPEC_NETB_BAR_GROW: "#low Grows toward #v +[{REST}|1]%#!#!"
 SPEC_NETB_BAR_FADE: "#low Fades toward #v +[{REST}|1]%#!#!"
 SPEC_NETB_BAR_STILL: "#low Settled at #v +[{REST}|1]%#!#!"
 SPEC_NETB_BAR_NONE: ""
 SPEC_NETB_REST: "#low Resting Point#!"
 SPEC_NETB_REST_TT: "#header Resting Point#!\\n#v +[{REST}|1]%#! Construction Efficiency\\n$TOOLTIP_DELIMITER$\\nWhere our [concept_spec_credit_network] settles if we keep {months}. Below this mark it grows toward it in calm months, above it it fades back.\\n\\nMore [concept_spec_leverage] moves the mark right, paying loans off moves it left."
 SPEC_NETB_BAR_FROZEN: "#low Not growing while the banks are in trouble#!"
 SPEC_NETB_BAR_RIGHT: "#low #N -[{LOSS}|1]%#! if a panic began now#!"
 SPEC_NETB_BAR_TT: "#header [concept_spec_credit_network]#!\\n$SPEC_NETB_NETWORK_V$ Construction Efficiency\\n$TOOLTIP_DELIMITER$\\n#v +[{REST}|1]%#! at its mark, where {months} bring it to rest\\n#N -[{LOSS}|1]%#! if a [concept_spec_financial_panic] began now, #N [{CUT}|0]%#! of it\\n\\n$SPEC_NETB_LINE$."
 SPEC_NETB_PRICE: "Price of Credit $SPEC_NETB_PRICE_X$"
 SPEC_NETB_PRICE_X: "[SelectLocalization(GreaterThan_CFixedPoint({RATE}, {fx(1)}), 'SPEC_NETB_PRICE_HI', SelectLocalization(LessThan_CFixedPoint({RATE}, {fx(1)}), 'SPEC_NETB_PRICE_LO', 'SPEC_NETB_PRICE_EVEN'))]"
 SPEC_NETB_PRICE_HI: "#N x[{RATE}|2]#!"
 SPEC_NETB_PRICE_LO: "#P x[{RATE}|2]#!"
 SPEC_NETB_PRICE_EVEN: "#v x[{RATE}|2]#!"
 SPEC_NETB_PRICE_TT: "#header Price of Credit#!\\n$SPEC_NETB_PRICE_X$ on our {service}\\n$TOOLTIP_DELIMITER$\\n#v x[{MKT}|2]#! from the market{calc.lines(rate_rows, lambda n: sv(n))}\\n#v x[{TRUST}|2]#! from our [concept_spec_exchange]'s [concept_spec_trust]"
 SPEC_CREDIT_DEAR: "#N Credit is getting expensive#!"
 SPEC_CREDIT_DEAR_TT: "#header Credit Is Getting Expensive#!\\n$TOOLTIP_DELIMITER$\\nOur {service} is growing faster than our [concept_spec_credit_network], so what credit gives our builders, now $SPEC_NETB_NET$, is shrinking.\\n\\nPaying loans off, or going back under what Normal credit lends, brings it down."
"""
    # each a line under the market's figure, as calc.line writes a breakdown
    out += "".join(f' {key}: "{calc.line(sv(n), "-=2", rate_words[n[len("spec_rate_part_"):]])}"\n' for n, key in rate_rows)
    return out
