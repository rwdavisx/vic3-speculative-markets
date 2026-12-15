"""Companies and Financial Districts.

Vanilla gives script no way to change a company's prosperity: no effect sets it, companies take no modifiers, and no
modifier type targets it. Prosperity's target rises with the productivity of the company's buildings against the world
average, so the closest lever is throughput. Investor interest in a good (var:spec_word_<g>) sets the throughput of the
buildings making it in every country, INTEREST_THROUGHPUT: a building modifier per good and tier, spec_investor_<g>_<tier>,
on each such building (building_throughput_add, as vanilla's event modifiers on buildings, agitators_4_modifiers.txt:765),
so it shows in the building's panel and not in the country's list. Each month a country's buildings of those types swap
theirs only where the tier changed or the building is new; Calm has none. Older saves' country modifiers,
spec_investor_<g> with var:spec_tier_<g>, are removed on the first update. When a boom ends, and the country has a company whose building types make the good, that industry's buildings
lose some more: a Correction a quarter of COMPANY_BUST for 3 months, a Bust half for 6, a Collapse all of it for a year.
Corporate Charters and Corporate Management each strengthen that glut. A panic cuts country_company_throughput_bonus_add,
the bonus every company adds to its own buildings. These add to the interventions' own throughput (levers.KINDS).
ponytail: the throughput reaches every building of the type in the country, not only company ones; script cannot tell
a company's buildings apart.

The company buildings' profits are what their headquarters earn, so these modifiers reach the HQ too. Headquarters and
Financial Districts make no goods (vanilla production_methods/14_companies.txt, 11_private_infrastructure.txt:454-505),
and the game does not create a throughput modifier type for them (docs/modifiers.log lists both only as potential types).

Financial Districts: Speculative Mania raises the Standard of Living of their employees and a panic lowers it, through
the building group modifier, which this file defines as vanilla defines building_group_bg_manor_houses_aristocrats_
standard_of_living_add (modifier_type_definitions/01_building_modifier_types.txt:239), for the same potential type.
Their investment already moves with the bands (generate.BAND_INVEST).

generate.py writes script(sells, upgrades), runs crash(g, sev) where a good's boom ends, adds band(t) to each confidence
band modifier and PANIC to the panic modifier, and calls spec_update_companies monthly and on shut down."""
import functools
import re

import icons
import tuning
import mod_sources
# PROVINCIAL_LIGHT (generate.py): the clear branch is an effect of its own, for a market going light
LIGHT = bool(tuning.get("PROVINCIAL_LIGHT", 0) and tuning.get("EXCHANGE_ON", 1))

# interest word (1 Fleeing to 6 Feverish) -> throughput of the good's buildings, in percent
INTEREST_THROUGHPUT = tuning.get("INTEREST_THROUGHPUT", {1: -10, 2: -5, 3: 0, 4: 2, 5: 4, 6: 6})  # 3/5/8 stacked to +23% with the boom and Blue Chips
COMPANY_BUST = tuning.get("COMPANY_BUST", -0.1)      # after a good's boom collapses, for BUST_DAYS
# blue chips (design_companies.md): a company at BLUE_PROSPER+ for BLUE_MONTHS months running earns the status; below it
# for BLUE_LOSE months running loses it, and the count starts again. Counted on the company (companies keep variables:
# runs/sweep_company_vars_probe_r1). Each one adds BLUE_BONUS to Home of Great Companies' Company Strength (centres.py)
BLUE_PROSPER = tuning.get("BLUE_PROSPER", 70)
BLUE_MONTHS = tuning.get("BLUE_MONTHS", 12)  # beta.12: was 24; only 3-5 in the world by 1846 (runs/20261116_104250_calib_b_1846)
BLUE_LOSE = tuning.get("BLUE_LOSE", 3)
BLUE_BONUS = tuning.get("BLUE_BONUS", 2)
# beta.12 (bluechips.py): the loop also counts them (local spec_bc_cnt), flags a new one (spec_bc_new) and a first month
# below the mark (spec_bc_wobble) for the events, skips the low months while propped up (spec_bc_propped), and drops a
# fragile one (spec_bc_fragile, from issuing shares) at its first low month; bluechips.after_update acts on the flags
BLUE_UPDATE = f"""		set_local_variable = {{ name = spec_nx_bc value = spec_nx_blue }}
		set_local_variable = {{ name = spec_bc_cnt value = 0 }}
		every_company = {{
			remove_variable = spec_bc_new
			remove_variable = spec_bc_wobble
			if = {{
				limit = {{ has_variable = spec_bc_propped spec_bc_propped_active = 0 }}
				remove_variable = spec_bc_propped
			}}
			if = {{
				limit = {{ has_variable = spec_bc_fragile spec_bc_fragile_active = 0 }}
				remove_variable = spec_bc_fragile
			}}
			if = {{
				limit = {{ prosperity >= {BLUE_PROSPER:g} }}
				remove_variable = spec_bc_low
				if = {{
					limit = {{ NOT = {{ has_variable = spec_blue_chip }} }}
					if = {{
						limit = {{ NOT = {{ has_variable = spec_bc_months }} }}
						set_variable = {{ name = spec_bc_months value = 0 }}
					}}
					change_variable = {{ name = spec_bc_months add = local_var:spec_nx_bc }}
					if = {{
						limit = {{ var:spec_bc_months >= {BLUE_MONTHS:g} }}
						set_variable = spec_blue_chip
						remove_variable = spec_bc_months
						set_variable = {{ name = spec_bc_new days = 60 }}
						set_local_variable = {{ name = spec_bc_gained value = 1 }}
					}}
				}}
			}}
			else = {{
				remove_variable = spec_bc_months
				if = {{
					limit = {{
						has_variable = spec_blue_chip
						NOT = {{ has_variable = spec_bc_propped }}
					}}
					if = {{
						limit = {{ NOT = {{ has_variable = spec_bc_low }} }}
						set_variable = {{ name = spec_bc_low value = 0 }}
					}}
					change_variable = {{ name = spec_bc_low add = 1 }}
					if = {{
						limit = {{
							OR = {{
								var:spec_bc_low >= {BLUE_LOSE:g}
								has_variable = spec_bc_fragile
							}}
						}}
						remove_variable = spec_blue_chip
						remove_variable = spec_bc_low
						remove_variable = spec_bc_wobble
						if = {{
							limit = {{ NOT = {{ has_local_variable = spec_bc_fell }} }}
							set_local_variable = {{ name = spec_bc_fell value = 0 }}
						}}
						change_local_variable = {{ name = spec_bc_fell add = 1 }}
					}}
					else_if = {{
						limit = {{ var:spec_bc_low = 1 }}
						set_variable = {{ name = spec_bc_wobble days = 60 }}
						set_local_variable = {{ name = spec_bc_wobbled value = 1 }}
					}}
				}}
			}}
			if = {{
				limit = {{ has_variable = spec_blue_chip }}
				change_local_variable = {{ name = spec_bc_cnt add = 1 }}
			}}
		}}
{__import__("bluechips").after_update()}"""
# a closed market keeps no blue chips: the count starts again when it reopens
BLUE_CLEAR = ("\t\tevery_company = {\n\t\t\tremove_variable = spec_blue_chip\n\t\t\tremove_variable = spec_bc_months\n"
              "\t\t\tremove_variable = spec_bc_low\n\t\t\tremove_variable = spec_bc_fragile\n\t\t\tremove_variable = spec_bc_propped\n\t\t}\n"
              "\t\tremove_variable = spec_bc_n\n\t\tif = {\n\t\t\tlimit = { has_modifier = spec_bc_index }\n\t\t\tremove_modifier = spec_bc_index\n\t\t}\n")
