"""Rolling, price-led investor preferences. The old interest rankings still supply the story events."""
import tuning


MONTHS = tuning.get("INVESTOR_SENTIMENT_MONTHS", 12)
QUALIFY = tuning.get("INVESTOR_SENTIMENT_QUALIFY", 6)
MATURE = tuning.get("INVESTOR_SENTIMENT_MATURE", 9)
PREMIUM = tuning.get("INVESTOR_SENTIMENT_PREMIUM", 0.10)
SHARE = tuning.get("INVESTOR_SENTIMENT_SHARE", 0.01)
BONUS = tuning.get("INVESTOR_SENTIMENT_BONUS", 0.10)  # the base Investor Interest effect of a term (was a flat 0.12); the factors below scale it
# the effect's factors (2026-11-21), each a line in the good's tooltip, none capped:
GAP_FULL = tuning.get("INVESTOR_SENTIMENT_GAP_FULL", 0.20)      # price this far past base price gives the base effect; 10% half, 40% double
FADE_FROM = tuning.get("INVESTOR_SENTIMENT_FADE_FROM", 6)        # full strength until this many months are left, then it tapers to the term's end
EFFECT_TILT = tuning.get("INVESTOR_SENTIMENT_EFFECT_TILT", 0.25)   # Market Confidence: at 100 a Favored effect is x1.25 and a Shunned one x0.75, at 0 the reverse
SHARE_REF = tuning.get("INVESTOR_SENTIMENT_SHARE_REF", 0.02)     # a good with this share of market supply by value gets x1; each further 2% adds SHARE_WEIGHT
SHARE_WEIGHT = tuning.get("INVESTOR_SENTIMENT_SHARE_WEIGHT", 0.25)
TP_SHARE = tuning.get("INVESTOR_SENTIMENT_TP_SHARE", 0.5)       # the good's producers get this share of the effect as throughput
PASS_WEIGHT = tuning.get("INVESTOR_SENTIMENT_PASS_WEIGHT", 4)
# ponytail: no cap on terms; each running term, Favored or Shunned, adds this many no-pick tickets to both draws
PASS_PER_TERM = tuning.get("INVESTOR_SENTIMENT_PASS_PER_TERM", 4)
# Market Confidence tilts the draws: at 100 the Favored no-pick weight is x(1 - TILT) and the Shunned x(1 + TILT); at 0 the reverse
TILT = tuning.get("INVESTOR_SENTIMENT_TILT", 0.5)
CONF_MID = tuning.get("INVESTOR_SENTIMENT_CONF_MID", 50)
SIDES = (("fav", 1), ("shun", -1))
LISTS = [f"spec_{kind}_goods" for kind, _ in SIDES]  # the running terms, rebuilt monthly, for the journal and Finance


def slots():
    return [f"spec_{kind}_n" for kind, _ in SIDES]


def state_vars(goods):
    return slots() + [f"spec_{v}_{g}" for g in goods for v in ("term", "case")]


