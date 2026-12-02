"""Investor Interest in the vanilla goods panel (the window a good opens on click), under the taxes and tariffs.

generate.py copies the vanilla goods_panel.gui and inserts two spec_goods_interest rows before the price graph:
one for the player's own market, one for the owner's data in another market, as market_panel() does for the tab.
The block reads the good's spec_word, spec_sev, spec_risk and spec_glut from Country.MakeScope and hides while the
good has no word yet (the system has not run, or the good is not traded there).
"""
import sys

import icons

import interest_list
import levers
from market_tab import W, fx, ind, good_var, RISK

WORD = good_var("spec_word")  # 0 none, 1 Fleeing to 6 Feverish
SEV = good_var("spec_sev")    # 0 none, 1 Correction, 2 Bust, 3 Collapse
GLUT = good_var("spec_glut")


def ge(a, n):
    return f"GreaterThanOrEqualTo_CFixedPoint({a}, {fx(n)})"


def is_word(w):
    return f"EqualTo_CFixedPoint({WORD}, {fx(w)})"


HAS_DATA = f"GreaterThan_CFixedPoint({WORD}, {fx(0)})"


OWN = "ObjectsEqual(GetPlayer.GetCapital.GetMarket, Goods.GetMarket)"

# a boom that would end (spec_sev), or the one that just ended while the good recovers (spec_glut holds its severity)
ENDING = f"Or({ge(SEV, 1)}, GreaterThan_CFixedPoint({GLUT}, {fx(0)}))"
SHOWN_SEV = f"Max_CFixedPoint({SEV}, {GLUT})"
NAME_H = 28  # the interest bar's name line
COL_H = 100  # each column: its title, then its content
RISK_W, MEDAL = 80, 50  # the Crash Risk column and its medallion
SEG, GAP = 30, 8  # the interest bar's segments; the space either side of each column divider
MARGIN = 16  # the row's side margin
LEVERS_W = 35 * (3 if levers.ISSUE_ON else 2) + 10  # vanilla's set_level_bar_item width, and its background's margins


def risk_icons():
    """The Crash Risk column's medallion (icons ending_<n>): no risk, or the ending this boom would reach, faded while
    the good recovers from one that has happened."""
    out = f"""icon = {{
	visible = "[Not({ENDING})]"
	size = {{ {MEDAL} {MEDAL} }}
	parentanchor = hcenter
	texture = "{icons.path('ending_0')}"
}}
"""
    for s in (1, 2, 3):
        out += f"""icon = {{
	visible = "[And({ENDING}, EqualTo_CFixedPoint({SHOWN_SEV}, {fx(s)}))]"
	size = {{ {MEDAL} {MEDAL} }}
	parentanchor = hcenter
	texture = "{icons.path(f'ending_{s}')}"
	alpha = "[Select_float({ge(SEV, 1)}, '(float)1.0', '(float)0.6')]"
}}
"""
    return out