BUST_DAYS = tuning.get("COMPANIES_BUST_DAYS", 365)
# severity of the boom's end (generate.UNWINDS) -> share of COMPANY_BUST, days
UNWIND = {3: (1, BUST_DAYS), 2: (0.5, 180), 1: (0.25, 90)}
TIE_TECHS = ("corporate_charters", "corporate_management")
TIE_PER_TECH = tuning.get("COMPANIES_TIE_PER_TECH", 0.25)      # each tech multiplies both by this much more
PANIC_COMPANY = tuning.get("COMPANIES_PANIC_COMPANY", -0.05)    # company throughput bonus in a panic; vanilla's base is +0.1, a rescue halves this
# the game logs these as unknown modifier types: resource buildings with no throughput modifier
NO_THROUGHPUT = {"logging_camp", "oil_rig", "banana_plantation"}
TP_VIA_GROUP = {"logging_camp", "oil_rig"}  # levers.GROUPS: their goods' levers and terms reached them through a group modifier
COMPANY_DIR = "common/company_types"
FD_SOL = "building_group_bg_financial_districts_standard_of_living_add"
FD_MANIA, FD_PANIC = tuning.get("COMPANIES_FD_MANIA", 3), tuning.get("COMPANIES_FD_PANIC", -2)   # Standard of Living of Financial District employees; a rescue halves the panic's
# by confidence band (2026-11-21: Shaken -3, Wary -1, Buoyant +1, Mania +3); a panic's FD_PANIC adds to Shaken's
FD_BANDS = {"panic": -3, "wary": -1, "buoyant": 1, "mania": FD_MANIA}

PANIC = f"\tcountry_company_throughput_bonus_add = {PANIC_COMPANY:g}\n\t{FD_SOL} = {FD_PANIC:g}\n"


def band(t):
    return f"\t{FD_SOL} = {FD_BANDS[t]:g}\n" if t in FD_BANDS else ""


def band_tip(t):
    return f"\\n${FD_SOL}$ #{'P' if FD_BANDS[t] > 0 else 'N'} {FD_BANDS[t]:+g}#!" if t in FD_BANDS else ""


@functools.cache
def _companies(game):
    """company type -> its building types, from vanilla."""
    out = {}
    for f in mod_sources.files(game, COMPANY_DIR):
        for m in re.finditer(r"^(\w+)\s*=\s*\{(.*?)^\}", f.read_text(encoding="utf-8-sig"), re.M | re.S):
            bt = re.search(r"\n\tbuilding_types\s*=\s*\{([^}]*)\}", m.group(2))
            if bt:
                out[m.group(1)] = bt.group(1).split()
    return out


def _industry(sells, upgrades):
    """good -> the buildings making it."""
    out = {}
    for m in sells.values():
        for b, g in m.items():
            if b not in NO_THROUGHPUT:
                out.setdefault(g, []).append(b)
    for b, ups in upgrades.items():
        for g, _ in ups:
            if b not in NO_THROUGHPUT:
                out.setdefault(g, []).append(b)
    return out


# for the Companies section (company_section.py): global variable BT_SLOT.format(n) + building type key -> the n-th good
# its buildings make, the main good first; the GUI has no way from a building type to its goods.
# ponytail: set once under BT_MAP; bump its number when the mapping changes (a dropped slot would stay set)
BT_MAP = "spec_bt_map_1"
if mod_sources.MR:
    BT_MAP = "spec_bt_map_morgenroete_1"  # populate extra building mappings in existing saves too