def effects(goods, mv=lambda g: f"spec_mv_{g}", dev=lambda g: f"spec_dev_{g}"):
    """mv(g), dev(g): the good's spec_mv_<g> and spec_dev_<g>, or the locals spec_monthly keeps them in (it runs
    spec_sentiment_monthly, and nothing else does)."""
    # Signed remaining months and consecutive observations. A running term earns no new evidence.
    term, case = "spec_term_$G$", "spec_case_$G$"
    side_blocks = []
    for kind, sign in SIDES:
        op = ">" if sign == 1 else "<"
        below_limit = "<" if sign == 1 else ">"
        variable = f"var:{case}"
        side_blocks.append(f"""spec_watch_{kind} = {{
    if = {{ limit = {{ NOT = {{ AND = {{ has_variable = {case} {variable} {op} 0 }} }} }} set_variable = {{ name = {case} value = 0 }} }}
    if = {{ limit = {{ {variable} {below_limit} {sign * MATURE} }} change_variable = {{ name = {case} add = {sign} }} }}
    if = {{ limit = {{ {variable} {op}= {sign * QUALIFY} }} set_local_variable = {{ name = spec_offer_{kind} value = yes }} }}
}}
""")
        side_blocks.append(f"""spec_list_{kind} = {{
    add_to_variable_list = {{ name = spec_{kind}_goods target = g:$G$ }}
    change_variable = {{ name = spec_{kind}_n add = 1 }}
    change_local_variable = {{ name = spec_sentiment_active add = 1 }}
}}
""")
    clock = f"""spec_sentiment_observe = {{
    if = {{ limit = {{ has_variable = {term} }}
        if = {{ limit = {{ var:{term} > 0 }} change_variable = {{ name = {term} subtract = 1 }} }}
        else = {{ change_variable = {{ name = {term} add = 1 }} }}
        if = {{ limit = {{ var:{term} = 0 }} remove_variable = {term} }}
    }}
    if = {{ limit = {{ has_variable = {term} var:{term} > 0 }} spec_list_fav = {{ G = $G$ }} }}
    else_if = {{ limit = {{ has_variable = {term} var:{term} < 0 }} spec_list_shun = {{ G = $G$ }} }}
    else_if = {{ limit = {{ $TURNOVER$ > 0 $PRICE$ >= {PREMIUM} }}
        spec_watch_fav = {{ G = $G$ }}
    }}
    else_if = {{ limit = {{ $TURNOVER$ > 0 $PRICE$ <= -{PREMIUM} }}
        spec_watch_shun = {{ G = $G$ }}
    }}
    else_if = {{ limit = {{ has_variable = {case} }} remove_variable = {case} }}
}}
"""
    pulse = ["spec_sentiment_monthly = {",
             f"    set_local_variable = {{ name = spec_sentiment_min value = {{ value = var:spec_mv_total multiply = {SHARE} min = 0.001 }} }}"]
    pulse += ["    set_local_variable = { name = spec_sentiment_active value = 0 }"]
    pulse += [f"    set_variable = {{ name = {slot} value = 0 }}" for slot in slots()] + [f"    clear_variable_list = {l}" for l in LISTS]
    pulse += [f"    spec_sentiment_observe = {{ G = {g} TURNOVER = {mv(g)} PRICE = {dev(g)} }}" for g in goods]
    for kind, sign in SIDES:
        op = ">=" if sign == 1 else "<="
        pulse += [f"    if = {{ limit = {{ has_local_variable = spec_offer_{kind} }}",
                  f"        set_local_variable = {{ name = spec_sentiment_pass value = {{ value = local_var:spec_sentiment_active multiply = {PASS_PER_TERM} add = {PASS_WEIGHT}",
                  f"            if = {{ limit = {{ has_variable = spec_conf }} multiply = {{ value = var:spec_conf subtract = {CONF_MID} divide = {CONF_MID} multiply = {-sign * TILT:g} add = 1 }} }} }} }}",
                  "        random_list = {",
                  "            0 = { modifier = { add = local_var:spec_sentiment_pass } }"]
        for g in goods:
            # A longer case and an established share of supply each add one ticket.
            for months, extra in ((QUALIFY, ""), (MATURE, ""), (QUALIFY, f" {mv(g)} >= local_var:spec_sentiment_min")):
                pulse.append(f"            1 = {{ trigger = {{ has_variable = spec_case_{g} var:spec_case_{g} {op} {sign * months}{extra} }} "
                             f"spec_grant_{kind} = {{ G = {g} }} }}")
        pulse += ["        }", "    }"]
        side_blocks.append(f"""spec_grant_{kind} = {{
    set_variable = {{ name = {term} value = {sign * MONTHS} }}
    remove_variable = {case}
    spec_list_{kind} = {{ G = $G$ }}
}}
""")
    return "\n".join(side_blocks) + clock + "\n".join(pulse + ["}", ""])


FACTORS = ("gap", "fade", "conf", "share")


def side_limit(g, sign, mv):
    """The test for the term's side being sign (+1 Favored, -1 Shunned), with mv the good's spec_mv_<g>."""
    return f"has_variable = spec_term_{g} {mv} > 0 var:spec_term_{g} {'>' if sign > 0 else '<'} 0"


