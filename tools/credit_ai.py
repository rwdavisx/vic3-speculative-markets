"""Credit Policy politics: the AI's lasting credit temperament, and the interest groups that care about the stance.

Temperament (var:spec_temper): -1 Cautious, 0 Balanced, 1 Bold, rolled once per AI country from its ruler, heir
and economic system, and rolled again when the ruler or the economic system changes. It shifts every confidence
threshold of the AI's stance rules. Its odds of rescuing the banks follow the economic system instead: a free-market
government leaves the banks to their fate more often, a state-led one steps in more often.
Industrialists in government want Loose credit, Intelligentsia in government want Tight; the AI leans their way."""
import tuning

IG_APPROVAL = tuning.get("CREDIT_AI_IG_APPROVAL", 2)        # vanilla's strong law stance; under the opposite stance the same modifier applies at -1
# The Bank Rate's levels (generate.RATE_CURVES). 2026-12-08 (owner: no odd fractions, the sides a tradeoff): besides
# thirds, how much of an end's change a level one, two and three steps from the Medium takes. "round" keeps a 50% or 10%
# end round at every level; "late" leaves the first step free of it, as the approval here (0, 1, 2 at IG_APPROVAL 2)
RATE_CURVES = {"round": (0.3, 0.6, 1), "late": (0, 0.5, 1)}
LATE = dict(zip((1, 2, 3), RATE_CURVES["late"]))
PREFS = tuning.get("CREDIT_AI_PREFS", {"industrialists": 1, "intelligentsia": -1})   # interest group -> preferred stance
TEMPER_SHIFT = tuning.get("TEMPER_SHIFT", 8)       # confidence points a Bold (+) or Cautious (-) AI moves its thresholds by
# the AI's credit rule (1.3.1) watches its margin: confidence over the Panic Threshold, plus AI_MARGIN_LEAN of its lean.
# From AI_MARGIN_FROM months of leverage it goes Tight under AI_MARGIN and stays so until AI_MARGIN_BACK. It goes Loose
# over AI_MARGIN_LOOSE, while it is AI_LOOSE_ROOM months or more short of its leverage limit (leverage.AI_LIMIT)
AI_MARGIN, AI_MARGIN_BACK, AI_MARGIN_LOOSE = tuning.get("AI_MARGIN", 10), tuning.get("AI_MARGIN_BACK", 16), tuning.get("AI_MARGIN_LOOSE", 15)
AI_MARGIN_FROM, AI_MARGIN_LEAN, AI_LOOSE_ROOM = tuning.get("AI_MARGIN_FROM", 4), tuning.get("AI_MARGIN_LEAN", 0.6), tuning.get("AI_LOOSE_ROOM", 0.5)
IG_SHIFT = tuning.get("IG_SHIFT", 4)           # and each preferring interest group in government
# percent a month, once the panic has more than the rescue's months left, by economic system ("other": every other)
RESCUE_BASE = tuning.get("AI_RESCUE_CHANCE", {"laissez_faire": 5, "other": 10, "interventionism": 15, "command_economy": 15})
RESCUE_SCALE = tuning.get("RESCUE_SCALE", 1.0)  # the chances moved as one (tuning.scaled)
# the economic systems in order, for the temperament's record of the one it was rolled under (generate.LOG_ECON's)
ECON = ["traditionalism", "agrarianism", "interventionism", "laissez_faire", "cooperative_ownership", "command_economy",
        "extraction_economy", "industry_banned"]
RESCUE_CHANCE = tuning.scaled(RESCUE_BASE, RESCUE_SCALE, whole=True)
NAMES = {"industrialists": "Industrialists", "intelligentsia": "Intelligentsia"}

# temperament weights: base, then additions by ruler trait, heir trait and economic system law. TEMPER_TILT moves base
# weight from Cautious to Bold (negative: the other way)
TEMPER_TILT = tuning.get("TEMPER_TILT", 0)
TEMPERS = {
    -1: (30 - TEMPER_TILT, [("ruler ?= { has_trait = cautious }", 30), ("heir ?= { has_trait = cautious }", 10),
              ("has_law_or_variant = law_type:law_traditionalism", 20),
              ("has_law_or_variant = law_type:law_agrarianism", 20)]),
    0: (40, [("has_law_or_variant = law_type:law_interventionism", 20)]),
    1: (30 + TEMPER_TILT, [("ruler ?= { has_trait = reckless }", 30), ("ruler ?= { has_trait = ambitious }", 15),
             ("heir ?= { has_trait = reckless }", 10), ("has_law_or_variant = law_type:law_laissez_faire", 20)]),
}