if mod_sources.TR:
    BT_MAP = "spec_bt_map_techres_1"
BT_SLOT = "spec_bt_g{}_"
BT_SLOTS = 3  # the most goods one building type makes (automotive industry)


def building_goods(sells, upgrades):
    """building -> the goods with a throughput modifier on it, main good first."""
    out = {b: [g] for m in sells.values() for b, g in m.items() if b not in NO_THROUGHPUT}
    for b, ups in upgrades.items():
        if b in out:
            out[b] += [g for g, _ in ups]
    return out


_GOODS = {}     # good -> trigger: the country has a company making it
_INDUSTRY = {}  # good -> its buildings, for loc()
_BP = {}  # building type -> its goods' throughput modifiers (bp_script), for loc()
LEGACY = "spec_company_boom_{}"  # older saves' boom modifier per good: kept empty, removed on the first update
SWEEP = tuning.get("COMPANIES_SWEEP", 3)  # months between building passes when no tier changed, for buildings built since
ON = "spec_investor_on"  # a country whose buildings carry interest modifiers, so shutting down clears them once
# a local variable: var:spec_conf when spec_update_companies recorded the goods' totals (spec_bp_record), so the monthly
# pulse's spec_update_levers, later in the same pulse, can skip spec_bp_refresh when nothing those totals read has
# changed since (levers.py). Their inputs: spec_term_<g> (with the market's sell orders and prices and var:spec_mv_total),
# spec_conf, spec_encourage_<g>, spec_restrain_<g>, spec_bust_<g>. Between the two calls the pulse writes only spec_conf
# (compared against this) and the AI's levers (levers.bp_dirty removes this); a write of the others there would need
# bp_dirty too. A local variable, so it is gone after the pulse: no other caller sees it (2026-11-26, monthly cost)
CLEAN = "spec_bp_clean"
LEGACY_DONE = "spec_legacy_done"  # set once older saves' empty modifiers are gone
TIER_WORDS = {1: "fleeing", 2: "doubtful", 3: "calm", 4: "keen", 5: "eager", 6: "feverish"}


def _gate(game, buildings):
    types = sorted(c for c, bts in _companies(game).items() if any(f"building_{b}" in bts for b in buildings))
    return "any_company = { OR = { " + " ".join(f"is_company_type = company_type:{c}" for c in types) + " } }" if types else ""


def crash(g, sev=3):
    """Lines run where the boom in g ends with severity sev. A Collapse replaces the glut modifier; a milder end
    leaves one already running alone."""
    gate = _GOODS.get(g)
    if not gate:
        return ""
    # a timed variable, its tie: the good's buildings take it with the good's other throughput (spec_bp_<g>), so the
    # country's modifier list stays short (2026-11-24, it was a country modifier per good)
    m = f"spec_bust_{g}"
    if sev == 3:
        head = f"\t\t\t\tif = {{\n\t\t\t\t\tlimit = {{ {gate} }}\n"
    else:
        head = f"\t\t\t\tif = {{\n\t\t\t\t\tlimit = {{\n\t\t\t\t\t\t{gate}\n\t\t\t\t\t\tNOT = {{ has_variable = {m} }}\n\t\t\t\t\t}}\n"
    tie = "spec_company_tie" if sev == 3 else f"spec_company_tie_{sev}"
    return (head + f"\t\t\t\t\tset_variable = {{\n\t\t\t\t\t\tname = {m}\n\t\t\t\t\t\tvalue = {tie}\n\t\t\t\t\t\tdays = {UNWIND[sev][1]}\n"
            f"\t\t\t\t\t}}\n\t\t\t\t}}\n")


def _bp_types(sells, upgrades):
    """building type -> the goods whose terms, levers and crashes its buildings take (levers.industry's pairs)."""
    out = {}
    pairs = [(b, g) for m in sells.values() for b, g in m.items()] + [(b, g) for b, ups in upgrades.items() for g, _ in ups]
    for b, g in pairs:
        if (b not in NO_THROUGHPUT or b in TP_VIA_GROUP) and g not in out.get(b, []):
            out.setdefault(b, []).append(g)
    return out


def term_zero(g):
    """The test without which investor_sentiment's spec_term_effect_<g> is 0 for certain: its side (spec_term_side_<g>)
    is 0 unless var:spec_term_<g> exists, and the effect is the side times its factors, so spec_term_tp_<g> is then 0
    and spec_sentiment_factor_<g> 1, and a reader may skip working them out (2026-11-26, monthly cost: the chain
    evaluates the side four times). Checked against investor_sentiment's text, so a change there fails the build."""
    import investor_sentiment
    side, *_, effect, tp, factor = investor_sentiment.values(g)
    on = f"has_variable = spec_term_{g} "
    assert re.fullmatch(rf"spec_term_side_{g} = \{{ value = 0 if = \{{ limit = \{{ {on}[^{{}}]*\}} value = -?1 \}} "
                        rf"else_if = \{{ limit = \{{ {on}[^{{}}]*\}} value = -?1 \}} \}}", side), side
    assert re.fullmatch(rf"spec_term_effect_{g} = \{{ value = spec_term_side_{g}( multiply = [^\s{{}}]+)+ \}}", effect), effect
    assert re.fullmatch(rf"spec_term_tp_{g} = \{{ value = spec_term_effect_{g} multiply = [^\s{{}}]+ \}}", tp), tp
    assert factor == f"spec_sentiment_factor_{g} = {{ value = spec_term_effect_{g} add = 1 min = 0 }}", factor
    return f"has_variable = spec_term_{g}"