def block_type():
    """One row as vanilla's Consumption Taxes and Tariffs above it (goods_panel.gui:185-285), in titled columns with
    dividers: Investor Interest with the Speculation tab's goods list scale, larger (interest_list.sized: tier icon,
    name, bar and animations), Crash Risk (the ending this boom would reach and its Market Confidence cost), and in the
    player's own market the tab's Restrain and Encourage control."""
    bar, (bw, bh) = interest_list.sized(good_var, seg=SEG, bar_h=22, name_h=NAME_H, crash=40, font="fontsize_large")
    bar_x = interest_list.ICON_X + 28 + interest_list.NAME_GAP + 22 + 10
    bar_w = bw - bar_x - interest_list.ICON_X  # the title and the throughput line centre on the bar
    assert 2 * MARGIN + bw + 4 * GAP + RISK_W + LEVERS_W <= W, (bw, W)
    return f"""types spec_goods_panel {{
	type spec_goods_interest = widget {{
		size = {{ {W} {COL_H + 28} }}
		parentanchor = hcenter
		hbox = {{
			layoutpolicy_horizontal = expanding
			layoutpolicy_vertical = expanding
			margin = {{ {MARGIN} 14 }}
			background = {{
				using = entry_bg_simple
			}}
			vbox = {{
				layoutpolicy_horizontal = expanding
				spacing = 8
				widget = {{
					size = {{ {bw} 24 }}
					textbox = {{
						position = {{ {bar_x} 0 }}
						size = {{ {bar_w} 24 }}
						text = "SPEC_GP_TITLE"
						align = center|nobaseline
					}}
				}}
				widget = {{
					size = {{ {bw} {bh} }}
{ind(bar, 5)}				}}
			}}
			widget = {{
				size = {{ {GAP} 5 }}
			}}
			vertical_divider_full = {{
				blockoverride "size" {{
					size = {{ 0 {COL_H} }}
				}}
			}}
			widget = {{
				size = {{ {GAP} 5 }}
			}}
			vbox = {{
				minimumsize = {{ {RISK_W} -1 }}
				spacing = 2
				tooltip = "[SelectLocalization({ge(RISK, 0.5)}, 'SPEC_RISK_TT', 'SPEC_RISK_NONE_TT')]"
				using = tooltip_ws
				textbox = {{
					text = "SPEC_GP_RISK_TITLE"
					autoresize = yes
					align = center|nobaseline
				}}
				widget = {{
					size = {{ {RISK_W} {MEDAL} }}
{ind(risk_icons(), 5)}				}}
				textbox = {{
					size = {{ {RISK_W} 22 }}
					text = "SPEC_GP_RISK_TEXT"
					align = center|nobaseline
					using = elide_fontsize_min
				}}
				expand = {{}}
			}}
			widget = {{
				visible = "[{OWN}]"
				size = {{ {GAP} 5 }}
			}}
			vertical_divider_full = {{
				visible = "[{OWN}]"
				blockoverride "size" {{
					size = {{ 0 {COL_H} }}
				}}
			}}
			widget = {{
				visible = "[{OWN}]"
				size = {{ {GAP} 5 }}
			}}
			vbox = {{
				visible = "[{OWN}]"
				layoutpolicy_horizontal = expanding
				layoutpolicy_vertical = expanding
				spacing = 8
				textbox = {{
					text = "SPEC_GP_LEVERS"
					autoresize = yes
					align = center|nobaseline
				}}
{ind(levers.strip(), 4)}				expand = {{}}
			}}
		}}
	}}
}}
"""


# Shared Finance destination for the journal shortcut.
# ponytail: four onclicks through the one onclick = "{OPEN_TAB}" its users write
# Keep the Financial Markets entry underneath Finance for its map mode.
OPEN_TAB = ("[GetVariableSystem.Clear('spec_pick_slot')]\"\n"
            "\t\tonclick = \"[GetVariableSystem.Set('spec_finance_tab', 'booms')]\"\n"
            "\t\tonclick = \"[GetVariableSystem.Set('spec_finance', 'journal_map')]\"\n"
            "\t\tonclick = \"[GetVariableSystem.Clear('spec_finance_next')]")


def patch(gui, cuts):
    """One row before the price graph: the player's own data in their market, the owner's in others. After the price
    graph, the Investor Interest history (chart), in the player's own market only."""
    anchor = "\t\t\t\t\t### GRAPH LINE\n"
    after = "\t\t\t\t\tgoods_prestige_goods_distribution = {\n"
    for a in (anchor, after):
        if gui.count(a) != 1:
            sys.exit(f"goods_panel.gui changed, can't find: {a!r}")
    blocks = f"""					spec_goods_interest = {{
						datacontext = "[GetPlayer]"
						visible = "[And({OWN}, {HAS_DATA})]"
					}}
					spec_goods_interest = {{
						datacontext = "[Goods.GetMarket.GetOwner]"
						visible = "[And(Not({OWN}), {HAS_DATA})]"
					}}
"""
    return gui.replace(anchor, blocks + anchor).replace(after, ind(chart(cuts), 5) + after)


# -- Investor Interest history: the player's market only (recording every market was ~40% more per-good monthly work) --