# 1.4.0: personas (AI_PERSONAS 1). Each AI country draws one of these once, for life: its Tight limit in months of
# leverage (times AI_PERSONA_SCALE, the AI's overall appetite for leverage) and the temperament the rest of the AI reads
# (var:spec_temper). They replace the temperament roll above (TEMPERS, by ruler, heir and economic system) and the
# temperament's leverage limits (leverage.AI_LIMIT). name: (weight, Tight limit, temperament -1/0/1)
# 2026-12-08: a Bold AI (temperament 1) that has raised the rate keeps it up until its leverage is down to this many
# months, as a player running up and getting out does (the tuner's run10 and run12 pay down to 4); 0: off
AI_EXIT_FLOOR = tuning.get("AI_EXIT_FLOOR", 0)
# 2026-12-08: an AI at its limit holds (the Medium rate lends no further) and pays down hard only once AI_OVER months
# past it; with AI_BAD_RIDE a Bold-tempered AI rides through Bad Debts instead of paying down. 0: as before
AI_OVER, AI_BAD_RIDE = tuning.get("AI_OVER", 0.0), tuning.get("AI_BAD_RIDE", 0)
_OVER_AT = "spec_ai_lev_over" if AI_OVER else "spec_ai_lev_limit"
_CRUNCH = "AND = {\n\thas_variable = spec_crunch\n\tNOT = { var:spec_temper ?= 1 }\n}" if AI_BAD_RIDE else "has_variable = spec_crunch"
_NO_CRUNCH = "OR = {\n\tNOT = { has_variable = spec_crunch }\n\tvar:spec_temper ?= 1\n}" if AI_BAD_RIDE else "NOT = { has_variable = spec_crunch }"
AI_PERSONAS = tuning.get("AI_PERSONAS", 0)
AI_PERSONA_SCALE = tuning.get("AI_PERSONA_SCALE", 1)
PERSONAS = tuning.get("AI_PERSONA_TABLE", {"Prudent": [15, 2, -1], "Steady": [25, 4, -1], "Balanced": [30, 6, 0],
                                           "Bold": [20, 10, 1], "Speculator": [10, 12, 1]})
PERSONAS = {k: tuple(v) for k, v in PERSONAS.items()}
# 2026-12-08: each persona's nerve, confidence points added to the margin its rule watches (spec_ai_margin), so a bolder
# one rides closer to the Panic Threshold before it tightens and goes cheap sooner. All 0: off, and nothing is written
AI_NERVE_PRUDENT, AI_NERVE_STEADY, AI_NERVE_BALANCED = tuning.get("AI_NERVE_PRUDENT", 0), tuning.get("AI_NERVE_STEADY", 0), tuning.get("AI_NERVE_BALANCED", 0)
AI_NERVE_BOLD, AI_NERVE_SPECULATOR = tuning.get("AI_NERVE_BOLD", 0), tuning.get("AI_NERVE_SPECULATOR", 0)
NERVE = [AI_NERVE_PRUDENT, AI_NERVE_STEADY, AI_NERVE_BALANCED, AI_NERVE_BOLD, AI_NERVE_SPECULATOR]  # PERSONAS' order
# 2026-12-08: each persona's Tight limit as a share of what its banks will lend (spec_credit_limit), so a Speculator
# borrows up to all of it and a Balanced AI most of it, as technology unlocks more (the user). 0: the table's months
AI_SHARE_PRUDENT, AI_SHARE_STEADY, AI_SHARE_BALANCED = tuning.get("AI_SHARE_PRUDENT", 0.0), tuning.get("AI_SHARE_STEADY", 0.0), tuning.get("AI_SHARE_BALANCED", 0.0)
AI_SHARE_BOLD, AI_SHARE_SPECULATOR = tuning.get("AI_SHARE_BOLD", 0.0), tuning.get("AI_SHARE_SPECULATOR", 0.0)
SHARE = [AI_SHARE_PRUDENT, AI_SHARE_STEADY, AI_SHARE_BALANCED, AI_SHARE_BOLD, AI_SHARE_SPECULATOR]

# The persona belongs to the head of state (2026-11-28). Rulers, heirs and interest group leaders carry a financial temperament for life, a
# character trait (TRAIT + the persona's number, 1 to len(PERSONAS)): rolled when the character is created, in a single
# pass over a campaign's characters the first month this version runs, and in a yearly catch-up for any the hooks
# missed. A country's var:spec_ai_persona and var:spec_temper are its ruler's, taken whenever the ruler changes
# (spec_fin_sync: on_new_ruler, the AI's monthly spec_ai_temper, the yearly pulse). Only the AI reads them.
TRAIT = "spec_financier_"
# each persona's trait name, its word in "is ... with credit", and what a government under such a ruler does (the months
# are its Tight limit, PERSONAS x AI_PERSONA_SCALE)
TRAIT_TEXT = [
    ("Prudent Financier", "Prudent", "This character distrusts borrowed money. A government they lead holds [concept_spec_leverage] near #v {m}#! months and tightens credit early."),
    ("Steady Financier", "Steady", "This character borrows with care. A government they lead lets [concept_spec_leverage] reach about #v {m}#! months before it tightens credit."),
    ("Balanced Financier", "Balanced", "This character weighs credit against its dangers. A government they lead lets [concept_spec_leverage] reach about #v {m}#! months before it tightens credit."),
    ("Bold Financier", "Bold", "This character trusts in credit. A government they lead lets [concept_spec_leverage] run to about #v {m}#! months and loosens credit readily."),
    ("Speculator", "Speculative", "This character gambles on borrowed money. A government they lead lets [concept_spec_leverage] run to #v {m}#! months, further than any other."),
]
TRAIT_NOTE = " A government led by a player is not bound by it."
# The roll's tilt by what the character already is. Each matching item adds its points to the character's lean (bold
# positive, prudent negative), "center" is added to every lean, and the sum is held to +-"max". A persona's base weight is
# then multiplied by factor ^ (lean x its place on "spread"): at one point Speculator x2, Bold x1.41, Steady /1.41,
# Prudent /2. Rebalance here; tools/tuner's simulator mirrors persona_weights() and lean().
PERSONA_TILT = {
    "factor": 2, "max": 3, "center": 0.5, "spread": [-1, -0.5, 0, 0.5, 1],
    # personality traits (and the Grifter condition): common/character_traits
    "traits": {"cautious": -1, "meticulous": -1, "reserved": -1, "honorable": -1,
               "reckless": 1, "ambitious": 1, "arrogant": 1, "romantic": 1, "grifter": 1},
    # leader ideologies, by their stance on the economic system and trade (common/ideologies/01_character_ideologies.txt)
    "ideologies": {"market_liberal": 1, "orleanist": 1, "modernizer_leader": 0.5, "bonapartist": 0.5,
                   "traditionalist": -0.5, "traditionalist_minoritarian": -0.5, "protectionist": -0.5, "legitimist": -0.5,
                   "theocrat": -1, "luddite": -1, "carlist": -1, "miguelist": -1, "despotic_utopian": -1, "shojoi": -1},
    # the character's interest group; the rest (Intelligentsia, Armed Forces, Trade Unions) do not lean
    "igs": {"industrialists": 1, "petty_bourgeoisie": 0.5, "landowners": -0.5, "devout": -1, "rural_folk": -1},
}
LEAN_STEP = 0.5  # every tilt is a multiple of this: script keeps the lean in whole steps