def bp_script(bp, icon):
    """A good's throughput from its investor term, its lever and a recent company crash, summed into whole points
    (spec_bp_<g>; spec_bpn_<g> without the crash, for TP_VIA_GROUP types, which never took it) and put on the buildings
    making it as one modifier, in place of a country modifier for each (2026-11-24: the country panel's list was
    flooded). Re-applied to a good's buildings when its total changes; the interest pass's sweep adds new buildings."""
    import levers  # levers imports this module
    goods = sorted({g for gs in bp.values() for g in gs})
    lever = levers.LEVER_THROUGHPUT * 100
    # spec_bp_<g> and spec_bpn_<g> from spec_bpr_<g> (src): one text for the script values and for spec_bp_values,
    # which works spec_bpr_<g> out once for both
    bp_ops = lambda g, src: (f"\tvalue = {src}\n" + (f"\tif = {{\n\t\tlimit = {{ has_variable = spec_bust_{g} }}\n\t\tadd = {{\n\t\t\tvalue = var:spec_bust_{g}\n"
                                                    f"\t\t\tmultiply = {COMPANY_BUST * 100:g}\n\t\t}}\n\t}}\n" if g in _GOODS else "") + "\tround = yes\n")
    bpn_ops = lambda src: f"\tvalue = {src}\n\tround = yes\n"
    inline = lambda ops: " ".join(ops.split())
    values = []
    for g in goods:
        # no term: spec_term_tp_<g> is 0 (term_zero), as is 0 x 100
        values.append(f"spec_bpr_{g} = {{\n\tvalue = 0\n\tif = {{\n\t\tlimit = {{ {term_zero(g)} }}\n\t\tvalue = spec_term_tp_{g}\n\t\tmultiply = 100\n\t}}\n"
                      f"\tif = {{\n\t\tlimit = {{ has_variable = spec_encourage_{g} }}\n\t\tadd = {lever:g}\n\t}}\n"
                      f"\tif = {{\n\t\tlimit = {{ has_variable = spec_restrain_{g} }}\n\t\tsubtract = {lever:g}\n\t}}\n}}\n"
                      f"spec_bpn_{g} = {{\n{bpn_ops(f'spec_bpr_{g}')}}}\n"
                      f"spec_bp_{g} = {{\n{bp_ops(g, f'spec_bpr_{g}')}}}\n")
    mods = "".join(f"spec_bp_{k}_{g} = {{\n\ticon = {icon(i)}\n\tbuilding_throughput_add = {s * 0.01:g}\n}}\n"
                   for g in goods for k, s, i in (("up", 1, "modifier_coins_positive"), ("down", -1, "modifier_coins_negative")))
    local = lambda b, g: f"spec_bp{'w' if b in TP_VIA_GROUP else 'v'}_{g}"
    rm = lambda m, t: f"{t}if = {{ limit = {{ has_modifier = {m} }} remove_modifier = {m} }}\n"

    def apply(b, g, t):
        """In a building of type b: good g's modifier at its owner's total (a local variable spec_bp_values set)."""
        L = local(b, g)
        return (rm(f"spec_bp_up_{g}", t) + rm(f"spec_bp_down_{g}", t)
                + f"{t}if = {{ limit = {{ local_var:{L} > 0 }} add_modifier = {{ name = spec_bp_up_{g} multiplier = local_var:{L} }} }}\n"
                f"{t}else_if = {{ limit = {{ local_var:{L} < 0 }} add_modifier = {{ name = spec_bp_down_{g} multiplier = {{ value = local_var:{L} multiply = -1 }} }} }}\n")
    effects = ("# country scope: each good's total, and whether it differs from the one last applied\nspec_bp_values = {\n"
               + "".join(f"\tset_local_variable = {{ name = spec_bpr_now value = spec_bpr_{g} }}\n"
                         f"\tset_local_variable = {{ name = spec_bpv_{g} value = {{ {inline(bp_ops(g, 'local_var:spec_bpr_now'))} }} }}\n"
                         f"\tset_local_variable = {{ name = spec_bpw_{g} value = {{ {inline(bpn_ops('local_var:spec_bpr_now'))} }} }}\n"
                         f"\tset_local_variable = {{ name = spec_bpt_{g} value = 0 }}\n"
                         f"\tif = {{\n\t\tlimit = {{\n\t\t\tOR = {{\n\t\t\t\tNOT = {{ has_variable = spec_bpa_{g} }}\n"
                         f"\t\t\t\tNOT = {{ var:spec_bpa_{g} = local_var:spec_bpv_{g} }}\n\t\t\t\tNOT = {{ var:spec_bpna_{g} = local_var:spec_bpw_{g} }}\n"
                         f"\t\t\t}}\n\t\t}}\n\t\tset_local_variable = {{ name = spec_bpt_{g} value = 1 }}\n\t}}\n" for g in goods)
               + "}\n\n# the totals as applied\nspec_bp_record = {\n"
               + "".join(f"\tset_variable = {{ name = spec_bpa_{g} value = local_var:spec_bpv_{g} }}\n"
                         f"\tset_variable = {{ name = spec_bpna_{g} value = local_var:spec_bpw_{g} }}\n" for g in goods)
               + "}\n\n# the goods whose total changed: their building types in each state (one building per type and state)\n"
               "spec_bp_direct = {\n"
               + "".join(f"\tif = {{\n\t\tlimit = {{ OR = {{ " + " ".join(f"local_var:spec_bpt_{g} = 1" for g in gs)
                         + f" }} }}\n\t\tevery_scope_state = {{\n\t\t\tb:building_{b} ?= {{\n"
                         + "".join(f"\t\t\t\tif = {{\n\t\t\t\t\tlimit = {{ local_var:spec_bpt_{g} = 1 }}\n" + apply(b, g, "\t\t\t\t\t") + "\t\t\t\t}\n" for g in gs)
                         + "\t\t\t}\n\t\t}\n\t}\n" for b, gs in sorted(bp.items()))
               + "}\n\n# from a lever's flip: the totals now\nspec_bp_refresh = {\n\tspec_bp_values = yes\n\tspec_bp_direct = yes\n\tspec_bp_record = yes\n}\n")
    # older saves' country modifiers, emptied below (and in levers.py, investor_sentiment.py): gone once
    legacy = [f"spec_term_{k}_{g}" for g in goods for k in ("up", "down")] + [f"spec_lever_{k}_{g}" for g in goods for k in ("restrain", "encourage")]
    legacy += [f"spec_company_bust_{g}" for g in sorted(_GOODS)]
    once = ("\t\tif = {\n\t\t\tlimit = { NOT = { has_variable = spec_bp_moved } }\n" + "".join(rm(m, "\t\t\t") for m in legacy)
            + "\t\t\tset_variable = spec_bp_moved\n\t\t}\n")
    clear = "".join(rm(f"spec_bp_{k}_{g}", "\t\t\t\t") for g in goods for k in ("up", "down"))
    forget = "".join(f"\t\tremove_variable = spec_bpa_{g}\n\t\tremove_variable = spec_bpna_{g}\n" for g in goods) + "\t\tremove_variable = spec_bp_moved\n"
    return {"values": "\n".join(values), "mods": mods, "effects": effects, "apply": apply, "once": once, "clear": clear, "forget": forget}