HIST = 36  # months, as the Banking tab's charts (market_tab.HISTORY)
BAND, COL_W, COL_GAP = 20, 9, 1  # pixels per interest word; a column a month
FLAT, CLEAR = "gfx/interface/graph/white.dds", "gfx/interface/icons/generic_icons/transparent.dds"
GOLD, BLUE, RED = "0.80 0.62 0.28", "0.30 0.52 0.66", "0.74 0.24 0.20"  # market_tab's


def hist_var(n):
    return f"spec_sh{n}"


def history(goods, t="\t\t\t"):
    """Monthly, players only: this month's interest (spec_hype_<g>) into spec_sh1_<g>, the rest one month back."""
    def move(g, n, src):
        return (f"{t}\tif = {{ limit = {{ has_variable = {src} }} set_variable = {{ name = spec_sh{n}_{g} value = var:{src} }} }}\n"
                f"{t}\telse = {{ remove_variable = spec_sh{n}_{g} }}\n")
    body = "".join(move(g, n, f"spec_sh{n - 1}_{g}") for g in goods for n in range(HIST, 1, -1))
    body += "".join(move(g, 1, f"spec_hype_{g}") for g in goods)
    return f"{t}# the goods panel's Investor Interest history (goods_panel.chart)\n{t}if = {{\n{t}\tlimit = {{ is_player = yes }}\n{body}{t}}}\n"


def scale(cuts):
    """The chart's bands, evenly spaced by word, not by value: (low, high, colour) above Calm, then below it.
    cuts: where Doubtful, Calm, Keen, Eager and Feverish start (generate's word cuts)."""
    flee, doubt, keen, eager, fever = cuts
    up = [(1, keen, BLUE), (keen, eager, GOLD), (eager, fever, GOLD), (fever, fever * 1.5, RED)]
    down = [(doubt, 1, BLUE), (flee, doubt, GOLD), (flee / 1.5, flee, RED)]
    return up, down


def chart(cuts):
    up, down = scale(cuts)
    h, y0 = BAND * (len(up) + len(down)), BAND * len(up)
    plot_w = HIST * (COL_W + COL_GAP) - COL_GAP
    val = lambda n: f"FixedPointToFloat({good_var(hist_var(n))})"

    def bar(n, lo, hi, colour, y, above):
        # above Calm the bar's filled part rises from the band's foot; below it, the empty part hangs from its top
        tex = (FLAT, CLEAR) if above else (CLEAR, FLAT)
        return f"""progressbar = {{
	position = {{ 0 {y} }}
	size = {{ 100% {BAND} }}
	direction = vertical
	progresstexture = "{tex[0]}"
	noprogresstexture = "{tex[1]}"
	color = {{ {colour} 0.9 }}
	min = {lo:g}
	max = {hi:g}
	value = "[{val(n)}]"
}}
"""
    cols = "".join(f"""widget = {{
	position = {{ {(HIST - n) * (COL_W + COL_GAP)} 0 }}
	size = {{ {COL_W} {h} }}
	visible = "[Country.MakeScope.Var(Concatenate('{hist_var(n)}_', Goods.GetKey)).IsSet]"
	tooltip = "SPEC_SH_{n}_TT"
{ind("".join(bar(n, lo, hi, c, y0 - (i + 1) * BAND, True) for i, (lo, hi, c) in enumerate(up))
     + "".join(bar(n, lo, hi, c, y0 + i * BAND, False) for i, (lo, hi, c) in enumerate(down)), 1)}}}
""" for n in range(HIST, 0, -1))
    # a line and its word at Calm and at each word a boom's ending turns on: the peaks (Keen, Eager, Feverish) and the
    # falls (Doubtful, Fleeing)
    marks = [(0, "calm", "1 1 1 0.35")] + [(-(i + 1), w, "1 1 1 0.2") for i, w in enumerate(("keen", "eager", "feverish"))] \
        + [(i + 1, w, f"{RED} 0.7") for i, w in enumerate(("doubtful", "fleeing"))]
    lines = "".join(f"""icon = {{
	position = {{ 0 {y0 + k * BAND} }}
	size = {{ 100% 1 }}
	texture = "{FLAT}"
	color = {{ {c} }}
}}
textbox = {{
	position = {{ -58 {y0 + k * BAND - 8} }}
	size = {{ 52 16 }}
	align = right|nobaseline
	using = fontsize_small
	text = "SPEC_SH_LINE_{w.upper()}"
	tooltip = "SPEC_SH_LINE_{w.upper()}_TT"
}}
""" for k, w, c in marks)
    has = f"Country.MakeScope.Var(Concatenate('{hist_var(1)}_', Goods.GetKey)).IsSet"
    return f"""# Speculative Markets: Investor Interest history (goods_panel.chart)
v3_plotline = {{
	using = default_list_position
	margin_bottom = 5
	datacontext = "[GetPlayer]"
	visible = "[{OWN}]"
	blockoverride "size" {{
		size = {{ {plot_w} {h} }}
	}}
	blockoverride "header" {{
		text = "SPEC_SH_HEADER"
	}}
	blockoverride "multiitem" {{}}
	blockoverride "singleitem" {{}}
	blockoverride "maxvalue" {{
		raw_text = ""
	}}
	blockoverride "minvalue" {{
		raw_text = ""
	}}
	blockoverride "startdate" {{
		text = "SPEC_LHIST_OLDEST"
	}}
	blockoverride "enddate" {{
		text = "SPEC_LHIST_NOW"
	}}
	blockoverride "extra_plotlines" {{
{ind(lines + cols, 2)}	}}
	blockoverride "empty_state_visibility" {{
		visible = "[Not({has})]"
	}}
	blockoverride "everything_that_is_not_empty_state_visibility" {{
		visible = "[{has}]"
	}}
	blockoverride "empty_state_text" {{
		text = "SPEC_LHIST_EMPTY"
	}}
}}
"""


