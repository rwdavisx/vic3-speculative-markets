"""The Banking tab's Credit Network section (1.4.0), the first on the tab under the Charts expander (market_tab.tabs): what
credit does to our builders, the "so what" of everything under it.

    Credit Network                                              +1.3% construction   the section header: the net effect
    [icon]  +1.3%                                                Growing to +3.4%   the net effect, large, and what the
            Construction Efficiency                                                  network is doing, toward its mark
    [=======green=======|.red.|          (o) target                              ]   the network, what a panic now would
                                                       -0.5% if a panic began now    take (red) and the mark it comes to rest at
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
# the network counts as Settled while its next monthly change is under this (in tenths of a percent, as spec_credit_net)
STILL = 0.02
# the bar's rungs, in points of construction efficiency
RUNG = 10

NET, CARRY, EFF = sv("spec_credit_net_pct"), sv("spec_lev_carry_pct"), sv("spec_credit_net_effect")
KEPT, CUT = sv("spec_credit_net_kept_pct"), sv("spec_credit_net_cut_pct")
# where the network comes to rest at this month's leverage, in the network's own shown units (percent of construction
# efficiency, less the share that goes to booming industries): script() keeps it monthly, in tenths of a percent as
# spec_credit_net; a country it has not reached yet reads the nominal target
REST = (f"Multiply_CFixedPoint(Multiply_CFixedPoint({P}.Var('spec_credit_net_rest').GetValueWithDefault({sv('spec_credit_net_to')}), "
        f"{fx(leverage.NET_STEP * 100 * (1 - leverage.NET_BOOM_SHARE if leverage.NET_BOOM else 1))}), {sv('spec_impact')})")
# 2026-11-29 the user: a fixed scale, 0 to the network's ceiling (leverage.NET_CAP) in the same shown units as REST
TOP = (f"Max_CFixedPoint(Multiply_CFixedPoint({fx(leverage.NET_CAP * 100 * (1 - leverage.NET_BOOM_SHARE if leverage.NET_BOOM else 1))}, "
       f"{sv('spec_impact')}), {fx(0.1)})")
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
    """A share of the bar, which runs from nothing to the network's ceiling."""
    return f"Min_CFixedPoint(Divide_CFixedPoint({x}, {TOP}), {fx(1)})"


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
    """The network on a fixed scale to its ceiling, in green, what a panic would take pulsing red past a Panic line, rungs every RUNG points and a thin line at its target (REST)."""
    target = f"""progressbar = {{
	size = {{ 100% 100% }}
	visible = "[{SHOWS(REST)}]"
	progresstexture = "{CLEAR}"
	noprogresstexture = "{CLEAR}"
{ind(SLIDE, 1)}	min = 0
	max = 1
	value = "[FixedPointToFloat({_of_top(REST)})]"
	marker = {{
		# 2026-11-29 the user: a line, not vanilla's large goal marker; the widget is wider than it, for the tooltip
		widget = {{
			size = {{ 14 28 }}
			parentanchor = vcenter
			widgetanchor = center
			tooltip = "SPEC_NETB_REST_TT"
			icon = {{
				size = {{ 3 28 }}
				parentanchor = center
				texture = "{FLAT}"
				color = {{ 1 1 1 0.9 }}
			}}
		}}
	}}
}}
"""
    # 2026-11-29 the user: rungs every RUNG points to give the fixed scale its size (only those inside it, as Market
    # Impact moves the ceiling)
    marker = lambda value, body, visible: f"""progressbar = {{
	size = {{ 100% 100% }}
	visible = "[{visible}]"
	progresstexture = "{CLEAR}"
	noprogresstexture = "{CLEAR}"
{ind(SLIDE, 1)}	min = 0
	max = 1
	value = "[FixedPointToFloat({value})]"
	marker = {{
{ind(body, 2)}	}}
}}
"""
    # where a panic now would leave the network (KEPT): the Market Confidence bar's Panic line and tag
    risk = marker(_of_top(KEPT), f"""widget = {{
	size = {{ 100% 100% }}
	icon = {{
		position = {{ -1 0 }}
		size = {{ 3 100% }}
		texture = "{FLAT}"
		color = {{ 0.8 0.2 0.15 1 }}
		tooltip = "SPEC_NETB_PANIC_TT"
	}}
	textbox = {{
		position = {{ -5 0 }}
		size = {{ 60 100% }}
		widgetanchor = right
		align = right|nobaseline
		using = fontsize_small
		text = "SPEC_NETB_PANIC_TAG"
		tooltip = "SPEC_NETB_PANIC_TT"
	}}
}}
""", SHOWS(LOSS))
    rung = f"""icon = {{
	size = {{ 3 20 }}
	parentanchor = vcenter
	widgetanchor = center
	texture = "{BARS}/progressbar_center_divider.dds"
	texture_density = 2
	alpha = 0.5
}}
"""
    rungs = "".join(marker(_of_top(fx(k)), rung, f"LessThan_CFixedPoint({fx(k)}, {TOP})") for k in range(RUNG, 100, RUNG))
    # 2026-11-29 the user: what a panic would take glows red between the line and the network's end, pulsing as the
    # Market Confidence bar's panic zone (mt.PANIC_ZONE_BAR), with the panic's figures on hover instead of a caption
    pulse = mt.PANIC_ZONE_BAR.split("\n", 1)[1].replace("max = 100", "max = 1").replace(
        f"[FixedPointToFloat({sv('spec_panic_at')})]", f"[FixedPointToFloat({_of_top(NET)})]")
    assert _of_top(NET) in pulse and "max = 1\n" in pulse
    # the hover in slices, each shown while wholly inside the red, last so the markers above do not take it (mt.panic_hover)
    n, x = mt.PANIC_SLICES, lambda i: round(i * BAR_W / mt.PANIC_SLICES)
    hover = "widget = {\n\tsize = { 100% 100% }\n\ttooltip = \"SPEC_NETB_BAR_TT\"\n" + "".join(f"""	widget = {{
		position = {{ {x(i)} 0 }}
		size = {{ {x(i + 1) - x(i)} 100% }}
		visible = "[And(GreaterThanOrEqualTo_CFixedPoint({fx(i / n)}, {_of_top(KEPT)}), LessThanOrEqualTo_CFixedPoint({fx((i + 1) / n)}, {_of_top(NET)}))]"
		tooltip = "SPEC_NETB_PANIC_TT"
	}}
""" for i in range(n)) + "}\n"
    inner = (fill("progressbar_green", 1, _of_top(NET), gt(NET)) + pulse + fill("progressbar_green", 1, _of_top(KEPT), gt(KEPT))
             + risk + rungs + target + hover)
    return f"""widget = {{
	size = {{ {BAR_W} 28 }}
	parentanchor = hcenter
	tooltip = "SPEC_NETB_BAR_TT"
	widget = {{
		size = {{ {BAR_W} 22 }}
		parentanchor = vcenter
{ind(framed_bar(BAR_W, 22, inner), 2)}	}}
}}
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
                      f"past the #v [{NORMAL}|1]#! that the [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_normal$')] lends{'' if leverage.CARRY_ANY else ', under ' + loose}" if leverage.CARRY_HI and leverage.CARRY_HI_FROM < 0 else
                      f"\\n#N -{pct(leverage.CARRY_HI, 1)}#! more for each month past #v {leverage.CARRY_HI_FROM:g}#!" if leverage.CARRY_HI else "")
                   + (f"\\n#v x[{RATE}|2]#! from the Price of Credit" if leverage.CARRY_RATE else ""))
    # the price of credit's market terms, each a line while it moves the price (leverage.RATE, spec_rate_part_*)
    rate_rows = [(f"spec_rate_part_{k}", f"SPEC_NETB_RATE_{k.upper()}") for k, on in
                 (("conf", leverage.RATE["RATE_CONF"]), ("lax", leverage.RATE["RATE_LAX"]), ("panic", leverage.RATE["RATE_PANIC"]),
                  ("after", leverage.RATE["RATE_AFTER"])) if on]
    rate_words = {"conf": "[concept_spec_market_confidence]", "lax": "[concept_spec_lending_standards]", "panic": "the [concept_spec_financial_panic]",
                  "after": "the months after a [concept_spec_financial_panic]"}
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
 SPEC_NETB_STATE_GROW: "#P Growing#! to #P +[{REST}|1]%#!"
 SPEC_NETB_STATE_STILL: "#v Settled#!"
 SPEC_NETB_STATE_FADE: "#N Fading#! to #v +[{REST}|1]%#!"
 SPEC_NETB_STATE_FROZEN: "#N Frozen#!"
 SPEC_NETB_STATE_NONE: "#v None Yet#!"
 SPEC_NETB_LINE: "{by_state('SPEC_NETB_LINE')}"
 SPEC_NETB_LINE_GROW: "Grows toward #P +[{REST}|1]%#! at {months}"
 SPEC_NETB_LINE_STILL: "Settled at its target for {months}"
 SPEC_NETB_LINE_FADE: "Fades toward #v +[{REST}|1]%#! at {months}"
 SPEC_NETB_LINE_FROZEN: "It can't grow during a [concept_spec_financial_panic] or while [concept_spec_bad_debts] last"
 SPEC_NETB_LINE_NONE: "Borrow in calm years to start one"
 SPEC_EFFECT_NET_TT: "#header [concept_spec_credit_network]#!\\n$SPEC_NETB_NET$ Construction Efficiency\\n$TOOLTIP_DELIMITER$\\n$SPEC_NETB_NETWORK_V$ from the network\\n$SPEC_NETB_CARRY_V$ from {service}\\n$TOOLTIP_DELIMITER$\\n$EFFECT_LIST_BULLET$$SPEC_NETB_LINE$\\n$EFFECT_LIST_BULLET$A panic now would cost #N [{CUT}|0]%#! of it"
 SPEC_NETB_STAT_NET: "Network $SPEC_NETB_NETWORK_V$"
 SPEC_NETB_STAT_CARRY: "Debt Service $SPEC_NETB_CARRY_V$"
 SPEC_NETB_NETWORK_TT: "#header Network#!\\n$SPEC_NETB_NETWORK_V$ Construction Efficiency\\n$TOOLTIP_DELIMITER$\\nWhat our [concept_spec_credit_network] gives the builders of every state.{boom}\\n\\n$SPEC_NETB_LINE$."
 SPEC_EFFECT_CARRY_TT: "#header {service}#!\\n$SPEC_NETB_CARRY_V$ Construction Efficiency\\n$TOOLTIP_DELIMITER$\\nPaying interest on {months} ties up builders.\\n{carry_lines}"
 SPEC_NETB_REST: "#low Target#!"
 SPEC_NETB_REST_TT: "#header Target#!\\n#v +[{REST}|1]%#! Construction Efficiency\\n$TOOLTIP_DELIMITER$\\nWhere our network ends up if we keep {months}. It grows toward this in calm months, or shrinks back if it is above it."
 SPEC_NETB_PANIC_TAG: "#b Panic#!"
 SPEC_NETB_PANIC_TT: "#header If a Panic Began Now#!\\n#N -[{LOSS}|1]%#! Construction Efficiency\\n$TOOLTIP_DELIMITER$\\nA [concept_spec_financial_panic] would break #N [{CUT}|0]%#! of our network. The more [concept_spec_leverage], the bigger the share it breaks."
 SPEC_NETB_BAR_TT: "#header [concept_spec_credit_network]#!\\n$SPEC_NETB_NETWORK_V$ Construction Efficiency\\n$TOOLTIP_DELIMITER$\\nThe white line is the network's target at our current [concept_spec_leverage]. Borrow more and it moves right. Pay loans off and it moves left."
 SPEC_NETB_PRICE: "Price of Credit $SPEC_NETB_PRICE_X$"
 SPEC_NETB_PRICE_X: "[SelectLocalization(GreaterThan_CFixedPoint({RATE}, {fx(1)}), 'SPEC_NETB_PRICE_HI', SelectLocalization(LessThan_CFixedPoint({RATE}, {fx(1)}), 'SPEC_NETB_PRICE_LO', 'SPEC_NETB_PRICE_EVEN'))]"
 SPEC_NETB_PRICE_HI: "#N x[{RATE}|2]#!"
 SPEC_NETB_PRICE_LO: "#P x[{RATE}|2]#!"
 SPEC_NETB_PRICE_EVEN: "#v x[{RATE}|2]#!"
 SPEC_NETB_PRICE_TT: "#header Price of Credit#!\\n$SPEC_NETB_PRICE_X$ on our {service}\\n$TOOLTIP_DELIMITER$\\nHow costly our {service} is. It rises when the market is nervous or investors distrust our [concept_spec_exchange].\\n\\n#v x[{MKT}|2]#! from the market{calc.lines(rate_rows, lambda n: sv(n))}\\n#v x[{TRUST}|2]#! from our [concept_spec_exchange]'s [concept_spec_trust]\\n#v x[{sv('spec_rate_price')}|2]#! from our [concept_spec_credit_policy]"
 SPEC_CREDIT_DEAR: "#N Credit is getting expensive#!"
 SPEC_CREDIT_DEAR_TT: "#header Credit Is Getting Expensive#!\\n$TOOLTIP_DELIMITER$\\nOur {service} is growing faster than our [concept_spec_credit_network], so what credit gives our builders, now $SPEC_NETB_NET$, is shrinking.\\n\\nPaying loans off, or going back under what the [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_normal$')] lends, brings it down."
"""
    # each a line under the market's figure, as calc.line writes a breakdown
    out += "".join(f' {key}: "{calc.line(sv(n), "-=2", rate_words[n[len("spec_rate_part_"):]])}"\n' for n, key in rate_rows)
    return out