def script(game, sells, upgrades, icon):
    """{mod path: text}; icon(name) gives a vanilla timed modifier icon path."""
    industry = _industry(sells, upgrades)
    _GOODS.clear()
    _GOODS.update({g: gate for g, bs in industry.items() if (gate := _gate(game, bs))})
    _INDUSTRY.clear()
    _INDUSTRY.update(industry)
    rm = lambda m, t: f"{t}if = {{\n{t}\tlimit = {{ has_modifier = {m} }}\n{t}\tremove_modifier = {m}\n{t}}}\n"
    mods, update, clear, legacy_update = [], [], [], []
    for g in sorted(_GOODS):
        bust = f"spec_company_bust_{g}"  # older saves' country modifier, now empty (bp_script)
        mods.append(f"{bust} = {{\n\ticon = {icon('modifier_gear_negative')}\n}}\n")
        mods.append(f"{LEGACY.format(g)} = {{\n\ticon = {icon('modifier_gear_positive')}\n}}\n")
        clear.append(rm(bust, "\t\t"))
    tiers = [(k, p) for k, p in INTEREST_THROUGHPUT.items() if p]
    bm = lambda g, k: f"spec_investor_{g}_{k}"
    makers = {}  # building type -> the goods it makes
    for g in sorted(industry):
        for b in industry[g]:
            makers.setdefault(b, []).append(g)
        m, t = f"spec_investor_{g}", f"spec_tier_{g}"
        # older saves' country modifier, now empty: removed with its tier variable on the first update
        mods.append(f"{m} = {{\n\ticon = {icons.path('interest_calm')}\n}}\n")
        mods += [f"{bm(g, k)} = {{\n\ticon = {icons.path('interest_' + TIER_WORDS[k])}\n\tbuilding_throughput_add = {p / 100:g}\n}}\n"
                 for k, p in tiers]
        legacy = rm(LEGACY.format(g), "\t\t\t") if g in _GOODS else ""
        # ponytail: the old var:spec_tier_<g> is no longer named (the game logs a never-set variable it sees removed);
        # older saves keep it, unused. The empty modifiers go once, on the first update (LEGACY_DONE)
        old = rm(m, "\t\t\t") + legacy
        legacy_update.append(old)
        clear.append(old.replace("\t\t\t", "\t\t"))

    def apply(g, tab):
        """In a building's scope: the modifier for its owner's tier in g, the others gone; none at Calm."""
        out = "".join(f"{tab}if = {{\n{tab}\tlimit = {{\n{tab}\t\towner = {{ var:spec_word_{g} = {k} }}\n"
                      f"{tab}\t\tNOT = {{ has_modifier = {bm(g, k)} }}\n{tab}\t}}\n"
                      + "".join(rm(bm(g, u), tab + "\t") for u, _ in tiers if u != k)
                      + f"{tab}\tadd_modifier = {{ name = {bm(g, k)} }}\n{tab}}}\n" for k, _ in tiers)
        still = " ".join(f"var:spec_word_{g} = {k}" for k, _ in tiers)
        return out + (f"{tab}if = {{\n{tab}\tlimit = {{ owner = {{ NOR = {{ {still} }} }} }}\n"
                      + "".join(rm(bm(g, u), tab + "\t") for u, _ in tiers) + f"{tab}}}\n")

    bp = _bp_types(sells, upgrades)
    _BP.clear()
    _BP.update(bp)
    BP = bp_script(bp, icon)
    mods.append(BP["mods"])
    types = sorted(set(makers) | set(bp))
    is_type = "\t\t\tlimit = { OR = { " + " ".join(f"is_building_type = building_{b}" for b in types) + " } }\n"

    def bp_sweep(b, g, t):
        """The full sweep: a changed total re-applied; otherwise only a building without the modifier gets it (new)."""
        L = f"local_var:spec_bp{'w' if b in TP_VIA_GROUP else 'v'}_{g}"
        return (f"{t}if = {{\n{t}\tlimit = {{ local_var:spec_bpt_{g} = 1 }}\n" + BP["apply"](b, g, t + "\t") + f"{t}}}\n"
                f"{t}else_if = {{\n{t}\tlimit = {{\n{t}\t\tNOT = {{ {L} = 0 }}\n"
                f"{t}\t\tNOR = {{ has_modifier = spec_bp_up_{g} has_modifier = spec_bp_down_{g} }}\n{t}\t}}\n"
                + BP["apply"](b, g, t + "\t") + f"{t}}}\n")
    # the building pass runs on the first update, when a tier differs from the one last applied (var:spec_ia_<g>), and
    # every SWEEP months for buildings built since; otherwise a country's buildings are not visited. Outside a sweep it
    # touches only the goods whose tier changed (local_var:spec_iat_<g> = 1). The type chain is the only type check: an
    # OR of every type in front of it tested each building's type twice
    goods = sorted(industry)
    # a good added since the save (electricity in 0.9) has no spec_ia_<g> yet: that counts as changed, unread
    changed = " ".join(f"NOT = {{ has_variable = spec_ia_{g} }} NOT = {{ var:spec_ia_{g} = var:spec_word_{g} }}" for g in goods)
    sweep = (f"\t\tset_local_variable = {{ name = spec_ia_all value = 0 }}\n\t\tif = {{\n\t\t\tlimit = {{\n\t\t\t\tOR = {{\n"
             f"\t\t\t\t\tNOT = {{ has_variable = {ON} }}\n\t\t\t\t\tvar:spec_ia_n >= {SWEEP}\n\t\t\t\t}}\n\t\t\t}}\n"
             "\t\t\tset_local_variable = { name = spec_ia_all value = 1 }\n\t\t}\n")
    todo = "".join(f"\t\t\tset_local_variable = {{ name = spec_iat_{g} value = local_var:spec_ia_all }}\n"
                   f"\t\t\tif = {{\n\t\t\t\tlimit = {{\n\t\t\t\t\tlocal_var:spec_ia_all = 0\n"
                   f"\t\t\t\t\tOR = {{\n\t\t\t\t\t\tNOT = {{ has_variable = spec_ia_{g} }}\n\t\t\t\t\t\tNOT = {{ var:spec_ia_{g} = var:spec_word_{g} }}\n\t\t\t\t\t}}\n\t\t\t\t}}\n"
                   f"\t\t\t\tset_local_variable = {{ name = spec_iat_{g} value = 1 }}\n\t\t\t}}\n" for g in goods)
    only = lambda g: (f"\t\t\t\t\tif = {{\n\t\t\t\t\t\tlimit = {{ local_var:spec_iat_{g} = 1 }}\n"
                      + apply(g, "\t\t\t\t\t\t") + "\t\t\t\t\t}\n")
    passes = "".join(f"\t\t\t\t{'if' if i == 0 else 'else_if'} = {{\n\t\t\t\t\tlimit = {{ is_building_type = building_{b} }}\n"
                     + "".join(only(g) for g in makers.get(b, [])) + "".join(bp_sweep(b, g, "\t\t\t\t\t") for g in bp.get(b, []))
                     + "\t\t\t\t}\n" for i, b in enumerate(types))
    # a differential pass (most months: a few goods changed) looks up each changed good's building types in each state
    # (one building per type and state) instead of testing every building against the whole type chain
    direct = "".join(f"\t\t\t\tif = {{\n\t\t\t\t\tlimit = {{ OR = {{ "
                     + " ".join(f"local_var:spec_iat_{g} = 1" for g in makers[b])
                     + f" }} }}\n\t\t\t\t\tevery_scope_state = {{\n\t\t\t\t\t\tb:building_{b} ?= {{\n"
                     + "".join(only(g) for g in makers[b])  # ponytail: inner blocks keep the chain's indent
                     + "\t\t\t\t\t\t}\n\t\t\t\t\t}\n\t\t\t\t}\n" for b in sorted(makers))
    update.append(f"\t\tif = {{\n\t\t\tlimit = {{ NOT = {{ has_variable = {LEGACY_DONE} }} }}\n{''.join(legacy_update)}"
                  f"\t\t\tset_variable = {LEGACY_DONE}\n\t\t}}\n")
    update.append(f"\t\tif = {{\n\t\t\tlimit = {{ NOT = {{ has_variable = spec_ia_n }} }}\n\t\t\tset_variable = {{ name = spec_ia_n value = 0 }}\n\t\t}}\n"
                  "\t\tchange_variable = { name = spec_ia_n add = 1 }\n" + sweep
                  + f"\t\tif = {{\n\t\t\tlimit = {{\n\t\t\t\tOR = {{\n\t\t\t\t\tNOT = {{ has_variable = {ON} }}\n"
                  f"\t\t\t\t\tvar:spec_ia_n >= {SWEEP}\n\t\t\t\t\t{changed}\n\t\t\t\t}}\n\t\t\t}}\n"
                  f"\t\t\tset_variable = {{ name = {ON} value = 1 }}\n"
                  # Differential passes visit only changed goods. Resetting the sweep clock on those passes lets
                  # frequent changes in one good starve new/conquered buildings of every other good indefinitely.
                  "\t\t\tif = {\n\t\t\t\tlimit = { local_var:spec_ia_all = 1 }\n"
                  "\t\t\t\tset_variable = { name = spec_ia_n value = 0 }\n\t\t\t}\n" + todo
                  + "".join(f"\t\t\tset_variable = {{ name = spec_ia_{g} value = var:spec_word_{g} }}\n" for g in goods)
                  + "\t\t\tif = {\n\t\t\t\tlimit = { local_var:spec_ia_all = 1 }\n\t\t\t\tevery_scope_building = {\n" + passes
                  + "\t\t\t\t}\n\t\t\t}\n\t\t\telse = {\n" + direct + "\t\t\t}\n\t\t}\n"
                  # the goods' throughput (bp_script): a full sweep applied every total; otherwise the changed ones now
                  "\t\tif = {\n\t\t\tlimit = { local_var:spec_ia_all = 0 }\n\t\t\tspec_bp_direct = yes\n\t\t}\n\t\tspec_bp_record = yes\n"
                  f"\t\tset_local_variable = {{ name = {CLEAN} value = var:spec_conf }}  # the totals as of this confidence (CLEAN)\n")
    update.insert(1, BP["once"] + "\t\tspec_bp_values = yes\n")
    clear.append(f"\t\tif = {{\n\t\t\tlimit = {{ has_variable = {ON} }}\n\t\t\tremove_variable = {ON}\n\t\t\tremove_variable = spec_ia_n\n"
                 + "".join(f"\t\t\tremove_variable = spec_ia_{g}\n" for g in goods)
                 + "\t\t\tevery_scope_building = {\n\t" + is_type
                 + "".join(rm(bm(g, k), "\t\t\t\t") for g in goods for k, _ in tiers) + BP["clear"] + "\t\t\t}\n\t\t}\n" + BP["forget"])
    bg = building_goods(sells, upgrades)
    assert max(map(len, bg.values())) <= BT_SLOTS
    # the map is read only by the tab's GUI, which the game does not count: one script read keeps it from logging every
    # slot as set but never used, each time scripts load
    bt_read = ("\tif = {\n\t\tlimit = {\n\t\t\talways = no\n"
               + "".join(f"\t\t\texists = global_var:{BT_SLOT.format(i + 1)}building_{b}\n"
                         for b, gs in sorted(bg.items()) for i, _ in enumerate(gs)) + "\t\t}\n\t}\n")
    bt_map = bt_read + (f"\tif = {{\n\t\tlimit = {{ NOT = {{ has_global_variable = {BT_MAP} }} }}\n"
              f"\t\tset_global_variable = {{ name = {BT_MAP} value = 1 }}\n"
              + "".join(f"\t\tset_global_variable = {{ name = {BT_SLOT.format(i + 1)}building_{b} value = g:{g} }}\n"
                        for b, gs in sorted(bg.items()) for i, g in enumerate(gs)) + "\t}\n")
    tie ="".join(f"\tif = {{\n\t\tlimit = {{ has_technology_researched = {t} }}\n\t\tadd = {TIE_PER_TECH:g}\n\t}}\n" for t in TIE_TECHS)
    return {
        "common/static_modifiers/spec_company_modifiers.txt":
            "# a good's buildings by investor interest in it, added with the tier's percent as the multiplier; for a while\n"
            "# after its boom ends, added with spec_company_tie; and the old boom modifiers, kept empty for older saves\n"
            + "\n".join(mods),
        # sorts after spec_values.txt, whose spec_term_tp_<g> these read
        "common/script_values/spec_values_throughput.txt": BP["values"],
        "common/script_values/spec_company_values.txt": f"spec_company_tie = {{\n\tvalue = 1\n{tie}}}\n" + "".join(
            f"spec_company_tie_{sev} = {{\n\tvalue = spec_company_tie\n\tmultiply = {share:g}\n}}\n"
            for sev, (share, _) in UNWIND.items() if sev != 3),
        "common/scripted_effects/spec_company_effects.txt":
            "# monthly, after the interest words are set: each good's interest modifier, changed only when its tier did;\n"
            "# on shut down: every modifier here goes; once: the goods of each building type, for the tab\n"
            f"spec_update_companies = {{\n{bt_map}\tif = {{\n\t\tlimit = {{ has_variable = spec_conf }}\n{''.join(update)}{BLUE_UPDATE}\t}}\n"
            + (f"\telse = {{\n{''.join(clear)}{BLUE_CLEAR}\t}}\n}}\n\n" if not LIGHT else
             # PROVINCIAL_LIGHT: the clear branch is an effect of its own, so a market going light can drop the modifiers
             f"\telse = {{\n\t\tspec_clear_companies = yes\n\t}}\n}}\n\nspec_clear_companies = {{\n{''.join(clear)}{BLUE_CLEAR}}}\n\n") + BP["effects"],
        # as vanilla's building_group_bg_service_standard_of_living_add (01_building_modifier_types.txt:497)
        "common/modifier_type_definitions/spec_modifier_types.txt":
            f"{FD_SOL} = {{\n\tdecimals = 1\n\tcolor = good\n\tgame_data = {{\n\t\tai_value = 0\n\t}}\n}}\n",
    }