def _factors(g, side, dev, supply):
    """The bodies of the effect's four factors, from the side, the good's spec_dev_<g> and its share of supply (a
    value's steps). One text for the script values and factor_inline."""
    return {"gap": f"value = {dev} multiply = {side} divide = {GAP_FULL} min = 0",
            "fade": f"value = 0 if = {{ limit = {{ has_variable = spec_term_{g} }} value = var:spec_term_{g} multiply = {side} divide = {FADE_FROM} max = 1 }}",
            "conf": f"value = 1 if = {{ limit = {{ has_variable = spec_conf }} value = var:spec_conf subtract = 50 divide = 50 "
                    f"multiply = {EFFECT_TILT} multiply = {side} add = 1 }}",
            "share": f"value = {supply} divide = {SHARE_REF} subtract = 1 multiply = {SHARE_WEIGHT} add = 1"}


def _effect(side, factors):
    return f"value = {side} multiply = {BONUS} " + " ".join(f"multiply = {factors[f]}" for f in FACTORS)


def factor_inline(g, sign, mv, dev):
    """spec_sentiment_factor_<g> as a value's steps, where side_limit(g, sign, mv) holds: the side is the number sign,
    and the share of supply is mv over var:spec_mv_total (spec_term_supply_<g>'s test, var:spec_mv_total > 0, holds:
    spec_mv_total sums every good's trade value, so it is at least mv, which is above 0). mv and dev: the good's spec_mv_<g>
    and spec_dev_<g>, read at the top of their blocks only. The same steps as the script values, so the same number
    (2026-11-26, monthly cost: the script values work the side out four times, and spec_mv_<g> with each)."""
    side = f"{sign:d}"
    factors = {k: f"{{ {v} }}" for k, v in _factors(g, side, dev, f"{mv} divide = var:spec_mv_total").items()}
    return f"{_effect(side, factors)} add = 1 min = 0"


def values(good):
    """The term's effect on a good: side (+1 Favored, -1 Shunned, 0 none) x BONUS x the four factors, and its throughput."""
    g = good
    side = f"spec_term_side_{g}"
    body = _factors(g, side, f"spec_dev_{g}", f"spec_term_supply_{g}")
    return [
        f"spec_term_side_{g} = {{ value = 0 if = {{ limit = {{ {side_limit(g, 1, f'spec_mv_{g}')} }} value = 1 }} "
        f"else_if = {{ limit = {{ {side_limit(g, -1, f'spec_mv_{g}')} }} value = -1 }} }}",
        # how far the price has run its way, past base price; a price back on the wrong side gives nothing
        f"spec_term_gap_{g} = {{ {body['gap']} }}",
        f"spec_term_fade_{g} = {{ {body['fade']} }}",
        f"spec_term_conf_{g} = {{ {body['conf']} }}",
        # The Finance tooltip can be opened before this market's first survey.
        f"spec_term_supply_{g} = {{ value = 0 if = {{ limit = {{ has_variable = spec_mv_total var:spec_mv_total > 0 }} "
        f"value = spec_mv_{g} divide = var:spec_mv_total }} }}",
        f"spec_term_share_{g} = {{ {body['share']} }}",
        f"spec_term_effect_{g} = {{ {_effect(side, {f: f'spec_term_{f}_{g}' for f in FACTORS})} }}",
        f"spec_term_tp_{g} = {{ value = spec_term_effect_{g} multiply = {TP_SHARE} }}",
        # Investor Interest is multiplied by 1 + the effect; a huge Shunned effect empties it, no lower
        f"spec_sentiment_factor_{g} = {{ value = spec_term_effect_{g} add = 1 min = 0 }}",
    ]


def effect_np(np, side, months, dev, conf, share):
    """The same effect for the tuner (tools/tuner/engine.py): arrays of side, signed months, price premium,
    confidence (per country, broadcast) and share of supply."""
    gap = np.maximum(dev * side / GAP_FULL, 0)
    fade = np.minimum(np.abs(months) / FADE_FROM, 1)
    tilt = 1 + (conf - 50) / 50 * EFFECT_TILT * side
    weight = 1 + (share / SHARE_REF - 1) * SHARE_WEIGHT
    return side * BONUS * gap * fade * tilt * weight


def modifiers(made, icon_up, icon_down):
    """Older saves' country modifiers, now empty: the term's throughput (spec_term_tp_<g>) is in the good's building
    modifier (companies.bp_script, 2026-11-24)."""
    return "".join(f"spec_term_{k}_{g} = {{\n\ticon = {icon}\n}}\n\n"
                   for g in sorted(made) for k, icon in (("up", icon_up), ("down", icon_down)))