def lean(traits=(), ideology=None, ig=None):
    """A character's lean in points, as spec_fin_lean works it out (in steps of LEAN_STEP)."""
    t = PERSONA_TILT
    x = t["center"] + sum(t["traits"].get(n, 0) for n in traits) + t["ideologies"].get(ideology, 0) + t["igs"].get(ig, 0)
    return max(-t["max"], min(t["max"], x))


def persona_weights(x):
    """The roll's weights at a lean of x points, in tenths (whole, never 0), in PERSONAS' order."""
    t = PERSONA_TILT
    return [max(1, round(10 * w * t["factor"] ** (x * s))) for (w, *_), s in zip(PERSONAS.values(), t["spread"])]


def _lean_value():
    """spec_fin_lean, in a character's scope: the lean in steps of LEAN_STEP."""
    t = PERSONA_TILT
    steps = lambda x: round(x / LEAN_STEP)
    assert all(abs(x / LEAN_STEP - steps(x)) < 1e-9 for part in ("traits", "ideologies", "igs") for x in t[part].values()), "tilts are multiples of LEAN_STEP"
    rows = ([(f"has_trait = {n}", x) for n, x in t["traits"].items()]
            + [(f"has_ideology = ideology:ideology_{n}", x) for n, x in t["ideologies"].items()]
            + [(f"interest_group ?= {{ is_interest_group_type = ig_{n} }}", x) for n, x in t["igs"].items()])
    return (f"spec_fin_lean = {{\n\tvalue = {steps(t['center'])}\n"
            + "".join(f"\tif = {{\n\t\tlimit = {{ {test} }}\n\t\tadd = {steps(x)}\n\t}}\n" for test, x in rows)
            + f"\tmin = {-steps(t['max'])}\n\tmax = {steps(t['max'])}\n}}")


def _roll_effect():
    """spec_fin_roll, in a character's scope: its financial temperament, once, by its lean."""
    top = round(PERSONA_TILT["max"] / LEAN_STEP)
    branch = lambda n: "".join(f"\t\t\t\t{w} = {{ add_trait = {TRAIT}{i} }}\n" for i, w in enumerate(persona_weights(n * LEAN_STEP), 1))
    picks = "".join(f"\t\t{'if' if n == -top else 'else_if'} = {{\n\t\t\tlimit = {{ local_var:spec_fin_l {'<=' if n == -top else '='} {n} }}\n"
                    f"\t\t\trandom_list = {{\n{branch(n)}\t\t\t}}\n\t\t}}\n" for n in range(-top, top))
    return f"""# a character's financial temperament: one of the {TRAIT}N traits, once, for life, tilted by its traits, ideology
# and interest group (credit_ai.PERSONA_TILT)
spec_fin_roll = {{
	if = {{
		limit = {{ spec_has_fin = no }}
		set_local_variable = {{ name = spec_fin_l value = spec_fin_lean }}
{picks}		else = {{
			random_list = {{
{branch(top)}			}}
		}}
	}}
}}
"""