def loc():
    companies = "[Concept('concept_company','$concept_companies$')]"
    names = "".join(f' {LEGACY.format(g)}: "${g}$ Boom"\n spec_company_bust_{g}: "${g}$ Recovering"\n'
                    f' spec_company_bust_{g}_desc: "The ${g}$ boom is over, and there are now more works than buyers need. Until it recovers, buildings making ${g}$ lose [concept_throughput] and the {companies} that own them earn less."\n'
                    for g in sorted(_GOODS))
    desc = lambda g: f"Buildings making ${g}$ gain [concept_throughput] while [concept_spec_investor_interest] in it is high, and lose it while interest is low."
    names += "".join(f' spec_investor_{g}{k}: "Investor Interest in ${g}$"\n spec_investor_{g}{k}_desc: "{desc(g)}"\n'
                     for g in sorted(_INDUSTRY) for k in [""] + [f"_{t}" for t, p in INTEREST_THROUGHPUT.items() if p])
    bp_desc = (lambda g: f"Buildings making ${g}$ gain or lose [concept_throughput] while investors favor or shun it, while the state "
               f"encourages or restrains it, and for a while after its boom ends.")
    names += "".join(f' spec_bp_{k}_{g}: "${g}$ Markets"\n spec_bp_{k}_{g}_desc: "{bp_desc(g)}"\n'
                     for g in sorted({g for gs in _BP.values() for g in gs}) for k in ("up", "down"))
    # worded as vanilla's building_group_bg_service_standard_of_living_add (modifiers_l_english.yml:1609)
    return names + (f' {FD_SOL}: "Financial District Employee [concept_sol]"\n'
                    f' {FD_SOL}_desc: "A bonus or penalty to the [concept_sol] of employees in Financial Districts"\n')