OUTLINER_SHORTAGE = """\t\t\t\ticon = {
\t\t\t\t\tsize = { 25 25 }
\t\t\t\t\tvisible = "[Goods.HasGoodsShortage]"
\t\t\t\t\ttexture = "gfx/interface/icons/generic_icons/goods_shortage.dds"
\t\t\t\t\ttooltip = "GOODS_SHORTAGE_TOOLTIP"
\t\t\t\t}
"""


def outliner(gui):
    """A pinned good in the outliner (outliner_pinnable_types.gui goods_item): after vanilla's shortage icon, the good's
    Investor Interest tier and the ending its boom would reach, in the player's own market only. Plain-key tooltips: the
    outliner is always drawn (interest_list.row's note on SelectLocalization tooltips)."""
    if gui.count(OUTLINER_SHORTAGE) != 1:
        sys.exit("outliner_pinnable_types.gui changed, can't find goods_item's shortage icon")
    tier = "".join(f"""\t\t\t\t\ticon = {{
\t\t\t\t\t\tsize = {{ 25 25 }}
\t\t\t\t\t\tvisible = "[{is_word(w)}]"
\t\t\t\t\t\ttexture = "{icons.path('interest_' + interest_list.WORDS[w])}"
\t\t\t\t\t\ttooltip = "SPEC_IL_LEVEL_{w}_TT"
\t\t\t\t\t}}
""" for w in range(1, 7))
    risk = "".join(f"""\t\t\t\t\ticon = {{
\t\t\t\t\t\tsize = {{ 25 25 }}
\t\t\t\t\t\tvisible = "[{vis}]"
\t\t\t\t\t\ttexture = "{icons.path(f'ending_{s}')}"
\t\t\t\t\t\ttooltip = "{'SPEC_RISK_NONE_TT' if s == 0 else 'SPEC_IL_RISK_DETAILS'}"
\t\t\t\t\t}}
""" for s, vis in [(0, f"Not({ENDING})")] + [(s, f"And({ENDING}, EqualTo_CFixedPoint({SHOWN_SEV}, {fx(s)}))") for s in (1, 2, 3)])
    ours = f"""\t\t\t\t# Speculative Markets: Investor Interest and the boom's ending (goods_panel.outliner)
\t\t\t\thbox = {{
\t\t\t\t\tdatacontext = "[GetPlayer]"
\t\t\t\t\tvisible = "[And({OWN}, {HAS_DATA})]"
\t\t\t\t\tspacing = 2
{tier}{risk}\t\t\t\t}}
"""
    return gui.replace(OUTLINER_SHORTAGE, OUTLINER_SHORTAGE + ours)