def _sync_effect():
    """spec_fin_sync, in a country's scope: its persona and temperament are its ruler's."""
    n = range(1, len(PERSONAS) + 1)
    balanced = [t for *_, t in PERSONAS.values()].index(0) + 1 if 0 in [t for *_, t in PERSONAS.values()] else 1
    inherit = "".join(f"\t\t\t\t{'if' if i == 1 else 'else_if'} = {{\n\t\t\t\t\tlimit = {{ owner = {{ var:spec_ai_persona = {i} }} }}\n"
                      f"\t\t\t\t\tadd_trait = {TRAIT}{i}\n\t\t\t\t}}\n" for i in n)
    # each old temperament's persona: the first in PERSONAS with it, Balanced for 0, else the one nearest the middle
    near = {t: min((i for i, (*_, pt) in zip(n, PERSONAS.values()) if pt == t), key=lambda i: abs(i - balanced), default=None)
            for t in (-1, 0, 1)}
    old = "".join(f"\t\t\t\t{'if' if j == 0 else 'else_if'} = {{\n\t\t\t\t\tlimit = {{ owner = {{ var:spec_temper = {t} }} }}\n"
                  f"\t\t\t\t\tadd_trait = {TRAIT}{i}\n\t\t\t\t}}\n" for j, (t, i) in enumerate((t, i) for t, i in near.items() if i))
    temper = "".join(f"\t\t{'if' if i == 1 else 'else_if'} = {{\n\t\t\tlimit = {{ var:spec_ai_persona = {i} }}\n"
                     f"\t\t\tset_variable = {{ name = spec_temper value = {t} }}\n\t\t}}\n" for i, (*_, t) in zip(n, PERSONAS.values()))
    return f"""# a country's persona (spec_ai_persona: its Tight limit, spec_ai_lev_limit) and temperament (spec_temper) are its
# ruler's financial temperament. Called when a ruler takes office, monthly for the AI and yearly for every country
spec_fin_sync = {{
	ruler ?= {{
		if = {{
			limit = {{ spec_has_fin = no }}
			# a save from before the trait: the persona the country drew passes to the ruler it has now
			if = {{
				limit = {{
					owner = {{
						has_variable = spec_ai_persona
						NOT = {{ has_variable = spec_fin_synced }}
					}}
				}}
{inherit}			}}
			# a 1.3.1 save, temperament only (-1, 0, 1): the persona nearest it (2026-11-28 review)
			else_if = {{
				limit = {{
					owner = {{
						has_variable = spec_temper
						NOT = {{ has_variable = spec_fin_synced }}
					}}
				}}
{old}			}}
			spec_fin_roll = yes
		}}
		save_temporary_scope_as = spec_fin_r
	}}
	if = {{
		limit = {{ NOT = {{ has_variable = spec_fin_synced }} }}
		set_variable = spec_fin_synced
		remove_variable = spec_temper_econ
		ruler ?= {{ remove_variable = spec_temper_ruler }}
	}}
	if = {{
		limit = {{
			OR = {{
				NOT = {{ has_variable = spec_temper }}
				NOT = {{ var:spec_ai_persona ?= spec_fin_ruler_persona }}
			}}
		}}
		set_variable = {{ name = spec_ai_persona value = spec_fin_ruler_persona }}
{temper}	}}
	# telemetry: how often the ruler changes (the --log build's rulers=)
	if = {{
		limit = {{
			exists = scope:spec_fin_r
			NOT = {{ var:spec_fin_ruler ?= scope:spec_fin_r }}
		}}
		if = {{
			limit = {{ has_variable = spec_fin_ruler }}
			change_variable = {{ name = spec_fin_rulers add = 1 }}
		}}
		else = {{
			set_variable = {{ name = spec_fin_rulers value = 0 }}
		}}
		set_variable = {{ name = spec_fin_ruler value = scope:spec_fin_r }}
	}}
}}

# the AI's monthly call (generate.monthly, leverage.FEVER_ROLL)
spec_ai_temper = {{
	spec_fin_sync = yes
}}

# only those who could lead a government have one (2026-11-28): the ruler, the heir and each interest group's leader.
# A general, admiral, agitator or executive rolls theirs when they take one of those places
spec_fin_roles = {{
	ruler ?= {{
		if = {{
			limit = {{ spec_has_fin = no }}
			spec_fin_roll = yes
		}}
	}}
	heir ?= {{
		if = {{
			limit = {{ spec_has_fin = no }}
			spec_fin_roll = yes
		}}
	}}
	every_interest_group = {{
		leader ?= {{
			if = {{
				limit = {{ spec_has_fin = no }}
				spec_fin_roll = yes
			}}
		}}
	}}
}}

# once a campaign, the first month this version runs: every country's ruler first (an older save's keeps the persona
# its country drew), then its heir and interest group leaders
spec_fin_first = {{
	every_country = {{
		spec_fin_sync = yes
		spec_fin_roles = yes
	}}
}}
""", balanced