if __name__ == "__main__":
    from game_path import GAME as game
    out = script(game, {"x": {"steel_mill": "steel", "glassworks": "glass"}}, {"steel_mill": [("tanks", "t")]}, str)
    mods, fx = out["common/static_modifiers/spec_company_modifiers.txt"], out["common/scripted_effects/spec_company_effects.txt"]
    assert "spec_investor_steel_1 = {" in mods and "building_throughput_add = -0.1\n" in mods and "spec_investor_steel_3" not in mods
    assert "spec_investor_steel = {\n\ticon" in mods and "building_steel_mill_throughput_add" not in mods.split("spec_investor_steel = {")[1][:120]
    assert "spec_company_boom_steel = {\n\ticon = modifier_gear_positive\n}" in mods  # legacy, empty
    assert f"NOT = {{ has_variable = {LEGACY_DONE} }}" in fx and "remove_modifier = spec_company_boom_steel" in fx and "spec_tier_steel" not in fx
    assert "owner = { var:spec_word_steel = 1 }\n\t\t\t\t\t\t\t\tNOT = { has_modifier = spec_investor_steel_1 }" in fx
    assert "limit = { local_var:spec_iat_steel = 1 }" in fx and fx.count("OR = { is_building_type") == 1  # the clear pass only
    assert fx.index("set_local_variable = { name = spec_iat_glass value = local_var:spec_ia_all }") < fx.index("set_variable = { name = spec_ia_glass value")
    assert "var:spec_ia_n >= 3" in fx and "NOT = { var:spec_ia_steel = var:spec_word_steel }" in fx
    # A full pass remains due every SWEEP months even when another good changes tier every month.
    assert "limit = { local_var:spec_ia_all = 1 }\n\t\t\t\tset_variable = { name = spec_ia_n value = 0 }" in fx
    assert fx.count("set_variable = { name = spec_ia_n value = 0 }") == 2  # initialization and full-pass reset
    assert "add_modifier = { name = spec_investor_steel_6 }" in fx and "var:spec_word_steel = 3 " not in fx  # Calm has none
    assert "is_building_type = building_steel_mill" in fx and f"has_variable = {ON}" in fx
    assert "set_global_variable = { name = spec_bt_g1_building_steel_mill value = g:steel }" in fx
    assert "spec_bt_g2_building_steel_mill value = g:tanks" in fx and "spec_bt_g1_building_glassworks value = g:glass" in fx
    assert building_goods({"x": {"oil_rig": "oil"}}, {}) == {}
    assert fx.count("{") == fx.count("}")
    assert "spec_investor_glass_6:" in loc() and "spec_investor_glass:" in loc() and "spec_company_boom_steel_desc" not in loc()
    assert "name = spec_bust_steel" in crash("steel") and "days = " in crash("steel", 1) and crash("nothing") == ""
    assert "add_modifier = { name = spec_bp_up_steel multiplier = local_var:spec_bpv_steel }" in fx
    # CLEAN is set right after the record, inside the update branch (var:spec_conf exists), before the blue chips'
    # confidence fall (spec_story_conf), which the levers' comparison then sees
    upd = fx.split("spec_update_companies = {")[1].split("\n\telse = {")[0]
    assert upd.count(f"name = {CLEAN} ") == 1 and fx.count(CLEAN) == 1 and "limit = { has_variable = spec_conf }" in upd
    at = upd.index(CLEAN)
    assert upd.index("\t\tspec_bp_record = yes\n") < at and ("spec_story_conf" not in upd or at < upd.index("spec_story_conf"))
    assert "spec_bp_up_steel = {\n\ticon = modifier_coins_positive\n\tbuilding_throughput_add = 0.01\n}" in mods
    assert "value = spec_company_tie_1" in crash("steel", 1) and "NOT = { has_variable = spec_bust_steel" in crash("steel", 2)
    assert "spec_company_tie_2 = {\n\tvalue = spec_company_tie\n\tmultiply = 0.5" in out["common/script_values/spec_company_values.txt"]
    assert "building_oil_rig" not in out["common/static_modifiers/spec_company_modifiers.txt"]
    assert FD_SOL in out["common/modifier_type_definitions/spec_modifier_types.txt"] and FD_SOL in PANIC
    assert band("mania").strip() == f"{FD_SOL} = {FD_MANIA}" and band("steady") == "" and "#N -3#!" in band_tip("panic")
    print("ok")