def chart_loc(cuts):
    flee, doubt, keen, eager, fever = cuts
    when = lambda n: "This Month" if n == 1 else "Last Month" if n == 2 else f"{n - 1} Months Ago"
    ends = {"keen": (keen, 1, "doubtful", doubt), "eager": (eager, 2, "doubtful", doubt), "feverish": (fever, 3, "fleeing", flee)}
    out = (' SPEC_SH_HEADER: "[concept_spec_investor_interest] History"\n'
           ' SPEC_SH_LINE_CALM: "#low Calm#!"\n SPEC_SH_LINE_KEEN: "#low Keen#!"\n SPEC_SH_LINE_EAGER: "#low Eager#!"\n'
           ' SPEC_SH_LINE_FEVERISH: "#low Feverish#!"\n SPEC_SH_LINE_DOUBTFUL: "#low Doubtful#!"\n SPEC_SH_LINE_FLEEING: "#low Fleeing#!"\n'
           ' SPEC_SH_LINE_CALM_TT: "Investors expect the price to hold. Columns above this line show rising interest, columns below it falling interest."\n'
           f' SPEC_SH_LINE_DOUBTFUL_TT: "A boom that peaked at Keen or Eager ends once interest falls below #v x{doubt:g}#!."\n'
           f' SPEC_SH_LINE_FLEEING_TT: "A boom that peaked at Feverish can end in a $SPEC_UNWIND_3$ once interest falls below #v x{flee:.2g}#!."\n')
    out += "".join(f' SPEC_SH_LINE_{w.upper()}_TT: "A boom that peaks above #v x{peak:g}#! can end in a $SPEC_UNWIND_{sev}$ once interest falls below '
                   f'#v x{low:.2g}#!."\n' for w, (peak, sev, _, low) in ends.items())
    out += "".join(f' SPEC_SH_{n}_TT: "#header {when(n)}#!\\n[concept_spec_investor_interest] stood at #v x[{good_var(hist_var(n))}|2]#!."\n'
                   for n in range(1, HIST + 1))
    return out


def loc():
    at = lambda n: ge(SEV, n)
    return f""" SPEC_OPEN_TAB: "Open $SPEC_FINANCE$"
 SPEC_OPEN_TAB_TT: "#header $SPEC_FINANCE$#!\\nOpens the $SPEC_FIN_TAB_BOOMS$ tab, which shows [concept_spec_market_confidence] and the [concept_spec_investor_interest] in each good"
 SPEC_GP_LEVERS: "[concept_spec_intervention]"
 SPEC_GP_TITLE: "[concept_spec_investor_interest]"
 SPEC_GP_RISK_TITLE: "[concept_spec_boom_end]"
 SPEC_GP_RISK_TEXT: "[SelectLocalization({ENDING}, 'SPEC_GP_SEV_NAME', 'SPEC_GP_RISK_NONE')]"
 SPEC_GP_RISK_NONE: "#v None#!"
 SPEC_GP_SEV_NAME: "[SelectLocalization({at(1)}, 'SPEC_GP_SEV_NOW', 'SPEC_GP_SEV_PAST')]"
 SPEC_GP_SEV_NOW: "#v $SPEC_UNWIND$#![SelectLocalization({ge(RISK, 0.5)}, 'SPEC_GP_COST', 'SPEC_GOODS_NONE')]"
 SPEC_GP_SEV_PAST: "#n [SelectLocalization({ge(GLUT, 3)}, 'SPEC_UNWIND_3', SelectLocalization({ge(GLUT, 2)}, 'SPEC_UNWIND_2', 'SPEC_UNWIND_1'))]#!"
 SPEC_GP_COST: " #N -[{RISK}|0]#!"
"""