def trait_files():
    """The traits, the hooks that hand them out and the room for them among a character's conditions."""
    n = range(1, len(PERSONAS) + 1)
    icon = lambda i: __import__("icons").trait_path(i)
    # a condition, as vanilla's event-only War Criminal: never drawn at random, worth nothing toward the traits a
    # character is owed (value 0), with no effects of its own. Each replaces the others
    traits = "".join(f"""{TRAIT}{i} = {{
	type = condition
	texture = "{icon(i)}"

	possible = {{
		always = no # only from spec_fin_roll and spec_fin_sync
	}}

	weight = 0
	value = 0

	replace = {{
{"".join(f"{chr(9) * 2}{TRAIT}{j}{chr(10)}" for j in n if j != i)}	}}
}}

""" for i in n)
    has = "spec_has_fin = {\n\tOR = {\n" + "".join(f"\t\thas_trait = {TRAIT}{i}\n" for i in n) + "\t}\n}\n"
    on_actions = """# the financial temperament of rulers, heirs and interest group leaders (credit_ai.py). Only on_actions lists on vanilla's on_actions, never an
# effect block, which would replace vanilla's
on_new_interest_group_leader = {
	on_actions = { spec_fin_new_leader }
}

spec_fin_new_leader = {
	effect = {
		if = {
			limit = { spec_has_fin = no }
			spec_fin_roll = yes
		}
	}
}

on_new_ruler = {
	on_actions = { spec_fin_new_ruler }
}

spec_fin_new_ruler = {
	effect = {
		spec_fin_roll = yes
		owner ?= {
			if = {
				limit = { has_variable = spec_ai_persona }
				spec_fin_sync = yes
			}
		}
	}
}

on_monthly_pulse = {
	on_actions = { spec_fin_once }
}

spec_fin_once = {
	trigger = {
		NOT = { has_global_variable = spec_fin_done }
	}
	effect = {
		set_global_variable = spec_fin_done
		spec_fin_first = yes
	}
}

# the catch-up for a character no hook saw, and the countries no monthly rule visits (a player's)
on_yearly_pulse_country = {
	on_actions = { spec_fin_yearly }
}

spec_fin_yearly = {
	effect = {
		spec_fin_roles = yes
		spec_fin_sync = yes
	}
}
"""
    # no MAX_TRAITS_CONDITION change (1.4.1): add_trait ignores that limit, and raising it gave every other character a
    # third natural condition and clashed with mods setting the same define
    return {"common/character_traits/spec_fin_traits.txt": traits,
            "common/scripted_triggers/spec_fin_triggers.txt": has,
            "common/on_actions/spec_fin_on_actions.txt": on_actions}


def trait_values():
    """Script values: the lean, the ruler's persona for its country, and the --log build's fields."""
    n = range(1, len(PERSONAS) + 1)
    balanced = _sync_effect()[1]
    return [_lean_value(),
            f"spec_fin_ruler_persona = {{\n\tvalue = {balanced}\n"
            + "".join(f"\tif = {{\n\t\tlimit = {{ ruler ?= {{ has_trait = {TRAIT}{i} }} }}\n\t\tvalue = {i}\n\t}}\n" for i in n) + "}",
            "spec_log_persona = {\n\tvalue = 0\n\tif = {\n\t\tlimit = { has_variable = spec_ai_persona }\n\t\tvalue = var:spec_ai_persona\n\t}\n}",
            "spec_log_rulers = {\n\tvalue = 0\n\tif = {\n\t\tlimit = { has_variable = spec_fin_rulers }\n\t\tvalue = var:spec_fin_rulers\n\t}\n}"]


# the --log build's SPEC line: the country's persona (0 before its first sync) and its ruler changes since the first
LOG = " persona=[THIS.ScriptValue('spec_log_persona')] rulers=[THIS.ScriptValue('spec_log_rulers')]" if AI_PERSONAS else ""


def trait_loc():
    """The traits' names and descriptions, and the Risk Appetite lines of the Finance window's tooltips."""
    if not AI_PERSONAS:
        return ""
    P = "Country.MakeScope.Var('spec_ai_persona')"
    months = [f"{lim * AI_PERSONA_SCALE:g}" for _, lim, _ in PERSONAS.values()]
    text = TRAIT_TEXT if len(TRAIT_TEXT) == len(PERSONAS) else [(f"{k} Financier", k, "") for k in PERSONAS]
    out = "".join(f' {TRAIT}{i}: "{name}"\n {TRAIT}{i}_desc: "{desc.format(m=m)}{TRAIT_NOTE}"\n SPEC_FIN_WORD_{i}: "{word}"\n'
                  for i, ((name, word, desc), m) in enumerate(zip(text, months), 1))
    pick = "".join(f"SelectLocalization(EqualTo_CFixedPoint({P}.GetValue, '(CFixedPoint){i}'), 'SPEC_FIN_WORD_{i}', " for i in range(1, len(PERSONAS)))
    word = f"[{pick}'SPEC_FIN_WORD_{len(PERSONAS)}'{')' * (len(PERSONAS) - 1)}]"
    return out + (f' SPEC_FIN_WORD: "{word}"\n'
                  # another country's row (the World tab's lists, the rivals' rows): Country is the row's
                  ' SPEC_FIN_APPETITE: "Under [Country.GetRuler.GetFullName], [Country.GetNameNoFormatting] is #v $SPEC_FIN_WORD$#! with credit"\n'
                  f' SPEC_FIN_APPETITE_LINE: "[AddLocalizationIf(And(Not(Country.IsLocalPlayer), And(Country.GetRuler.IsValid, {P}.IsSet)), \'SPEC_FIN_APPETITE_NL\')]"\n'
                  ' SPEC_FIN_APPETITE_NL: "\\n$SPEC_FIN_APPETITE$"\n'
                  # our own, on the Credit Leverage tooltip
                  ' SPEC_FIN_OURS: "[Country.GetRuler.GetFullName] is #v $SPEC_FIN_WORD$#! with credit. This guides only governments run by the AI."\n'
                  f' SPEC_FIN_OURS_LINE: "[AddLocalizationIf(And(Country.GetRuler.IsValid, {P}.IsSet), \'SPEC_FIN_OURS_NL\')]"\n'
                  ' SPEC_FIN_OURS_NL: "\\n\\n$SPEC_FIN_OURS$"\n')


def persona_limit():
    """spec_ai_lev_limit: the persona's Tight limit (var:spec_ai_persona, 1 to len(PERSONAS) in PERSONAS' order)."""
    lims = [round(lim * AI_PERSONA_SCALE, 4) for _, lim, _ in PERSONAS.values()]
    default = lims[[t for *_, t in PERSONAS.values()].index(0)] if 0 in [t for *_, t in PERSONAS.values()] else lims[0]
    # with a share: that share of spec_credit_limit, else the table's months
    one = lambda v, s: f"value = spec_credit_limit\n\t\t\tmultiply = {s:g}" if s else f"value = {v:g}"
    return (f"spec_ai_lev_limit = {{\n\tvalue = {default:g}\n\tif = {{\n\t\tlimit = {{ has_variable = spec_ai_persona }}\n"
            + "".join(f"\t\tif = {{\n\t\t\tlimit = {{ var:spec_ai_persona = {i} }}\n\t\t\t{one(v, s)}\n\t\t}}\n" for i, (v, s) in enumerate(zip(lims, SHARE), 1))
            + "\t}\n}" + (f"\nspec_ai_lev_over = {{\n\tvalue = spec_ai_lev_limit\n\tadd = {AI_OVER:g}\n}}" if AI_OVER else ""))


def _weight(base, adds):
    mods = "".join(f"\t\t\t\tif = {{\n\t\t\t\t\tlimit = {{ {t} }}\n\t\t\t\t\tadd = {n}\n\t\t\t\t}}\n" for t, n in adds)
    return f"\t\t{base} = {{\n\t\t\tmodifier = {{\n{mods}\t\t\t}}\n"


def _ig_mods(effect):
    return "".join(f"\tig:ig_{ig} ?= {{\n{effect(ig, pref)}\t}}\n" for ig, pref in PREFS.items())


def script(k):
    lean = (f"spec_ai_lean = {{\n\tvalue = 0\n\tif = {{\n\t\tlimit = {{ has_variable = spec_temper }}\n"
            f"\t\tadd = {{\n\t\t\tvalue = var:spec_temper\n\t\t\tmultiply = {TEMPER_SHIFT}\n\t\t}}\n\t}}\n"
            + "".join(f"\tif = {{\n\t\tlimit = {{ ig:ig_{ig} ?= {{ is_in_government = yes }} }}\n\t\tadd = {pref * IG_SHIFT}\n\t}}\n"
                      for ig, pref in PREFS.items()) + "}")
    # when the AI starts and stops encouraging Calm goods (levers.py): it stops from at most CONF_START - 1, above the
    # highest starting point, WARY + TEMPER_SHIFT + IG_SHIFT
    at = {"loose": tuning.get("AI_LOOSE", k["WARY"]), "unloose": k["CREDIT_FROM"]}
    clamp = {"unloose": f"\tmax = {k['CONF_START'] - 1}\n"}
    assert AI_MARGIN < AI_MARGIN_BACK, "the AI would tighten and loosen in turn"
    econ = "spec_temper_econ_now = {\n\tvalue = 0\n" + "".join(
        f"\tif = {{\n\t\tlimit = {{ has_law_or_variant = law_type:law_{law} }}\n\t\tvalue = {i + 1}\n\t}}\n" for i, law in enumerate(ECON)) + "}"
    values = [lean, econ] + [f"spec_ai_{n}_at = {{\n\tvalue = {v}\n\tadd = spec_ai_lean\n{clamp.get(n, '')}}}" for n, v in at.items()]
    nerve = "".join(f"\tif = {{\n\t\tlimit = {{ var:spec_ai_persona ?= {i} }}\n\t\tadd = {v:g}\n\t}}\n"
                    for i, v in enumerate(NERVE, 1) if v) if AI_PERSONAS else ""  # personas 1 to 5, PERSONAS' order
    values += [f"spec_ai_margin = {{\n\tvalue = spec_ai_lean\n\tmultiply = {AI_MARGIN_LEAN}\n\tadd = var:spec_conf\n\tsubtract = spec_panic_at\n{nerve}}}",
               f"spec_ai_loose_lev = {{\n\tvalue = spec_ai_lev_limit\n\tsubtract = {AI_LOOSE_ROOM}\n}}"]

    picks = "".join(_weight(base, adds) + f"\t\t\tset_variable = {{ name = spec_temper value = {t} }}\n\t\t}}\n"
                    for t, (base, adds) in TEMPERS.items())
    rescue_adds = [(f"has_law_or_variant = law_type:law_{law}", c - RESCUE_CHANCE["other"]) for law, c in RESCUE_CHANCE.items() if law != "other"]
    # random_list entries are relative weights. Keep both branches summing to
    # 100 so RESCUE_CHANCE remains a percentage for every temperament.
    skip_adds = [(trigger, -delta) for trigger, delta in rescue_adds]
    clear = lambda ig, pref: "".join(f"\t\tif = {{\n\t\t\tlimit = {{ has_modifier = spec_{s}_credit }}\n\t\t\tremove_modifier = spec_{s}_credit\n\t\t}}\n"
                                     for s in ("loose", "tight"))
    # the approval at each level of the Bank Rate: whole at its ends (n 3 or -3), half a step in, none at the Low or High
    add = lambda n, s: lambda ig, pref: (f"\t\tif = {{\n\t\t\tlimit = {{ is_in_government = yes }}\n"
                                         f"\t\t\tadd_modifier = {{ name = spec_{s}_credit multiplier = {LATE[abs(n)] * (1 if pref * n > 0 else -1):g} }}\n\t\t}}\n")
    level = lambda word, n, s: f"\t{word} = {{\n\t\tlimit = {{ spec_stance_value = {n:g} }}\n{_ig_mods(add(n, s))}\t}}\n"
    moved = [n for n in (3, 2, 1, -1, -2, -3) if LATE[abs(n)]]
    # on side n of the Steady Rate, an interest group in government without that side's modifier, or out of it with it
    stale = lambda n, s: (f"\t\t\t\tAND = {{\n\t\t\t\t\tspec_stance_value {'>' if n > 0 else '<'} {n}\n\t\t\t\t\tOR = {{\n"
                          + "".join(f"\t\t\t\t\t\tig:ig_{ig} ?= {{ is_in_government = yes NOT = {{ has_modifier = spec_{s}_credit }} }}\n"
                                    f"\t\t\t\t\t\tig:ig_{ig} ?= {{ is_in_government = no has_modifier = spec_{s}_credit }}\n" for ig in PREFS)
                          + "\t\t\t\t\t}\n\t\t\t\t}\n")
    # AI_PERSONAS: the persona is the ruler's financial temperament, a character trait (spec_fin_sync)
    temper = _roll_effect() + "\n" + _sync_effect()[0] + "\n" if AI_PERSONAS else ""
    if AI_PERSONAS:
        values += trait_values()
    effects = temper + (f"""# once per AI country, and again under a new ruler or economic system; gone when the market economy is left
spec_ai_temper = {{
	if = {{
		limit = {{
			has_variable = spec_temper
			OR = {{
				ruler ?= {{ NOT = {{ has_variable = spec_temper_ruler }} }}
				NOT = {{ var:spec_temper_econ ?= spec_temper_econ_now }}
			}}
		}}
		remove_variable = spec_temper
	}}
	if = {{
		limit = {{ NOT = {{ has_variable = spec_temper }} }}
	random_list = {{
{picks}	}}
		set_variable = {{ name = spec_temper_econ value = spec_temper_econ_now }}
		ruler ?= {{ set_variable = spec_temper_ruler }}
	}}
}}

""" if not AI_PERSONAS else "") + f"""# the AI's monthly chance to lend to the banks, by economic system
spec_ai_rescue_roll = {{
	random_list = {{
{_weight(RESCUE_CHANCE["other"], rescue_adds)}			spec_rescue = yes
		}}
{_weight(100 - RESCUE_CHANCE["other"], skip_adds)}		}}
	}}
}}

spec_remove_credit_igs = {{
{_ig_mods(clear)}}}

# from a stance change, and from spec_refresh_credit_igs when the government changes
spec_update_credit_igs = {{
	spec_remove_credit_igs = yes
{''.join(level('if' if i == 0 else 'else_if', n, 'loose' if n > 0 else 'tight') for i, n in enumerate(moved))}}}

# monthly: only when an interest group has entered or left the government since the modifiers were set
spec_refresh_credit_igs = {{
	if = {{
		limit = {{
			OR = {{
{stale(1, 'loose')}{stale(-1, 'tight')}			}}
		}}
		spec_update_credit_igs = yes
	}}
}}
"""
    return {"common/script_values/spec_credit_ai_values.txt": "\n\n".join(values) + "\n",
            "common/scripted_effects/spec_credit_ai_effects.txt": effects, **(trait_files() if AI_PERSONAS else {}),
            **__import__("credit_block").script()}  # the Credit Network bar's mark: display only, written from here


# the AI's monthly choice of Credit Policy, for generate.monthly. A Mania fever (leverage.FEVER) keeps it from tightening
_EXIT = f"""spec_lev < spec_ai_lev_limit
{_NO_CRUNCH}
OR = {{
	spec_lev < {AI_MARGIN_FROM}
	spec_ai_margin >= {AI_MARGIN_BACK}
}}""" + (f"""
OR = {{
	NOT = {{ var:spec_temper ?= 1 }}
	spec_lev <= {AI_EXIT_FLOOR}
}}""" if AI_EXIT_FLOOR else "")
_LOOSE = f"""spec_ai_margin > {AI_MARGIN_LOOSE}
spec_lev < spec_ai_loose_lev
NOT = {{ has_variable = spec_panic }}"""


def _tabs(text, n):
    return "\n".join("\t" * n + line for line in text.split("\n"))


def _choice(word, limit, to):
    return f"\t\t\t\t\t{word} = {{\n\t\t\t\t\t\tlimit = {{\n{_tabs(limit, 7)}\n\t\t\t\t\t\t}}\n\t\t\t\t\t\tset_local_variable = {{ name = spec_rate_to value = {to} }}\n\t\t\t\t\t}}\n"


# 2026-12-08, the seven levels by temperament: a Cautious or Balanced AI takes the free High as soon as its margin
# thins (_COOL), before the Maximum is needed; a Bold one rides it out. With room to borrow it goes as cheap as its
# nerve allows: the Low (Cautious, free of trust and politics), the Very Low (Balanced), the Minimum (Bold)
_COOL = f"""spec_lev >= {AI_MARGIN_FROM}
spec_ai_margin < {AI_MARGIN_BACK}
NOT = {{ var:spec_temper ?= 1 }}
NOT = {{ has_variable = spec_ai_fever }}"""

# the Bank Rate (BANK_RATE.md): the level the AI wants, then one level toward it a month, as a measured move costs
# nothing (generate's spec_set_stance); in a panic, straight there. It waits at the High until it may leave the
# Maximum's side (_EXIT), and at the Low while its leverage leaves no room to go cheaper
STANCE = (
    "\t\t\t\tif = {\n\t\t\t\t\tlimit = { has_technology_researched = central_banking }\n"
    "\t\t\t\t\tset_local_variable = { name = spec_rate_to value = 0 }\n"
    + _choice("if", f"""OR = {{
	spec_lev >= {_OVER_AT}
{_tabs(_CRUNCH, 1)}
	AND = {{
		spec_lev >= {AI_MARGIN_FROM}
		spec_ai_margin < {AI_MARGIN}
	}}
}}
NOT = {{ has_variable = spec_ai_fever }}""", -3)
    + _choice("else_if", f"""spec_stance_value < 0
NOT = {{
	AND = {{
{_tabs(_EXIT, 2)}
	}}
}}""", -1)
    + _choice("else_if", _COOL, -1)
    + _choice("else_if", _LOOSE + "\nvar:spec_temper ?= 1", 3)
    + _choice("else_if", _LOOSE + "\nvar:spec_temper ?= -1", 1)
    + _choice("else_if", _LOOSE, 2)
    + _choice("else_if", f"""spec_stance_value > 0
spec_ai_margin > {AI_MARGIN_LOOSE}
spec_lev < spec_ai_lev_limit
NOT = {{ has_variable = spec_panic }}""", 1)
    + "\t\t\t\t\tif = {\n\t\t\t\t\t\tlimit = { NOT = { has_variable = spec_panic } }\n"
      "\t\t\t\t\t\tset_local_variable = { name = spec_rate_to value = { value = local_var:spec_rate_to "
      "min = { value = spec_stance_value subtract = 1 } max = { value = spec_stance_value add = 1 } } }\n\t\t\t\t\t}\n"
      "\t\t\t\t\tif = {\n\t\t\t\t\t\tlimit = { NOT = { local_var:spec_rate_to = spec_stance_value } }\n"
      "\t\t\t\t\t\tset_variable = { name = spec_stance value = local_var:spec_rate_to }\n\t\t\t\t\t\tspec_set_stance = yes\n\t\t\t\t\t}\n"
      "\t\t\t\t}\n")


def ig_lines(stance):
    """Tooltip lines for a stance's button, as vanilla's modifier lines: the icon, the value (red where it hurts), then
    whom it moves, like "-10% Attraction of Interest Groups In Government"."""
    n = {"loose": 3, "cheap": 2, "easy": 1, "dear": -1, "steep": -2, "tight": -3}[stance]
    yes = [ig for ig, p in PREFS.items() if p * n > 0]
    no = [ig for ig, p in PREFS.items() if p * n < 0]
    by = f"{IG_APPROVAL * LATE[abs(n)]:g}"
    if by == "0":
        return ""
    row = lambda ig, v: f"@{ig}! {v}#! #yellow [concept_approval] for the {NAMES[ig]} [concept_in_government]#!"
    return "\\n".join([row(ig, f"#P +{by}") for ig in yes] + [row(ig, f"#N -{by}") for ig in no])


if __name__ == "__main__":
    k = {"MANIA": 80, "MANIA_RESET": 65, "WARY": 40, "CREDIT_FROM": 60, "CONF_START": 55}
    out = script(k)
    fx = out["common/scripted_effects/spec_credit_ai_effects.txt"]
    assert fx.count("{") == fx.count("}"), "unbalanced effects"
    v = out["common/script_values/spec_credit_ai_values.txt"]
    assert "\tmax = 54\n" in v and "spec_ai_margin = {" in v
    assert STANCE.count("{") == STANCE.count("}") and "{{" not in STANCE, "unbalanced STANCE"
    assert k["WARY"] + TEMPER_SHIFT + IG_SHIFT < k["CONF_START"] - 1, "the highest loosen point must stay below the unloose cap"
    assert "ig:ig_intelligentsia ?= { is_in_government = no has_modifier = spec_tight_credit }" in fx
    assert "spec_tight_credit multiplier = -1" in fx and "spec_loose_credit multiplier = -0.5" in fx
    assert ig_lines("loose").startswith("@industrialists! #P +") and "#N -" in ig_lines("loose") and "Intelligentsia" in ig_lines("loose")
    print(fx)
