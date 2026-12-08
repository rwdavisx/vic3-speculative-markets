"""Leverage: the risk and the reward of riding a boom, both measured by outstanding credit.

Leverage is credit owed in months of investment pool income (spec_lev). It only climbs while confidence stays high
for years, because credit runs off at CREDIT_RUNOFF a month. Income here is the better of this month's and a running
average of about a year (spec_lev_income): one month's income can fall 96% and half return within the year, and on one
month alone most severe crunches hit countries with safe debts (tests lev4 to lev7), not ones that rode too hot.
Reward: buildings run LEV_REWARD better per month of leverage, up to LEV_REWARD_MAX months. A cash loan alone can't
pay: most large countries' pools hold more than they can spend, and whatever is lent is repaid.
Risk: past LEV_SAFE months, stress climbs to 1 at LEV_RUIN. Stress lifts the confidence a panic starts at by up to
LEV_PANIC_SPAN, so a boom's ordinary fall sets one off, and a panic with stress leaves a credit crunch of stress
x LEV_CRUNCH_MAX points (8 months: about 22): each is LEV_CRUNCH_THROUGHPUT of throughput and LEV_CRUNCH_INVEST of investment. They
bite in at LEV_CRUNCH_RAMP a month, then fade at LEV_CRUNCH_FADE a month (LEV_CRUNCH_FADE_TIGHT under Tight credit), so the worst
crunch lasts under seven years and a small one within two. Banks lend less the more there is, nothing past
LEV_BAD_STOP x spec_lax_badstop, a bank rescue does not clear it, and the panic takes the share of what is owed that Lending Standards call back (35% to 65%), by clawback or by default.
A country that loses LEV_LAND_LOST or more of its people in a month has lost land, to a peace deal or a split: nothing
else moves population that fast. It keeps its debt, and real leverage still drives panics, lending and the AI's stance.
But the loans it had then (spec_lev_old) are measured against the income it had then (spec_lev_ref) for the crunch and
the reward, or it takes the worst crunch for land it lost, not for risk it took, and a bigger bonus for being poorer.
The crunch's relief fades to nothing over LEV_RELIEF_MONTHS. New loans get none, and the old balance only shrinks.

LEV_ON = 0 builds the system without any of this, for comparing against it."""
import credit_ai
import cycle
import tuning

ON = tuning.get("LEV_ON", 1)
SAFE, RUIN = tuning.get("LEV_SAFE", 3), tuning.get("LEV_RUIN", 12)
DANGER = tuning.get("LEVERAGE_DANGER", 8)  # the Leverage row turns Dangerous here: a crash from about 6.4 months is Severe, 15 points or more (22 at 8)
PANIC_SPAN = tuning.get("LEV_PANIC_SPAN", 40)
REWARD, REWARD_MAX = tuning.get("LEV_REWARD", 0.02), tuning.get("LEV_REWARD_MAX", 12)
# the smooth reward: set either full value and the bonus follows leverage in tenths of a month up to LEV_RUIN, where it gives
# TP_FULL of throughput and INV_FULL of the investing classes' pool efficiency (the same modifier Bad Debts cut), shaped by
# CURVE: (months / RUIN) ** CURVE, 1 straight, 0.5 front-loaded. Script has no power, so the curve is straight between
# REWARD_NODES (twelfths of RUIN), and the tuner reads the same nodes. Both unset: the whole-month bonus above, unchanged
TP_FULL, INV_FULL = tuning.get("LEV_REWARD_TP_FULL", 0), tuning.get("LEV_REWARD_INV_FULL", 0)
CURVE = tuning.get("LEV_REWARD_CURVE", 1)
SMOOTH = bool(ON and (TP_FULL or INV_FULL))
# the tapered reward: set LEV_REWARD_TAPER and the released bonus runs in tenths of a month, REWARD a month up to REWARD_MAX,
# then TAPER a month more up to RUIN (0: the released bonus, smooth). Unset (TAPER_KEY -1 for the tuner): whole months
TAPER = tuning.get("LEV_REWARD_TAPER", None)
TAPERED = bool(ON and TAPER is not None and not SMOOTH)
TAPER_KEY = TAPER if TAPERED else -1
HELD_MAX = RUIN if SMOOTH or (TAPERED and TAPER) else REWARD_MAX  # the most the bonus held can be, in months
REWARD_NODES = (0, 1, 2, 3, 4, 6, 8, 10, 12)
# any bonus at all: 1.4.0 sets every one to 0 (the Credit Boom is retired, see BOOM_AT below)
BOOM = bool(ON and (TP_FULL or INV_FULL or REWARD > 0 or (TAPERED and TAPER)))


def shape(m):
    """The smooth bonus's share of its full value at m months of leverage, straight between the nodes as in script."""
    xs = [RUIN * k / 12 for k in REWARD_NODES]
    m = min(max(m, 0), RUIN)
    i = next(i for i in range(1, len(xs)) if m <= xs[i])
    a, b = (xs[i - 1] / RUIN) ** CURVE, (xs[i] / RUIN) ** CURVE
    return a + (m - xs[i - 1]) * (b - a) / (xs[i] - xs[i - 1])


def shape_value():
    """spec_lev_boom_mult: shape() of the bonus held, the smooth modifier's multiplier."""
    xs = [RUIN * k / 12 for k in REWARD_NODES]
    ss = [(x / RUIN) ** CURVE for x in xs]
    segs = "".join(f"\t\tif = {{\n\t\t\tlimit = {{ var:spec_lev_held >= {a:g} var:spec_lev_held < {b:g} }}\n"
                   f"\t\t\tsubtract = {a:g}\n\t\t\tmultiply = {round((sb - sa) / (b - a), 5):g}\n\t\t\tadd = {round(sa, 5):g}\n\t\t}}\n"
                   for a, b, sa, sb in zip(xs, xs[1:], ss, ss[1:]))
    return (f"spec_lev_boom_mult = {{\n\tvalue = 0\n\tif = {{\n\t\tlimit = {{ has_variable = spec_lev_held }}\n\t\tvalue = var:spec_lev_held\n"
            f"{segs}\t\tif = {{\n\t\t\tlimit = {{ var:spec_lev_held >= {RUIN:g} }}\n\t\t\tvalue = 1\n\t\t}}\n\t}}\n}}")


def taper_value():
    """spec_lev_boom_mult, tapered: months of REWARD the bonus held is worth, its months past REWARD_MAX at TAPER / REWARD."""
    return (f"spec_lev_boom_mult = {{\n\tvalue = 0\n\tif = {{\n\t\tlimit = {{ has_variable = spec_lev_held }}\n\t\tvalue = var:spec_lev_held\n"
            f"\t\tif = {{\n\t\t\tlimit = {{ var:spec_lev_held > {REWARD_MAX:g} }}\n\t\t\tsubtract = {REWARD_MAX:g}\n"
            f"\t\t\tmultiply = {round(TAPER / REWARD, 5):g}\n\t\t\tadd = {REWARD_MAX:g}\n\t\t}}\n\t}}\n}}")


def boom_pct(m, full=None):
    """The bonus in percent at m months: the smooth one's share of full (TP_FULL unless given), the tapered one, or the whole-month one."""
    if SMOOTH:
        return (TP_FULL if full is None else full) * shape(m) * 100
    return REWARD * 100 * min(m, REWARD_MAX) + (TAPER * 100 * min(max(m - REWARD_MAX, 0), RUIN - REWARD_MAX) if TAPERED else 0)
# how fast a crash lands: Bad Debts points that bite each month, and months of bonus lost each month. All at once, the USA lost a quarter
# of its GDP within two months in the full test game, which read as a bug. 40 and 12 bring that back
CRUNCH_RAMP, BONUS_FADE = tuning.get("LEV_CRUNCH_RAMP", 3), tuning.get("LEV_BONUS_FADE", 1)
# the lasting reward (spec_lev_record): each calm month it closes RECORD_GAIN of the way to RECORD_BUILD of construction efficiency per month
# of leverage, so it follows the leverage carried over years, not this month's; a month in a panic or with Bad Debts keeps
# only 1 - RECORD_LOSS x (1 + stress) of it, so the deeper the leverage the faster it goes. RECORD_BUILD 0 builds none of it.
# (A first try added a fixed step per bonus month up to a cap: careful play reached the cap as fast as skilled play.)
RECORD_BUILD, RECORD_GAIN, RECORD_LOSS = (tuning.get("LEV_RECORD_BUILD", 0), tuning.get("LEV_RECORD_GAIN", 0.02),
                                       tuning.get("LEV_RECORD_LOSS", 0.1))
# each month past RECORD_FROM counts 1 + RECORD_PAST times: the far end of a run-up is worth its risk
RECORD_FROM, RECORD_PAST = tuning.get("LEV_RECORD_FROM", 6), tuning.get("LEV_RECORD_PAST", 0)
RECORD = bool(ON and RECORD_BUILD > 0)
RECORD_STEP = tuning.get("LEVERAGE_RECORD_STEP", 0.001)  # the modifier moves in tenths of a percent, so it changes a few times a year, not every month. Construction,
# not throughput: faster building stays built and compounds, so years of sound credit pay and a crash costs (November 24 games)
BITE = f"""change_variable = {{ name = spec_crunch_bite add = {CRUNCH_RAMP} }}
if = {{
	limit = {{ var:spec_crunch_bite > var:spec_crunch }}
	set_variable = {{ name = spec_crunch_bite value = var:spec_crunch }}
}}
add_modifier = {{
	name = spec_credit_crunch_v2
	multiplier = {{ value = var:spec_crunch_bite multiply = spec_impact }}
}}
"""
BONUS_END = "" if BONUS_FADE < HELD_MAX else ("\t# the boom's bonus ends with the boom, not at the next month's update\n\tif = {\n\t\tlimit = { has_variable = spec_lev_held }\n"
                                                "\t\tremove_modifier = spec_lev_boom\n\t\tremove_variable = spec_lev_held\n\t}\n")
# at 1% a point and 0.25 a month the worst Bad Debts cut a country's output by about 37% for about 13 years, deeper and longer
# than the Great Depression; 0.4% and 0.6 leave the worst at -16% clearing in about five years once felt in full, a mild one within two
CRUNCH_MAX, CRUNCH_FADE = tuning.get("LEV_CRUNCH_MAX", 40), tuning.get("LEV_CRUNCH_FADE", 0.6)
# Tight credit clears them faster: the banks rebuild instead of lending (1.2; was the same 0.6, so Tight did next to nothing in a crunch)
CRUNCH_FADE_TIGHT = tuning.get("LEV_CRUNCH_FADE_TIGHT", 0.9)
# banks lend less the more Bad Debts they carry, nothing at BAD_STOP x spec_lax_badstop (Strict 10, Sound 20, Reckless 30)
# (1.2; any Bad Debts stopped all lending, so a small crunch froze credit for years)
BAD_STOP = tuning.get("LEV_BAD_STOP", 20)
CREDIT = "\tmultiply = spec_crunch_lend\n" if ON else ""

# ---------- 1.4.0, the leverage redesign (build_scratch/redesign/DESIGN.md; tools/tuner/engine.py simulates each) ----------
# Bad Debts at a panic are sized on stress counted from STRESS_FROM months (-1: SAFE) to RUIN, to the power STRESS_POW
# (spec_crunch_stress): 18 x (L / 12)^2 at the tuned values, 2 points at 4 months, 10 at 9, 18 at 12
# 2026-12-08, the user: risk starts with the first month borrowed. Leverage risk (the Panic Threshold's rise, a panic's
# length and call-back, the Trust it costs, the network's stress) counts from RISK months; -1: the safe line, as before.
# SAFE stays the first Lending Limit
RISK_FROM_KEY = tuning.get("LEV_RISK_FROM", -1)
RISK = SAFE if RISK_FROM_KEY < 0 else RISK_FROM_KEY
ZONE0 = "Modest" if RISK < SAFE else "Safe"  # the first Lending Limit's zone: risk-free only while risk starts at it
STRESS_FROM_KEY, STRESS_POW = tuning.get("LEV_STRESS_FROM", -1), tuning.get("LEV_STRESS_POW", 1)
STRESS_FROM = RISK if STRESS_FROM_KEY < 0 else min(STRESS_FROM_KEY, RISK)  # Bad Debts never start later than the rest
# the Panic Threshold rises SPAN x stress^PANIC_AT_POW, plus PANIC_AT_TOP x stress^4 (felt near the ruin line), stress from SAFE
PANIC_AT_POW, PANIC_AT_TOP = tuning.get("LEV_PANIC_AT_POW", 1), tuning.get("LEV_PANIC_AT_TOP", 0)
# a country's banks, never named: the Panic Threshold's rise with leverage times 1 + FRAG x spec_impact x u, u in
# quarters from -1 to 1 (spec_bank_frag, never below 0), rolled at the start and again as each panic ends; 0 all the same
FRAG = tuning.get("BANK_FRAG", 0.0)
FRAG_MULT = "\tmultiply = spec_bank_frag_sv\n" if FRAG else ""
FRAG_SV = "spec_bank_frag_sv = {\n\tvalue = 1\n\tif = {\n\t\tlimit = { has_variable = spec_bank_frag }\n\t\tvalue = var:spec_bank_frag\n\t}\n}"


def frag_roll(t):
    """The roll, at t tabs: nine equally likely outcomes."""
    return "" if not FRAG else (f"{t}random_list = {{\n" + "".join(
        f"{t}\t1 = {{ set_variable = {{ name = spec_bank_frag value = {{ value = spec_impact multiply = {FRAG * (q / 4 - 1):g} add = 1 min = 0 }} }} }}\n"
        for q in range(9)) + f"{t}}}\n")


# generate.monthly, for a market country without one (a new game or an older save); kept when it leaves the market economy
FRAG_DRAW = "" if not FRAG else ("\t\t\t# its banks, never named: how fast the Panic Threshold rises with leverage (leverage.FRAG)\n"
                                 "\t\t\tif = {\n\t\t\t\tlimit = { NOT = { has_variable = spec_bank_frag } }\n" + frag_roll("\t\t\t\t") + "\t\t\t}\n")
# generate's spec_end_panic: the banks rebuilt, rolled again
FRAG_REROLL = "" if not FRAG else "\t# the banks rebuilt after the panic, for better or worse (leverage.FRAG)\n" + frag_roll("\t")# a Speculative Excess burst leaves Bad Debts of at most BURST_MAX (0: CRUNCH_MAX), and lifts the total to no more than that
BURST_MAX_KEY = tuning.get("LEV_BURST_MAX", 0)
BURST_MAX = BURST_MAX_KEY if BURST_MAX_KEY > 0 else CRUNCH_MAX
DEBT_MAX = max(CRUNCH_MAX, BURST_MAX)  # the most Bad Debts can be (spec_crunch_sv's cap)
# Bad Debts fade a month under Loose credit (-1: CRUNCH_FADE, as under Normal)
CRUNCH_FADE_LOOSE = tuning.get("LEV_CRUNCH_FADE_LOOSE", -1)
# a panic sets confidence to at most PANIC_SET (-1: just under the Panic line, and only from above it)
PANIC_SET = tuning.get("PANIC_SET", -1)
# Normal (and Tight) credit lends only up to NORMAL_SHARE of the Lending Limit; Loose to the whole limit (spec_lend_limit)
NORMAL_SHARE = tuning.get("NORMAL_SHARE", 1)
# the Credit Network (spec_credit_net, kept in tenths of a percent of construction efficiency, the modifier's step): each
# calm month (no panic, no Bad Debts) it closes NET_GAIN of the way to its target at this leverage (NET_U, straight between
# the nodes, never falling with leverage; toward a lower target at NET_DOWN x that rate) and compounds by NET_R(L) x
# itself x (1 - itself / NET_CAP); every month it keeps 1 - NET_DECAY; a panic's start takes NET_CUT + NET_CUT_STRESS x
# stress^NET_CUT_POW of it (all of it at most), a Speculative Excess burst NET_BURST x stress
NET_NODES = (2, 4, 6, 8, 10, 12)
# each read by name, so the tuner's self-check finds the setting (tools/tuner/engine.py SPEC)
NET = __import__("types").SimpleNamespace(
    NET_U2=tuning.get("NET_U2", 0), NET_U4=tuning.get("NET_U4", 0), NET_U6=tuning.get("NET_U6", 0), NET_U8=tuning.get("NET_U8", 0), NET_U10=tuning.get("NET_U10", 0), NET_U12=tuning.get("NET_U12", 0),
    NET_R2=tuning.get("NET_R2", 0), NET_R4=tuning.get("NET_R4", 0), NET_R6=tuning.get("NET_R6", 0), NET_R8=tuning.get("NET_R8", 0), NET_R10=tuning.get("NET_R10", 0), NET_R12=tuning.get("NET_R12", 0),
)
# 2026-12-08: the two curves as a top value and a steepness each, top x (months / 12)^power at every node; a top above 0
# replaces that curve's six node settings (the user asked for well-crafted smooth curves the tuner can shape)
NET_U_TOP, NET_U_POW = tuning.get("NET_U_TOP", 0.0), tuning.get("NET_U_POW", 1.0)
NET_R_TOP, NET_R_POW = tuning.get("NET_R_TOP", 0.0), tuning.get("NET_R_POW", 1.0)


# 2026-12-08: the target starts from this many months of leverage, nothing at or below it. Every country carries two or
# three months whatever its Bank Rate, so a target from 0 paid all styles alike; from here, the months a style adds earn
NET_U_FROM = tuning.get("NET_U_FROM", 0)


def net_curve(top, power, start=0):
    """A smooth curve's value at each node: top x ((m - start) / (12 - start))^power, in steps of 0.01%."""
    return [round(top * (max(x - start, 0) / (NET_NODES[-1] - start)) ** power, 5) for x in NET_NODES]


NET_U = net_curve(NET_U_TOP, NET_U_POW, NET_U_FROM) if NET_U_TOP else [getattr(NET, f"NET_U{m}") for m in NET_NODES]
NET_R = net_curve(NET_R_TOP, NET_R_POW) if NET_R_TOP else [getattr(NET, f"NET_R{m}") for m in NET_NODES]
NET_GAIN, NET_DOWN = tuning.get("NET_GAIN", 0.02), tuning.get("NET_DOWN", 0.1)
NET_CAP, NET_DECAY = tuning.get("NET_CAP", 0.3), tuning.get("NET_DECAY", 0)
NET_CUT, NET_CUT_STRESS, NET_CUT_POW = tuning.get("NET_CUT", 1), tuning.get("NET_CUT_STRESS", 0), tuning.get("NET_CUT_POW", 1)
NET_BURST = tuning.get("NET_BURST", 0)
NETWORK = bool(ON and (any(NET_U) or any(NET_R)))
# the Carrying Cost (spec_lev_carry): construction lost a month, CARRY per month of leverage past CARRY_FROM, plus CARRY_HI x
# (months past CARRY_HI_FROM)^CARRY_HI_POW; CARRY_HI_FROM -1: past Normal's ceiling, and only while Loose (the Loose
# premium). Its form is kept in carry_value() alone, so a different one (a money cost, say) replaces that and CARRY_ON
CARRY, CARRY_FROM = tuning.get("CARRY", 0), tuning.get("CARRY_FROM", 0)
CARRY_HI, CARRY_HI_POW, CARRY_HI_FROM = tuning.get("CARRY_HI", 0), tuning.get("CARRY_HI_POW", 1), tuning.get("CARRY_HI_FROM", 6)
# 1.4.1: the premium past Normal's ceiling is charged whatever the stance, so leverage built under Loose cannot be
# carried free by switching to Normal (0: only while Loose, as 1.4.0 shipped). engine.Economies.carry reads it too
CARRY_ANY = tuning.get("CARRY_ANY_STANCE", 1)
CARRY_ON = bool(ON and (CARRY or CARRY_HI))
# ... its rate follows the market (spec_lev_carry_rate, tools/tuner/engine.py's credit_rate): 1 + RATE_CONF x (50 -
# confidence) / 50 - RATE_LAX x spec_lax_swing (Reckless cheaper, Strict dearer) + RATE_PANIC while a panic runs + RATE_AFTER
# fading over generate.AFTER_MONTHS after one, held to RATE_MIN..RATE_MAX; then x (1 + RATE_TRUST_LO) while the Exchange is
# Distrusted, (1 + LO / 2) Doubted, (1 - RATE_TRUST_HI / 2) Respected, (1 - HI) Trusted; in hundredths. All 0: a rate of 1
RATE = {"RATE_CONF": tuning.get("RATE_CONF", 0), "RATE_LAX": tuning.get("RATE_LAX", 0), "RATE_PANIC": tuning.get("RATE_PANIC", 0),
        "RATE_AFTER": tuning.get("RATE_AFTER", 0), "RATE_MIN": tuning.get("RATE_MIN", 0.2), "RATE_MAX": tuning.get("RATE_MAX", 4),
        "RATE_TRUST_LO": tuning.get("RATE_TRUST_LO", 0), "RATE_TRUST_HI": tuning.get("RATE_TRUST_HI", 0)}
RATE_NS = __import__("types").SimpleNamespace(**RATE)  # for the engine's SPEC
CARRY_RATE = bool(CARRY_ON and any(RATE[k] for k in ("RATE_CONF", "RATE_LAX", "RATE_PANIC", "RATE_AFTER", "RATE_TRUST_LO", "RATE_TRUST_HI")))
# ... and NET_BOOM of the Credit Network's bonus leaves the country-wide modifier for the industries booming now, as Boom
# Construction does (cycle.py's spec_bb_<group>: 1 all-Eager, 2 all-Feverish): an industry gets NET_BOOM x NET_BOOM_X x the
# network per unit of its boom (modifier spec_credit_net_bg_<group>, in 0.1% steps). 0: none
NET_BOOM_SHARE, NET_BOOM_X = tuning.get("NET_BOOM", 0), tuning.get("NET_BOOM_X", 1)
NET_BOOM = bool(ON and cycle.ON and NET_BOOM_SHARE)
NET_STEP = 0.001  # both modifiers move in tenths of a percent of construction efficiency


def num(x):
    """A number as script reads it: no scientific notation, at most 5 decimals (the game misreads 6 or more: "Badly read
    script value", 1.4.0 smoke game 2026-11-27)."""
    s = f"{float(x):.5f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def crunch_stress(m):
    """spec_crunch_stress at m months: the stress Bad Debts are sized on."""
    return min(max((m - STRESS_FROM) / (RUIN - STRESS_FROM), 0), 1) ** STRESS_POW


def panic_rise(m):
    """The Panic Threshold's rise at m months of leverage (spec_pl_lev, before the specialities and shallow markets)."""
    s = min(max((m - RISK) / (RUIN - RISK), 0), 1)
    return PANIC_SPAN * s ** PANIC_AT_POW + PANIC_AT_TOP * s ** 4


def piecewise_at(m):
    """The Credit Network's target at m months (a share), as spec_credit_net_to reads it: straight between NET_U, never falling."""
    xs, ys = [0, *NET_NODES], [max([0, *NET_U][:i + 1]) for i in range(len(NET_U) + 1)]
    m = min(max(m, 0), xs[-1])
    i = max(k for k in range(len(xs) - 1) if xs[k] <= m) if m < xs[-1] else len(xs) - 2
    return ys[i] + (m - xs[i]) / (xs[i + 1] - xs[i]) * (ys[i + 1] - ys[i])


def curve_nodes(f, lo, hi, tol, min_step=None):
    """Script has no power: the nodes of a straight-line stand-in for f on [lo, hi], each segment as long as it stays
    within tol of f (checked at 40 points a segment), and no shorter than min_step (a 500th of the range: script keeps
    5 decimals, and a power under 1 is steep at 0)."""
    min_step = (hi - lo) / 500 if min_step is None else min_step
    xs = [lo]
    while xs[-1] < hi - 1e-12:
        a, step = xs[-1], hi - xs[-1]
        while step > min_step:
            b = a + step
            fa, fb = f(a), f(b)
            if max(abs(f(a + (b - a) * t / 40) - (fa + (fb - fa) * t / 40)) for t in range(41)) <= tol:
                break
            step *= 0.85
        xs.append(min(a + step, hi))
    return xs


def piecewise(src, xs, ys, t="\t"):
    """Script value lines: src (a script value, inside xs[0]..xs[-1]) straight between the nodes (xs, ys), as a binary
    tree of if/else so src is worked out a few times, not once a node."""
    def tree(i, j, t):
        if j - i == 1:
            a, b, ya, yb = xs[i], xs[j], ys[i], ys[j]
            return (f"{t}value = {src}\n{t}subtract = {num(a)}\n{t}multiply = {num((yb - ya) / (b - a))}\n{t}add = {num(ya)}\n"
                    if yb != ya else f"{t}value = {num(ya)}\n")
        k = (i + j) // 2
        # a comparison takes at most 4 decimals: with more the game reads its right side as none, the limit fails and
        # every value falls to the top segment (1.4.0 test games, 2026-11-27)
        return (f"{t}if = {{\n{t}\tlimit = {{ {src} < {num(round(xs[k], 4))} }}\n{tree(i, k, t + chr(9))}{t}}}\n"
                f"{t}else = {{\n{tree(k, j, t + chr(9))}{t}}}\n")
    return tree(0, len(xs) - 1, t)


def power_lines(src, p, top=1.0, t="\t", tol=0.0002, abs_tol=None):
    """src (in 0..top) to the power p: whole powers by multiplying, others straight between curve_nodes, within
    abs_tol, or tol of top^p."""
    if float(p).is_integer() and p >= 1:
        return f"{t}value = {src}\n" + f"{t}multiply = {src}\n" * (int(p) - 1)
    xs = curve_nodes(lambda x: x ** p, 0, top, abs_tol if abs_tol is not None else tol * top ** p)
    return piecewise(src, xs, [x ** p for x in xs], t)


def months(name, share=1):
    """Months that Bad Debts of `share` of today's last: those still biting in, when nothing fades, then those fading."""
    cut = f"multiply = {share:g} " if share != 1 else ""
    return (f"{name} = {{\n\tvalue = spec_crunch_sv\n\t{cut}subtract = spec_crunch_bite_sv\n\tmin = 0\n\tdivide = {CRUNCH_RAMP}\n\tceiling = yes\n"
            f"\tadd = {{ value = spec_crunch_sv {cut}divide = spec_crunch_fade ceiling = yes }}\n}}")
CRUNCH_THROUGHPUT = tuning.get("LEV_CRUNCH_THROUGHPUT", 0.004)  # throughput lost per point of Bad Debts
CRUNCH_BUILD = tuning.get("LEV_CRUNCH_BUILD", 0)  # construction efficiency lost per point
CRUNCH_INVEST = tuning.get("LEV_CRUNCH_INVEST", 0.0075)  # investment lost per point; tuning.json sets 0.035 (worst Bad Debts, 20, costs 70%)
LEGACY_THROUGHPUT = tuning.get("LEVERAGE_LEGACY_THROUGHPUT", 0.004)
# One point of uncovered confidence originally cost 0.4% throughput.
POINT_SCALE = round(LEGACY_THROUGHPUT / CRUNCH_THROUGHPUT, 5) if CRUNCH_THROUGHPUT > 0 else 1  # the script keeps 5 decimals


def debt_value(name):
    return (f"{name}_sv = {{\n\tvalue = 0\n\tif = {{\n\t\tlimit = {{ has_variable = {name} }}\n"
            f"\t\tvalue = var:{name}\n"
            f"\t\tif = {{ limit = {{ NOT = {{ has_variable = spec_debt_units_v2 }} }} multiply = {POINT_SCALE:g} }}\n"
            f"\t\tmax = {num(DEBT_MAX)}\n\t}}\n}}")


MIGRATE = "" if not ON else """spec_migrate_debt_units = {
    if = {
        limit = { NOT = { has_variable = spec_debt_units_v2 } }
        if = {
            limit = { has_variable = spec_crunch }
            set_local_variable = { name = migrated_total value = spec_crunch_sv }
            set_local_variable = { name = migrated_bite value = local_var:migrated_total }
            if = {
                limit = { has_variable = spec_crunch_bite }
                set_local_variable = { name = migrated_bite value = { value = spec_crunch_bite_sv max = local_var:migrated_total } }
            }
            set_variable = { name = spec_crunch value = local_var:migrated_total }
            set_variable = { name = spec_crunch_bite value = local_var:migrated_bite }
            if = {
                limit = { has_modifier = spec_credit_crunch }
                remove_modifier = spec_credit_crunch
                add_modifier = { name = spec_credit_crunch_v2 multiplier = { value = var:spec_crunch_bite multiply = spec_impact } }
            }
        }
        set_variable = spec_debt_units_v2
    }
}
"""
MIGRATE_CALL = "spec_migrate_debt_units = yes" if ON else ""

LAND_LOST, RELIEF_MONTHS = tuning.get("LEV_LAND_LOST", 0.1), tuning.get("LEV_RELIEF_MONTHS", 60)
# what a new month counts for in the running average of income: 2/13 is the usual figure for a span of 12 months
INCOME_SMOOTH = tuning.get("LEV_INCOME_SMOOTH", 0.15)
# income counts as at least this share of GDP a month. Only countries under about 3k GDP ever sit below it: with next to no
# pool income their leverage froze at 18 months or more while the debt ran off, and every panic took the worst Bad Debts
INCOME_FLOOR = tuning.get("LEV_INCOME_FLOOR", 0.01)
# months of leverage at which the AI turns Tight, by temperament, however far off a panic is (credit_ai.STANCE)
AI_LIMIT_BASE = tuning.get("AI_LEV_LIMIT", {"-1": 6.5, "0": 8, "1": 9.5})  # Cautious was 5 before 1.3.1; Bold was 12, the ruin line (tune12)
# percent chance, by temperament, that a Mania carries an AI away: it won't tighten for debt or confidence until the Mania passes or a
# panic comes. Rolled once per Mania. Bold's confidence rule alone would otherwise stop it long before the top of the credit limit
FEVER_BASE = tuning.get("AI_FEVER", {"0": 10, "1": 50})
# the AI's tables, each moved as one by its scale (tuning.scaled)
AI_LEV_SCALE, FEVER_SCALE = tuning.get("AI_LEV_SCALE", 1.0), tuning.get("AI_FEVER_SCALE", 1.0)
AI_LIMIT = tuning.scaled(AI_LIMIT_BASE, AI_LEV_SCALE)
FEVER = {int(k): v for k, v in tuning.scaled(FEVER_BASE, FEVER_SCALE, whole=True).items()}
# the credit limit at each tech, never past LEV_RUIN. Central Banking comes first, then the others in either order, so their steps match. A crash
# needs about 6.4 months to be Severe (8.5 when Bad Debts grew with stress squared), and at the old 6 it left under 5 Bad Debts: one Severe crash in 56 years of the early game, against history's 1837, 1857 and 1873
LADDER = tuple(tuning.get("LEV_LADDER", (SAFE, 8, 10, 12)))
LADDER_STEPS = tuple(b - a for a, b in zip(LADDER, LADDER[1:]))
LADDER_TECHS = ("central_banking", "investment_banks", "international_exchange_standards")
STATE_VARS = ["spec_bailed", "spec_ai_fever", "spec_crunch", "spec_crunch_bite", "spec_xs_bad", "spec_lev_held", "spec_lev_last", "spec_lev_ready", "spec_c_drop", "spec_lev_pop", "spec_lev_avg", "spec_lev_old", "spec_lev_ref", "spec_lev_fade", "spec_lev_record", "spec_lev_record_held",
              "spec_credit_net", "spec_credit_net_held", "spec_lev_carry_held", "spec_lev_net", "spec_ai_persona",
              "spec_fin_synced", "spec_fin_ruler", "spec_fin_rulers", "spec_credit_net_rest",  # credit_ai's ruler sync, credit_block's mark
              "spec_net_last", "spec_carry_last", "spec_net_trend", "spec_carry_trend"]  # and boom_vars()


PL_TOL = 0.01  # the Panic Threshold's straight-line stand-in (spec_pl_lev) stays this close to panic_rise, in confidence points


def values(panic, near):
    if not ON:
        return []
    limit = "".join(f"\tif = {{\n\t\tlimit = {{\n\t\t\thas_variable = spec_temper\n\t\t\tvar:spec_temper = {t}\n\t\t}}\n\t\tvalue = {v}\n\t}}\n"
                    for t, v in AI_LIMIT.items() if t != "0")
    def panic_value(name, m):
        """The Panic Threshold at m months, for the tab: worked out here (panic_rise), as script has no power."""
        rise = f"\tvalue = {num(panic_rise(m))}\n{FRAG_MULT}\tadd = {num(panic)}\n" if FRAG else f"\tvalue = {num(panic + panic_rise(m))}\n"
        return f"{name} = {{\n{rise}\tsubtract = spec_shallow_panic\n}}"
    if PANIC_AT_POW == 1 and not PANIC_AT_TOP:
        pl_lev = f"spec_pl_lev = {{\n\tvalue = spec_lev_stress\n\tmultiply = {PANIC_SPAN}\n{FRAG_MULT}}}"
    else:  # SPAN x stress^POW + TOP x stress^4, straight between nodes within PL_TOL of a confidence point
        xs = curve_nodes(lambda s: PANIC_SPAN * s ** PANIC_AT_POW + PANIC_AT_TOP * s ** 4, 0, 1, PL_TOL)
        pl_lev = f"spec_pl_lev = {{\n{piecewise('spec_lev_stress', xs, [PANIC_SPAN * x ** PANIC_AT_POW + PANIC_AT_TOP * x ** 4 for x in xs])}{FRAG_MULT}}}"
    if STRESS_FROM == RISK and STRESS_POW == 1:
        crunch_stress_v = f"spec_crunch_stress = {{\n\tvalue = spec_lev_bad\n\tadd = spec_sd_lev\n\tsubtract = {num(RISK)}\n\tdivide = {num(RUIN - RISK)}\n\tmin = 0\n\tmax = 1\n}}"
    else:  # stress from STRESS_FROM, to the power STRESS_POW
        crunch_stress_v = (f"spec_crunch_stress_lin = {{\n\tvalue = spec_lev_bad\n\tadd = spec_sd_lev\n\tsubtract = {num(STRESS_FROM)}\n\tdivide = {num(RUIN - STRESS_FROM)}\n\tmin = 0\n\tmax = 1\n}}\n\n"
                           f"spec_crunch_stress = {{\n{power_lines('spec_crunch_stress_lin', STRESS_POW)}}}")
    # Bad Debts' cap at a panic: with a burst's own cap, a total above CRUNCH_MAX stays (engine: max(CRUNCH_MAX, crunch))
    crunch_top = f"{{ value = {CRUNCH_MAX} min = spec_crunch_sv }}" if BURST_MAX_KEY > 0 else f"{CRUNCH_MAX}"
    loose_fade = (f"\tadd = {{\n\t\tvalue = spec_rate_cheap\n\t\tmultiply = {num(CRUNCH_FADE_LOOSE - CRUNCH_FADE)}\n\t}}\n" if CRUNCH_FADE_LOOSE >= 0 else "")

    return [
        f"spec_lev_floor = {{\n\tvalue = gdp\n\tmultiply = {INCOME_FLOOR:g}\n}}",
        "spec_lev_income = {\n\tvalue = spec_pool_month\n\tif = {\n\t\tlimit = { has_variable = spec_lev_avg }\n\t\tmin = var:spec_lev_avg\n\t}\n\tmin = spec_lev_floor\n}",
        f"spec_lev_avg_next = {{\n\tvalue = spec_pool_month\n\tif = {{\n\t\tlimit = {{ has_variable = spec_lev_avg }}\n\t\tsubtract = var:spec_lev_avg\n"
        f"\t\tmultiply = {INCOME_SMOOTH}\n\t\tadd = var:spec_lev_avg\n\t}}\n}}",
        # no income to measure against keeps the last month's figure, so a broke country isn't suddenly safe
        "spec_lev = {\n\tvalue = 0\n\tif = {\n\t\tlimit = {\n\t\t\thas_variable = spec_debt\n\t\t\tspec_lev_income > 1\n\t\t}\n\t\tvalue = var:spec_debt\n"
        "\t\tdivide = spec_lev_income\n\t\tmin = 0\n\t}\n\telse_if = {\n\t\tlimit = {\n\t\t\thas_variable = spec_debt\n\t\t\tvar:spec_debt > 0\n"
        "\t\t\thas_variable = spec_lev_last\n\t\t}\n\t\tvalue = var:spec_lev_last\n\t}\n}",
        "spec_pop_kept = {\n\tvalue = 1\n\tif = {\n\t\tlimit = {\n\t\t\thas_variable = spec_lev_pop\n\t\t\tvar:spec_lev_pop > 0\n\t\t}\n"
        "\t\tvalue = total_population\n\t\tdivide = var:spec_lev_pop\n\t\tmax = 1\n\t}\n}",
        # leverage with the loans from before a land loss measured against the income from before it
        "spec_lev_adj = {\n\tvalue = spec_lev\n\tif = {\n\t\tlimit = {\n\t\t\thas_variable = spec_lev_old\n\t\t\tspec_lev_income > 1\n\t\t}\n"
        "\t\tvalue = var:spec_debt\n\t\tsubtract = var:spec_lev_old\n\t\tdivide = spec_lev_income\n"
        "\t\tadd = {\n\t\t\tvalue = var:spec_lev_old\n\t\t\tdivide = var:spec_lev_ref\n\t\t}\n\t\tmax = spec_lev\n\t\tmin = 0\n\t}\n}",
        # what a crunch is sized from: that figure at first, real leverage by the end of the relief
        "spec_lev_bad = {\n\tvalue = spec_lev\n\tif = {\n\t\tlimit = { has_variable = spec_lev_fade }\n\t\tvalue = spec_lev_adj\n\t\tsubtract = spec_lev\n"
        f"\t\tmultiply = var:spec_lev_fade\n\t\tdivide = {RELIEF_MONTHS}\n\t\tadd = spec_lev\n\t}}\n}}",
        f"spec_lev_stress = {{\n\tvalue = spec_lev_risk\n\tsubtract = {num(RISK)}\n\tdivide = {num(RUIN - RISK)}\n\tmin = 0\n\tmax = 1\n}}",
        *([FRAG_SV] if FRAG else []),
        # the Panic Threshold a part a line, for its tooltip's breakdown (market_tab SPEC_PANIC_LINE_TT): panic_value's sum
        pl_lev,
        "spec_pl_shallow = {\n\tvalue = spec_shallow_panic\n\tmultiply = -1\n}",
        f"spec_panic_at = {{\n\tvalue = {panic}\n\tadd = spec_pl_lev\n\tadd = spec_pl_shallow\n}}",
        *(panic_value(f"spec_panic_at_{m}", m) for m in sorted(set((*LADDER, RISK, SAFE, DANGER, RUIN)))),
        f"spec_near_at = {{\n\tvalue = spec_panic_at\n\tadd = {near - panic}\n}}",
        # whole months, so the modifier changes rarely; nothing during a panic or a crunch
        # (smooth: tenths of a month up to RUIN, so it changes about monthly while leverage moves)
        f"spec_lev_reward = {{\n\tvalue = spec_lev_adj\n\tmax = {HELD_MAX}\n"
        + ("\tmultiply = 10\n\tfloor = yes\n\tdivide = 10\n" if SMOOTH or TAPERED else "\tfloor = yes\n") + "\tif = {\n\t\tlimit = {\n\t\t\tOR = {\n"
        "\t\t\t\thas_variable = spec_panic\n\t\t\t\thas_variable = spec_crunch\n\t\t\t}\n\t\t}\n\t\tvalue = 0\n\t}\n}",
        f"spec_lev_bonus_min = {{\n\tvalue = 0\n\tif = {{\n\t\tlimit = {{ has_variable = spec_lev_held }}\n\t\tvalue = var:spec_lev_held\n\t\tsubtract = {BONUS_FADE}\n\t}}\n}}",
        debt_value("spec_crunch_bite"),
        # the AI's Tight limit: its persona's (credit_ai.PERSONAS), or by temperament before 1.4.0
        credit_ai.persona_limit() if credit_ai.AI_PERSONAS else f"spec_ai_lev_limit = {{\n\tvalue = {AI_LIMIT['0']}\n{limit}}}",
        *(["spec_lev_boom_pct = { value = 0 }"] if not BOOM else [shape_value()] + [f"spec_lev_boom_{n} = {{\n\tvalue = spec_lev_boom_mult\n\tmultiply = {full * 100:g}\n\tmultiply = spec_impact\n}}" for n, full in (("pct", TP_FULL), ("inv_pct", INV_FULL)) if full or n == "pct"]
          if SMOOTH else
          [taper_value(), f"spec_lev_boom_pct = {{\n\tvalue = spec_lev_boom_mult\n\tmultiply = {REWARD * 100:g}\n}}"]
          if TAPERED else
          [f"spec_lev_boom_pct = {{\n\tvalue = 0\n\tif = {{\n\t\tlimit = {{ has_variable = spec_lev_held }}\n\t\tvalue = var:spec_lev_held\n\t\tmultiply = {REWARD * 100:g}\n\t}}\n}}"]),
        f"spec_crunch_invest_pct = {{\n\tvalue = spec_crunch_bite_sv\n\tmultiply = {CRUNCH_INVEST * 100:g}\n\tmultiply = spec_impact\n}}",
        f"spec_crunch_build_pct = {{\n\tvalue = spec_crunch_bite_sv\n\tmultiply = {CRUNCH_BUILD * 100:g}\n\tmultiply = spec_impact\n}}",
        "spec_crunch_left = {\n\tvalue = spec_crunch_sv\n\tsubtract = spec_crunch_bite_sv\n}",
        debt_value("spec_crunch"),
        f"spec_crunch_stop = {{\n\tvalue = {BAD_STOP}\n{chr(9) + 'multiply = spec_lax_badstop' + chr(10) if cycle.ON else ''}}}",
        "spec_crunch_lend = {\n\tvalue = spec_crunch_sv\n\tdivide = spec_crunch_stop\n\tmultiply = -1\n\tadd = 1\n\tmin = 0\n}",
        "spec_crunch_lend_cut = {\n\tvalue = 1\n\tsubtract = spec_crunch_lend\n\tmultiply = 100\n}",
        "spec_lev_fade_sv = {\n\tvalue = 0\n\tif = {\n\t\tlimit = { has_variable = spec_lev_fade }\n\t\tvalue = var:spec_lev_fade\n\t}\n}",
        crunch_stress_v,
        # what a panic would leave today, for the panic and the tab's warning: a new panic never eases bad debts already there,
        # but a burst this month (ON_BURST) adds to it
        "spec_xs_bad_sv = {\n\tvalue = 0\n\tif = {\n\t\tlimit = { has_variable = spec_xs_bad }\n\t\tvalue = var:spec_xs_bad\n\t}\n}",
        f"spec_crunch_if = {{\n\tvalue = spec_crunch_stress\n\tmultiply = {CRUNCH_MAX}\n\tmultiply = spec_nx_bad\n\tadd = spec_xs_bad_sv\n\tmin = spec_crunch_sv\n\tmax = {crunch_top}\n}}",
        # Bad Debts clear fastest at the ends of the Bank Rate, halfway there at Easy and Dear Money
        f"spec_crunch_fade = {{\n\tvalue = {CRUNCH_FADE}\n\tadd = {{\n\t\tvalue = spec_rate_dear\n\t\tmultiply = {num(CRUNCH_FADE_TIGHT - CRUNCH_FADE)}\n\t}}\n{loose_fade}}}",
        # the months still biting in, when nothing fades, then the months fading at this credit policy's rate
        months("spec_crunch_months"),
        # display only: each finance technology's step of the credit limit (limit), for the Lending Limit's breakdown
        *(f"spec_lim_{t} = {{\n\tvalue = 0\n\tif = {{\n\t\tlimit = {{ has_technology_researched = {t} }}\n\t\tvalue = {n}\n\t}}\n}}"
          for t, n in zip(LADDER_TECHS, LADDER_STEPS)),
        # throughput lost in percent, for the texts: now, once fully bitten in, and if a panic began now
        *(f"{name} = {{\n\tvalue = {src}\n\tmultiply = {CRUNCH_THROUGHPUT * 100:g}\n\tmultiply = spec_impact\n}}" for name, src in
          (("spec_crunch_tp_pct", "spec_crunch_bite_sv"), ("spec_crunch_tp_full_pct", "spec_crunch_sv"), ("spec_crunch_tp_if_pct", "spec_crunch_if"))),
    ] + ([f"spec_lev_record_gap = {{\n\tvalue = spec_lev_adj\n" + (f"\tadd = {{\n\t\tvalue = spec_lev_adj\n\t\tsubtract = {RECORD_FROM:g}\n\t\tmin = 0\n\t\tmultiply = {RECORD_PAST:g}\n\t}}\n" if RECORD_PAST else "") + f"\tmultiply = {round(RECORD_BUILD / RECORD_STEP, 4):g}\n\tsubtract = var:spec_lev_record\n}}",
          f"spec_lev_record_keep = {{\n\tvalue = spec_lev_stress\n\tadd = 1\n\tmultiply = {-RECORD_LOSS:g}\n\tadd = 1\n\tmin = 0\n}}",
          # kept in RECORD_STEPs (tenths of a percent), so a month's small gain is not lost to the engine's rounding
          f"spec_lev_record_to = {{\n\tvalue = spec_lev_record_gap\n\tmultiply = {RECORD_GAIN:g}\n}}",
          "spec_lev_record_now = {\n\tvalue = var:spec_lev_record\n\tfloor = yes\n\tmin = 0\n}",
          f"spec_lev_record_pct = {{\n\tvalue = 0\n\tif = {{\n\t\tlimit = {{ has_variable = spec_lev_record_held }}\n"
          f"\t\tvalue = var:spec_lev_record_held\n\t\tmultiply = {RECORD_STEP * 100:g}\n\t\tmultiply = spec_impact\n\t}}\n}}"] if RECORD else []) + net_values()


def limit(extra=""):
    """New credit stops at LEV_SAFE months until Central Banking, which is also what unlocks Tight, then rises a step with
    each finance tech, never past LEV_RUIN. Falling income can still carry a country past its limit: that is the risk of owing money."""
    steps = "".join(f"\tif = {{\n\t\tlimit = {{ has_technology_researched = {t} }}\n\t\tadd = {n}\n\t}}\n" for t, n in zip(LADDER_TECHS, LADDER_STEPS))
    out = f"spec_credit_limit = {{\n\tvalue = {SAFE}\n{steps}{extra}\tmax = {RUIN}\n}}"
    # 1.4.0 hands-off lending (NORMAL_SHARE): Normal and Tight credit lend to spec_normal_limit, Loose to the whole limit
    return out + (f"\n\nspec_normal_limit = {{\n\tvalue = spec_credit_limit\n\tmultiply = {num(NORMAL_SHARE)}\n}}"
                  # the Low and Very Low lend to a third and two thirds of the way between the two
                  + "".join(f"\n\nspec_{k}_limit = {{\n\tvalue = spec_credit_limit\n\tmultiply = {num(NORMAL_SHARE + f * (1 - NORMAL_SHARE) / 3)}\n}}"
                            for k, f in (("easy", 1), ("cheap", 2))) +
                  f"\n\nspec_lend_limit = {{\n\tvalue = spec_credit_limit\n\tmultiply = {{\n\t\tvalue = spec_rate_cheap\n\t\tmultiply = {num(1 - NORMAL_SHARE)}\n\t\tadd = {num(NORMAL_SHARE)}\n\t}}\n}}")


def cap(months, limit="spec_lend_limit"):
    """The credit room's limit in months: this stance's (spec_lend_limit), or the one named."""
    return f"\tmultiply = {limit}\n" if ON else f"\tmultiply = {months}\n"


def modifiers(icon_good, icon_bad, icon_net=None):
    if not ON:
        return ""
    def crunch(name, throughput, investment, build=0):
        cut = f"\tstate_construction_mult = {-build:g}\n" if build else ""
        invest = "".join(f"\tstate_{c}_investment_pool_efficiency_mult = {-investment:g}\n"
                         for c in ("capitalists", "aristocrats", "shopkeepers"))
        # government buildings keep their output (2026-11-28 player report: Bureaucracy fell with a crunch)
        return (f"{name} = {{\n\ticon = {icon_bad}\n\tbuilding_throughput_add = {-throughput:g}\n"
                f"\tbuilding_group_bg_government_throughput_add = {throughput:g}\n{cut}{invest}}}\n\n")

    # smooth: the full bonus, scaled by spec_lev_boom_mult as it is added; the investment as Bad Debts cut it
    boom = (f"\tbuilding_throughput_add = {TP_FULL:g}\n" + "".join(f"\tstate_{c}_investment_pool_efficiency_mult = {INV_FULL:g}\n"
            for c in ("capitalists", "aristocrats", "shopkeepers") if INV_FULL)) if SMOOTH else f"\tbuilding_throughput_add = {REWARD:g}\n"
    return (f"spec_lev_boom = {{\n\ticon = {icon_good}\n{boom}}}\n\n"
            # defined while retired too, so an older save carrying it loads (the monthly pulse takes it off)
            + f"spec_lev_record = {{\n\ticon = {icon_good}\n\tstate_construction_mult = {RECORD_STEP:g}\n}}\n\n"
            # the Credit Network and the Carrying Cost, a step each, added with their steps as the multiplier
            + (f"spec_credit_net_mod = {{\n\ticon = {icon_net or icon_good}\n\tstate_construction_mult = {NET_STEP:g}\n}}\n\n" if NETWORK else "")
            + (f"spec_lev_carry_mod = {{\n\ticon = {icon_bad}\n\tstate_construction_mult = {-NET_STEP:g}\n}}\n\n" if CARRY_ON else "")
            + "".join(f"spec_credit_net_bg_{grp} = {{" + chr(10) + f"{chr(9)}icon = {icon_net or icon_good}" + chr(10)
                      + f"{chr(9)}building_group_bg_{grp}_construction_efficiency_add = {NET_STEP:g}" + chr(10) + "}" + chr(10) * 2
                      for grp in boom_groups())
            + crunch("spec_credit_crunch", LEGACY_THROUGHPUT, 0.0075)
            + crunch("spec_credit_crunch_v2", CRUNCH_THROUGHPUT, CRUNCH_INVEST, CRUNCH_BUILD))


# after the month's credit, in the country's monthly pulse
MONTHLY = "" if not ON else f"""			# land lost: the average income is the income these loans were taken on. A repeat loss during the relief adds nothing
			if = {{
				limit = {{ has_variable = spec_lev_fade }}
				change_variable = {{ name = spec_lev_fade add = -1 }}
				if = {{
					limit = {{ var:spec_lev_fade <= 0 }}
					remove_variable = spec_lev_fade
				}}
			}}
			if = {{
				limit = {{
					NOT = {{ has_variable = spec_lev_fade }}
					var:spec_debt > 0
					has_variable = spec_lev_avg
					var:spec_lev_avg > 1
					spec_pop_kept <= {1 - LAND_LOST:g}
				}}
				set_variable = {{ name = spec_lev_old value = var:spec_debt }}
				set_variable = {{ name = spec_lev_ref value = var:spec_lev_avg }}
				set_variable = {{ name = spec_lev_fade value = {RELIEF_MONTHS} }}
			}}
			if = {{
				limit = {{ has_variable = spec_lev_old }}
				if = {{
					limit = {{ var:spec_lev_old > var:spec_debt }}
					set_variable = {{ name = spec_lev_old value = var:spec_debt }}
				}}
				# the reward's reference outlasts the relief, until the income is back or the old loans are gone
				if = {{
					limit = {{
						NOT = {{ has_variable = spec_lev_fade }}
						OR = {{
							var:spec_lev_old < 1
							spec_pool_month >= var:spec_lev_ref
						}}
					}}
					remove_variable = spec_lev_old
					remove_variable = spec_lev_ref
				}}
			}}
			set_variable = {{ name = spec_lev_pop value = total_population }}
			# frozen through a panic and Bad Debts, so leverage can only fall in a crash and one crash sets off no second panic
			if = {{
				limit = {{
					NOT = {{ has_variable = spec_panic }}
					NOT = {{ has_variable = spec_crunch }}
				}}
				set_variable = {{ name = spec_lev_avg value = spec_lev_avg_next }}
			}}
			# once, for a game from before leverage: old debt past the safe line is written down, not punished
			if = {{
				limit = {{
					NOT = {{ has_variable = spec_lev_ready }}
					spec_pool_month > 1
				}}
				set_variable = spec_lev_ready
				if = {{
					limit = {{ spec_lev > {SAFE} }}
					set_variable = {{ name = spec_debt value = {{ value = spec_pool_month multiply = {SAFE} }} }}
				}}
			}}
			if = {{
				limit = {{ spec_lev_income > 1 }}
				# the toast, the month Leverage first passes the safe line
				if = {{
					limit = {{
						is_player = yes
						has_variable = spec_lev_last
						var:spec_lev_last <= {SAFE}
						spec_lev > {SAFE}
					}}
					post_notification = spec_lev_unsafe
				}}
				set_variable = {{ name = spec_lev_last value = spec_lev }}
			}}
			if = {{
				limit = {{ has_variable = spec_crunch }}
				remove_modifier = spec_credit_crunch_v2
				# they shrink only once felt in full, so they reach the size the panic showed (1.2; the worst peaked near 33 of 40)
				if = {{
					limit = {{
						has_variable = spec_crunch_bite
						var:spec_crunch_bite >= var:spec_crunch
					}}
					set_variable = {{ name = spec_crunch value = {{ value = var:spec_crunch subtract = spec_crunch_fade }} }}
				}}
				if = {{
					limit = {{ var:spec_crunch <= 0 }}
					remove_variable = spec_crunch
					remove_variable = spec_crunch_bite
					remove_variable = spec_bailed
				}}
				else = {{
					# Bad Debts from a save without the build-up bite in full
					if = {{
						limit = {{ NOT = {{ has_variable = spec_crunch_bite }} }}
						set_variable = {{ name = spec_crunch_bite value = var:spec_crunch }}
					}}
					{BITE}
				}}
			}}
			set_local_variable = {{ name = spec_lev_now value = {{ value = spec_lev_reward min = spec_lev_bonus_min }} }}
			# no new loans this month: falling income alone can't raise the bonus
			if = {{
				limit = {{ local_var:spec_lent <= 0 }}
				if = {{
					limit = {{
						has_variable = spec_lev_held
						local_var:spec_lev_now > var:spec_lev_held
					}}
					set_local_variable = {{ name = spec_lev_now value = var:spec_lev_held }}
				}}
				else_if = {{
					limit = {{ NOT = {{ has_variable = spec_lev_held }} }}
					set_local_variable = {{ name = spec_lev_now value = 0 }}
				}}
			}}
			if = {{
				limit = {{
					OR = {{
						has_variable = spec_lev_held
						local_var:spec_lev_now > 0
					}}
				}}
				if = {{
					limit = {{ has_variable = spec_lev_held }}
					if = {{
						limit = {{ NOT = {{ var:spec_lev_held = local_var:spec_lev_now }} }}
						remove_modifier = spec_lev_boom
						remove_variable = spec_lev_held
					}}
				}}
				if = {{
					limit = {{
						NOT = {{ has_variable = spec_lev_held }}
						local_var:spec_lev_now > 0
					}}
					set_variable = {{ name = spec_lev_held value = local_var:spec_lev_now }}
					add_modifier = {{
						name = spec_lev_boom
						multiplier = {{ value = {"spec_lev_boom_mult" if SMOOTH or TAPERED else "var:spec_lev_held"} multiply = spec_impact }}
					}}
				}}
			}}
"""
# the lasting reward, after the month's bonus: follows the leverage carried in calm months, worn away in a panic or Bad Debts
MONTHLY += "" if not RECORD else f"""			if = {{
				limit = {{
					OR = {{
						has_variable = spec_panic
						has_variable = spec_crunch
					}}
					has_variable = spec_lev_record
				}}
				set_variable = {{ name = spec_lev_record value = {{ value = var:spec_lev_record multiply = spec_lev_record_keep }} }}
			}}
			else_if = {{
				limit = {{
					NOT = {{ has_variable = spec_panic }}
					NOT = {{ has_variable = spec_crunch }}
				}}
				if = {{
					limit = {{ NOT = {{ has_variable = spec_lev_record }} }}
					set_variable = {{ name = spec_lev_record value = 0 }}
				}}
				change_variable = {{ name = spec_lev_record add = spec_lev_record_to }}
			}}
			if = {{
				limit = {{ has_variable = spec_lev_record }}
				set_local_variable = {{ name = spec_lev_record_now value = spec_lev_record_now }}
				if = {{
					limit = {{
						has_variable = spec_lev_record_held
						NOT = {{ var:spec_lev_record_held = local_var:spec_lev_record_now }}
					}}
					remove_modifier = spec_lev_record
					remove_variable = spec_lev_record_held
				}}
				if = {{
					limit = {{
						NOT = {{ has_variable = spec_lev_record_held }}
						local_var:spec_lev_record_now > 0
					}}
					set_variable = {{ name = spec_lev_record_held value = local_var:spec_lev_record_now }}
					add_modifier = {{
						name = spec_lev_record
						multiplier = {{ value = var:spec_lev_record_held multiply = spec_impact }}
					}}
				}}
			}}
"""

# 1.4.0: the Credit Boom (REWARD 0, no smooth or tapered bonus) and Sound Credit (RECORD_BUILD 0) are retired in favour of
# the Credit Network. Their modifiers stay defined, so a save that carries them loads; the monthly pulse takes them off
_BOOM_AT = "\t\t\tset_local_variable = {{ name = spec_lev_now value = {{ value = spec_lev_reward min = spec_lev_bonus_min }} }}\n".replace("{{", "{").replace("}}", "}")
RETIRED = "".join(f"\t\t\tif = {{\n\t\t\t\tlimit = {{ has_variable = {v} }}\n\t\t\t\tremove_modifier = {m}\n\t\t\t\tremove_variable = {v}\n\t\t\t}}\n"
                  for v, m in ((() if BOOM else (("spec_lev_held", "spec_lev_boom"),)) + (() if RECORD else (("spec_lev_record_held", "spec_lev_record"),))))
RETIRED += "" if RECORD else "\t\t\tremove_variable = spec_lev_record\n"
if ON and not BOOM:
    MONTHLY = MONTHLY[:MONTHLY.index(_BOOM_AT)]
    BONUS_END = ""
MONTHLY += ("\t\t\t# the Credit Boom and Sound Credit are gone since 1.4.0: an older save's modifiers come off\n" + RETIRED) if ON and RETIRED else ""

# the Credit Network's leverage: spec_lev as the month's panic check finds it, before a panic's recall (spec_lev_net, set
# just before the panic block), so the network, its cut at a burst and the Carrying Cost read what the engine reads (lev3)
NET_MARK = "\t\t\tset_variable = { name = spec_lev_net value = spec_lev }\n" if NETWORK or CARRY_ON else ""


CARRY_TOL = 0.00025  # a non-whole Loose premium's straight-line stand-in: within this of construction (a quarter step) at rate 1


def carry_value():
    """spec_lev_carry: construction efficiency lost a month (a share) to carrying the leverage. Its form lives here
    alone (the Finance tab shows spec_lev_carry_pct): CARRY per month past CARRY_FROM, plus the Loose premium."""
    pre, hi = "", ""
    if CARRY_HI:
        start = "spec_normal_limit" if CARRY_HI_FROM < 0 else num(CARRY_HI_FROM)
        when = "spec_stance_value = 3" if CARRY_HI_FROM < 0 and not CARRY_ANY else "always = yes"  # -1: the Loose premium
        pre = f"spec_lev_carry_excess = {{\n\tvalue = spec_lev_net_sv\n\tsubtract = {start}\n\tmin = 0\n}}\n\n"
        hi = (f"\tif = {{\n\t\tlimit = {{ {when} }}\n\t\tadd = {{\n{power_lines('spec_lev_carry_excess', CARRY_HI_POW, RUIN, chr(9) * 3, abs_tol=CARRY_TOL / max(CARRY_HI, 1e-9))}"
              f"\t\t\tmultiply = {num(CARRY_HI)}\n\t\t}}\n\t}}\n")
    rate = ""
    if CARRY_RATE:  # the credit rate (RATE): engine.Economies.credit_rate, DESIGN.md 11.1 and 11.2
        calm, am = tuning.get("CENTRE_CALM", 120), tuning.get("AFTER_MONTHS", 0)
        R = RATE
        terms = ((f"\tif = {{\n\t\tlimit = {{ has_variable = spec_conf }}\n\t\tadd = {{\n\t\t\tvalue = 50\n\t\t\tsubtract = var:spec_conf\n"
                  f"\t\t\tmultiply = {num(R['RATE_CONF'] / 50)}\n\t\t}}\n\t}}\n" if R["RATE_CONF"] else "")
                 + (f"\tadd = {{\n\t\tvalue = spec_lax_swing\n\t\tmultiply = {num(-R['RATE_LAX'])}\n\t}}\n" if R["RATE_LAX"] and cycle.ON else "")
                 + (f"\tif = {{\n\t\tlimit = {{ has_variable = spec_panic }}\n\t\tadd = {num(R['RATE_PANIC'])}\n\t}}\n" if R["RATE_PANIC"] else "")
                 # spec_after_m: months since the panic ended (generate.AFTER_TICK), gone at AFTER_MONTHS
                 + (f"\tif = {{\n\t\tlimit = {{ has_variable = spec_after_m NOT = {{ has_variable = spec_panic }} }}\n\t\tadd = {{\n"
                    f"\t\t\tvalue = {num(am)}\n\t\t\tsubtract = var:spec_after_m\n\t\t\tmin = 0\n\t\t\tmultiply = {num(R['RATE_AFTER'] / am)}\n\t\t}}\n\t}}\n"
                    if R["RATE_AFTER"] and am else ""))
        # the Exchange's trust level (centres.TRUST_LV, quarters of CALM): Distrusted, Doubted, Respected, Trusted
        lv = lambda i: f"var:spec_centre_trust >= {num(calm * i / 4)}"
        mult = (1 + R["RATE_TRUST_LO"], 1 + R["RATE_TRUST_LO"] / 2, 1 - R["RATE_TRUST_HI"] / 2, 1 - R["RATE_TRUST_HI"])
        trust = "".join(f"\t{'if' if i == 0 else 'else_if'} = {{\n\t\tlimit = {{ has_variable = spec_centre_trust {'NOT = { ' + lv(1) + ' }' if i == 0 else lv(i)}{' NOT = { ' + lv(i + 1) + ' }' if 0 < i < 3 else ''} }}\n"
                        f"\t\tvalue = {num(mult[i])}\n\t}}\n" for i in range(4))
        pre += (f"spec_lev_carry_rate_mkt = {{\n\tvalue = 1\n{terms}\tmin = {num(R['RATE_MIN'])}\n\tmax = {num(R['RATE_MAX'])}\n}}\n\n"
                f"spec_lev_carry_trust = {{\n\tvalue = 1\n{trust}}}\n\n"
                # in hundredths, as the engine keeps it
                # spec_rate_price: the Bank Rate's share, half at Cheap Money to RATE_PRICE_CRISIS at the Crisis Rate (generate.RATE_PRICE)
                "spec_lev_carry_rate = {\n\tvalue = spec_lev_carry_rate_mkt\n\tmultiply = spec_lev_carry_trust\n\tmultiply = spec_rate_price\n\tmultiply = 100\n\tfloor = yes\n\tdivide = 100\n}\n\n")
        # display only, the Finance tab's Price of Credit tooltip: each market term on its own (RATE_PARTS), as above
        parts = {"conf": f"\tif = {{\n\t\tlimit = {{ has_variable = spec_conf }}\n\t\tadd = {{\n\t\t\tvalue = 50\n\t\t\tsubtract = var:spec_conf\n"
                         f"\t\t\tmultiply = {num(R['RATE_CONF'] / 50)}\n\t\t}}\n\t}}\n" if R["RATE_CONF"] else "",
                 "lax": f"\tadd = {{\n\t\tvalue = spec_lax_swing\n\t\tmultiply = {num(-R['RATE_LAX'])}\n\t}}\n" if R["RATE_LAX"] and cycle.ON else "",
                 "panic": f"\tif = {{\n\t\tlimit = {{ has_variable = spec_panic }}\n\t\tadd = {num(R['RATE_PANIC'])}\n\t}}\n" if R["RATE_PANIC"] else "",
                 "after": (f"\tif = {{\n\t\tlimit = {{ has_variable = spec_after_m NOT = {{ has_variable = spec_panic }} }}\n\t\tadd = {{\n"
                           f"\t\t\tvalue = {num(am)}\n\t\t\tsubtract = var:spec_after_m\n\t\t\tmin = 0\n\t\t\tmultiply = {num(R['RATE_AFTER'] / am)}\n\t\t}}\n\t}}\n"
                           if R["RATE_AFTER"] and am else "")}
        assert "".join(parts.values()) == terms, "the tooltip's terms are the rate's"
        pre += "".join(f"spec_rate_part_{k} = {{\n\tvalue = 0\n{t}}}\n\n" for k, t in parts.items() if t)
        rate = "\tmultiply = spec_lev_carry_rate\n"
    return pre + f"spec_lev_carry = {{\n\tvalue = spec_lev_net_sv\n\tsubtract = {num(CARRY_FROM)}\n\tmin = 0\n\tmultiply = {num(CARRY)}\n{hi}\tmin = 0\n{rate}}}"


def net_values():
    """The Credit Network's and the Carrying Cost's script values. The network is kept in tenths of a percent."""
    out = []
    if NETWORK or CARRY_ON:
        out.append("spec_lev_net_sv = {\n\tvalue = 0\n\tif = {\n\t\tlimit = { has_variable = spec_lev_net }\n\t\tvalue = var:spec_lev_net\n\t}\n}")
    if NETWORK:
        xs = [0, *NET_NODES]
        acc = lambda vals, k: [max([0, *vals][:i + 1]) * k for i in range(len(vals) + 1)]  # never falling with leverage
        out += [f"spec_lev_net_clip = {{\n\tvalue = spec_lev_net_sv\n\tmin = 0\n\tmax = {NET_NODES[-1]}\n}}",
                # the network's target at this leverage, in tenths of a percent, and its compounding a calm month
                f"spec_credit_net_to = {{\n{piecewise('spec_lev_net_clip', xs, acc(NET_U, 1 / NET_STEP))}}}",
                f"spec_credit_net_rate = {{\n{piecewise('spec_lev_net_clip', xs, acc(NET_R, 1))}}}",
                f"spec_lev_net_stress = {{\n\tvalue = spec_lev_net_sv\n\tsubtract = {num(RISK)}\n\tdivide = {num(RUIN - RISK)}\n\tmin = 0\n\tmax = 1\n}}",
                # the share a panic's start takes, at the leverage it starts at
                f"spec_net_cut_share = {{\n\tvalue = {num(NET_CUT)}\n"
                + (f"\tadd = {{\n{power_lines('spec_lev_stress', NET_CUT_POW, 1, chr(9) * 2)}\t\tmultiply = {num(NET_CUT_STRESS)}\n\t}}\n" if NET_CUT_STRESS else "")
                + "\tmin = 0\n\tmax = 1\n}",
                f"spec_net_burst_share = {{\n\tvalue = spec_lev_net_stress\n\tmultiply = {num(NET_BURST)}\n\tmin = 0\n\tmax = 1\n}}",
                # for the tab, in percent: the network now (its modifier), and its target at this month's leverage
                "spec_credit_net_pct = {\n\tvalue = 0\n\tif = {\n\t\tlimit = { has_variable = spec_credit_net_held }\n"
                f"\t\tvalue = var:spec_credit_net_held\n\t\tmultiply = {NET_STEP * 100:g}\n\t\tmultiply = spec_impact\n\t}}\n}}",
                f"spec_credit_net_to_pct = {{\n\tvalue = spec_credit_net_to\n\tmultiply = {NET_STEP * 100:g}\n\tmultiply = spec_impact\n}}",
                f"spec_credit_net_cut_pct = {{\n\tvalue = spec_net_cut_share\n\tmultiply = 100\n}}",
                # display only: what the network would keep if a panic began now (the Credit block's ghost), and the bar's scale
                "spec_credit_net_kept_pct = {\n\tvalue = 1\n\tsubtract = spec_net_cut_share\n\tmultiply = spec_credit_net_pct\n}",
                "spec_credit_net_bar_top = {\n\tvalue = spec_credit_net_pct\n\tmin = spec_credit_net_to_pct\n\tmin = 0.1\n}"]
    if CARRY_ON:
        out += [carry_value(),
                "spec_lev_carry_pct = {\n\tvalue = 0\n\tif = {\n\t\tlimit = { has_variable = spec_lev_carry_held }\n"
                f"\t\tvalue = var:spec_lev_carry_held\n\t\tmultiply = {NET_STEP * 100:g}\n\t\tmultiply = spec_impact\n\t}}\n}}"]
    return out + DEAR_VALUE


def _held(var, held, mod, steps):
    """The modifier `mod` at `steps` whole steps (a script value), re-added only when the steps change."""
    return (f"\t\t\tset_local_variable = {{ name = {held}_now value = {{ {steps} }} }}\n"
            f"\t\t\tif = {{\n\t\t\t\tlimit = {{\n\t\t\t\t\thas_variable = {held}\n\t\t\t\t\tNOT = {{ var:{held} = local_var:{held}_now }}\n\t\t\t\t}}\n"
            f"\t\t\t\tremove_modifier = {mod}\n\t\t\t\tremove_variable = {held}\n\t\t\t}}\n"
            f"\t\t\tif = {{\n\t\t\t\tlimit = {{\n\t\t\t\t\tNOT = {{ has_variable = {held} }}\n\t\t\t\t\tlocal_var:{held}_now > 0\n\t\t\t\t}}\n"
            f"\t\t\t\tset_variable = {{ name = {held} value = local_var:{held}_now }}\n"
            f"\t\t\t\tadd_modifier = {{\n\t\t\t\t\tname = {mod}\n\t\t\t\t\tmultiplier = {{ value = var:{held} multiply = spec_impact }}\n\t\t\t\t}}\n\t\t\t}}\n")


# the monthly pulse, after the panic block (engine.Economies.net_month): the network keeps 1 - NET_DECAY, then in a calm
# month closes on its target and compounds; a burst this month cuts it (a panic's start cut it in on_panic); then the
# network's and the Carrying Cost's modifiers in whole steps, felt from now
NET_MONTHLY = "" if not NETWORK else (
    "\t\t\t# the Credit Network (leverage.NETWORK)\n"
    "\t\t\tif = {\n\t\t\t\tlimit = { NOT = { has_variable = spec_credit_net } }\n\t\t\t\tset_variable = { name = spec_credit_net value = 0 }\n\t\t\t}\n"
    f"\t\t\tset_variable = {{ name = spec_credit_net value = {{ value = var:spec_credit_net multiply = {num(1 - NET_DECAY)} }} }}\n"
    "\t\t\tif = {\n\t\t\t\tlimit = {\n\t\t\t\t\tNOT = { has_variable = spec_panic }\n\t\t\t\t\tNOT = { has_variable = spec_crunch }\n\t\t\t\t}\n"
    "\t\t\t\tset_local_variable = { name = spec_net_gap value = { value = spec_credit_net_to subtract = var:spec_credit_net } }\n"
    f"\t\t\t\tif = {{\n\t\t\t\t\tlimit = {{ local_var:spec_net_gap < 0 }}\n\t\t\t\t\tset_local_variable = {{ name = spec_net_gap value = {{ value = local_var:spec_net_gap multiply = {num(NET_DOWN)} }} }}\n\t\t\t\t}}\n"
    f"\t\t\t\tset_variable = {{ name = spec_credit_net value = {{ value = var:spec_credit_net add = {{ value = local_var:spec_net_gap multiply = {num(NET_GAIN)} }}"
    f" add = {{ value = var:spec_credit_net multiply = spec_credit_net_rate multiply = {{ value = 1 subtract = {{ value = var:spec_credit_net divide = {num(NET_CAP / NET_STEP)} }} }} }} min = 0 }} }}\n"
    "\t\t\t}\n"
    "\t\t\tif = {\n\t\t\t\tlimit = { has_local_variable = spec_burst_now }\n"
    "\t\t\t\tset_variable = { name = spec_credit_net value = { value = 1 subtract = spec_net_burst_share multiply = var:spec_credit_net } }\n\t\t\t}\n"
    + _held("spec_credit_net", "spec_credit_net_held", "spec_credit_net_mod",
            f"value = var:spec_credit_net{' multiply = ' + num(1 - NET_BOOM_SHARE) if NET_BOOM else ''} floor = yes min = 0"))
# NET_BOOM: the booming industries' part, each by its Boom Construction steps this month (cycle's spec_bbv_<group>).
# cycle._GROUPS is filled once generate has read the buildings, after this module loads: these are functions


def boom_groups():
    """The industry groups the network's booming part goes to (cycle's, once filled), none without NET_BOOM."""
    return list(cycle._GROUPS) if NETWORK and NET_BOOM else []


def net_monthly():
    """NET_MONTHLY, then the network's part on booming industries (generate.monthly, after the panic block)."""
    return NET_MONTHLY + ("" if not boom_groups() else "\t\t\t# the Credit Network's part on booming industries (NET_BOOM)\n" + "".join(
    f"\t\t\tif = {{\n\t\t\t\tlimit = {{ NOT = {{ has_variable = spec_bbv_{grp} }} }}\n\t\t\t\tset_variable = {{ name = spec_bbv_{grp} value = 0 }}\n\t\t\t}}\n"
    + _held(f"spec_net_bg_{grp}", f"spec_net_bg_{grp}", f"spec_credit_net_bg_{grp}",
            f"value = var:spec_credit_net multiply = {num(NET_BOOM_SHARE * NET_BOOM_X)} multiply = var:spec_bbv_{grp} floor = yes min = 0")
        for grp in boom_groups()))


def boom_vars():
    return [f"spec_net_bg_{grp}" for grp in boom_groups()]


def boom_shut():
    return "".join(f"\tif = {{\n\t\tlimit = {{ has_modifier = spec_credit_net_bg_{grp} }}\n\t\tremove_modifier = spec_credit_net_bg_{grp}\n\t}}\n" for grp in boom_groups())


def boom_loc():
    return "".join(f' spec_credit_net_bg_{grp}: "Credit Network"\n spec_credit_net_bg_{grp}_desc: "$spec_credit_net_mod_desc$ Part of it goes to the industries booming now."\n'
                   for grp in boom_groups())
NET_MONTHLY += "" if not CARRY_ON else ("\t\t\t# the Carrying Cost (leverage.carry_value)\n"
                                        + _held("spec_lev_carry", "spec_lev_carry_held", "spec_lev_carry_mod", f"value = spec_lev_carry multiply = {num(1 / NET_STEP)} floor = yes min = 0"))
# the Finance tab's readout: how fast the network and the debt service are moving, each an average of its monthly change
# in points (DEAR_KEEP of the last), and the warning "Credit is getting expensive" while debt service grows by DEAR_FROM
# points a month or more faster than the network (spec_credit_dear)
DEAR_KEEP, DEAR_FROM = tuning.get("CREDIT_DEAR_KEEP", 0.8), tuning.get("CREDIT_DEAR_FROM", 0.02)
_trend = lambda name, now: (f"\t\t\tset_variable = {{ name = spec_{name}_trend value = {{ value = 0 if = {{ limit = {{ has_variable = spec_{name}_trend }} value = var:spec_{name}_trend }} "
                            f"multiply = {num(DEAR_KEEP)} add = {{ value = {now} subtract = var:spec_{name}_last multiply = {num(1 - DEAR_KEEP)} }} }} }}\n")
NET_MONTHLY += "" if not (NETWORK and CARRY_ON) else (
    "\t\t\t# the tab's readout: the network's and the debt service's monthly change, averaged\n"
    "\t\t\tif = {\n\t\t\t\tlimit = { has_variable = spec_net_last has_variable = spec_carry_last }\n"
    + _trend("net", "spec_credit_net_pct").replace("\t\t\tset", "\t\t\t\tset") + _trend("carry", "spec_lev_carry_pct").replace("\t\t\tset", "\t\t\t\tset") + "\t\t\t}\n"
    "\t\t\tset_variable = { name = spec_net_last value = spec_credit_net_pct }\n"
    "\t\t\tset_variable = { name = spec_carry_last value = spec_lev_carry_pct }\n")
DEAR_VALUE = [] if not (NETWORK and CARRY_ON) else [
    "spec_credit_net_effect = {\n\tvalue = spec_credit_net_pct\n\tsubtract = spec_lev_carry_pct\n}",
    # 1: debt service is growing faster than the network (the tab's warning)
    f"spec_credit_dear = {{\n\tvalue = 0\n\tif = {{\n\t\tlimit = {{\n\t\t\thas_variable = spec_net_trend\n\t\t\thas_variable = spec_carry_trend\n"
    f"\t\t\tvar:spec_carry_trend >= {num(DEAR_FROM)}\n\t\t\tvar:spec_carry_trend > spec_net_trend_dear\n\t\t}}\n\t\tvalue = 1\n\t}}\n}}",
    f"spec_net_trend_dear = {{\n\tvalue = {num(DEAR_FROM)}\n\tif = {{\n\t\tlimit = {{ has_variable = spec_net_trend }}\n\t\tadd = var:spec_net_trend\n\t}}\n}}"]


# in spec_start_panic, before the recall: a panic breaks the network, as much as spec_net_cut_share at this leverage
NET_ON_PANIC = "" if not NETWORK else ("\tif = {\n\t\tlimit = { has_variable = spec_credit_net }\n"
                                       "\t\tset_variable = { name = spec_credit_net value = { value = 1 subtract = spec_net_cut_share multiply = var:spec_credit_net } }\n\t}\n")


# the panic's limit in the monthly pulse
def panic_limit(panic):
    return "spec_panic_at" if ON else f"{panic}"


def near_limit(near):
    return "spec_near_at" if ON else f"{near}"


NO_CREDIT = "" if not ON else "\t\t\t\t\tspec_crunch_lend > 0\n\t\t\t\t\tvar:spec_conf >= spec_panic_at\n"


# in spec_start_panic, before the debt is touched
def panic_to(panic):
    """The confidence a panic sets: at most PANIC_SET (1.4.0), else just under the Panic line."""
    return PANIC_SET if PANIC_SET >= 0 else round(panic - 0.1, 4)


def on_panic(panic):
    to = panic_to(panic)
    drop = f"var:spec_conf > {num(to)}" if PANIC_SET >= 0 else f"var:spec_conf >= {panic}"
    return "" if not ON else f"""	# a panic that starts high up still falls to the bottom, and the tab shows the fall (PANIC_SET: to at most that)
	if = {{
		limit = {{ {drop} }}
		set_variable = {{ name = spec_c_drop value = {{ value = {num(to)} subtract = var:spec_conf }} }}
		change_variable = {{ name = spec_c_total add = var:spec_c_drop }}
		set_variable = {{ name = spec_conf value = {num(to)} }}
		if = {{
			limit = {{ has_variable = spec_hist1 }}
			set_variable = {{ name = spec_hist1 value = var:spec_conf }}
		}}
	}}
{NET_ON_PANIC}{BONUS_END}	if = {{
		limit = {{ spec_crunch_if > 0 }}
		if = {{
			limit = {{ has_variable = spec_crunch }}
			remove_modifier = spec_credit_crunch_v2
		}}
		# the bailout's button comes back only for Bad Debts larger than the ones it bought up
		if = {{
			limit = {{ spec_crunch_if > spec_crunch_sv }}
			remove_variable = spec_bailed
		}}
		set_variable = {{ name = spec_crunch value = spec_crunch_if }}
		if = {{
			limit = {{ NOT = {{ has_variable = spec_crunch_bite }} }}
			set_variable = {{ name = spec_crunch_bite value = 0 }}
		}}
		{BITE}
	}}
"""


def panic_event_loc(root, keys):
    """The panic event's paragraph on Bad Debts, and each text with it: the texts themselves stay as translated."""
    if not ON:
        return ""
    line = (f"The boom's loans have gone bad. Over the coming months [concept_spec_bad_debts] will cut [concept_throughput] by #N [{root}.ScriptValue('spec_crunch_tp_full_pct')|1]%#!, then fade, clearing in "
            f"#v [{root}.ScriptValue('spec_crunch_months')|0]#! months. Banks will lend less while they last, and #v Lend to the Banks#! will not clear them.")
    return f' spec_markets.2.bad_debts: "{line}"\n' + "".join(f' {k}_bad: "${k}$\\n\\n$spec_markets.2.bad_debts$"\n' for k in keys)


# in spec_start_panic, after the clawback: the debt falls by what was called back (spec_recall_requested, the share set by
# Lending Standards); what the pool couldn't pay of it, the banks lose. Was always half, whatever was called (user, 2026-11-19)
def after_clawback(clawback):
    kept = f"{{ value = 1 subtract = {{ value = var:spec_recall_lax multiply = {clawback:g} }} min = 0 }}"
    return "" if not ON else (f"\tset_variable = {{ name = spec_debt value = {{ value = var:spec_recall_balance subtract = var:spec_recall_requested min = 0 }} }}\n"
                              f"\tif = {{\n\t\tlimit = {{ has_variable = spec_lev_old }}\n\t\tset_variable = {{ name = spec_lev_old value = {{ value = var:spec_lev_old multiply = {kept} }} }}\n\t}}\n")


# the monthly pulse, before the runoff comes off the debt: the old loans shrink in step with it
ON_REPAY = "" if not ON else ("\t\t\tif = {\n\t\t\t\tlimit = {\n\t\t\t\t\thas_variable = spec_lev_old\n\t\t\t\t\tvar:spec_debt > 0\n\t\t\t\t}\n"
                              "\t\t\t\tset_variable = { name = spec_lev_old value = { value = var:spec_debt subtract = local_var:spec_runoff divide = var:spec_debt multiply = var:spec_lev_old } }\n\t\t\t}\n")


# when a Mania fires, and each month in the AI's rules
FEVER_ROLL = "" if not ON else "\t\t\t\tif = {\n\t\t\t\t\tlimit = { is_player = no }\n\t\t\t\t\tspec_ai_temper = yes\n" + "".join(
    f"\t\t\t\t\tif = {{\n\t\t\t\t\t\tlimit = {{ var:spec_temper = {t} }}\n\t\t\t\t\t\trandom = {{\n\t\t\t\t\t\t\tchance = {v}\n\t\t\t\t\t\t\tset_variable = spec_ai_fever\n\t\t\t\t\t\t}}\n\t\t\t\t\t}}\n"
    for t, v in FEVER.items()) + "\t\t\t\t}\n"
FEVER_END = "" if not ON else ("\t\t\t\tif = {\n\t\t\t\t\tlimit = {\n\t\t\t\t\t\thas_variable = spec_ai_fever\n\t\t\t\t\t\tOR = {\n"
                               "\t\t\t\t\t\t\tNOT = { has_variable = spec_mania }\n\t\t\t\t\t\t\thas_variable = spec_panic\n\t\t\t\t\t\t}\n\t\t\t\t\t}\n"
                               "\t\t\t\t\tremove_variable = spec_ai_fever\n\t\t\t\t}\n")


# in the burst, before it takes confidence (generate.py): what confidence can't absorb, the lenders lose. A point of Bad
# Debts in legacy units for each point of burst past confidence, converted to the active point size (was nothing past
# full). spec_xs_bad lasts the month, so a panic starting this month adds its leverage Bad Debts on top (spec_crunch_if)
# with a burst cap of its own (BURST_MAX_KEY), a burst lifts the total to no more than that, and Bad Debts above it stay
BURST_TOP = f"{{ value = {num(BURST_MAX)} min = spec_crunch_sv }}" if BURST_MAX_KEY > 0 else f"{CRUNCH_MAX}"
# the Credit Network reads the month's burst after the panic block (NET_MONTHLY)
BURST_MARK = "                set_local_variable = { name = spec_burst_now value = 1 }\n" if NETWORK else ""
ON_BURST = "" if not ON else BURST_MARK + f"""                set_variable = {{ name = spec_xs_bad value = {{ value = var:spec_heat multiply = spec_burst_per_heat multiply = spec_nx_burst subtract = var:spec_conf multiply = spec_nx_bad multiply = {POINT_SCALE:g} max = {num(BURST_MAX)} }} }}
                if = {{
                    limit = {{ var:spec_xs_bad > 0 }}
                    set_local_variable = {{ name = burst_debts value = {{ value = spec_crunch_sv add = var:spec_xs_bad max = {BURST_TOP} }} }}
                    if = {{
                        limit = {{ local_var:burst_debts > spec_crunch_sv }}
                        remove_variable = spec_bailed
                    }}
                    if = {{
                        limit = {{ NOT = {{ has_variable = spec_crunch }} }}
                        set_variable = {{ name = spec_crunch_bite value = 0 }}
                    }}
                    set_variable = {{ name = spec_crunch value = local_var:burst_debts }}
                }}
                else = {{
                    remove_variable = spec_xs_bad
                }}
"""
# the monthly pulse, each after its neighbour in generate.py
CLEAR_DROP = "" if not ON else "\t\t\tremove_variable = spec_c_drop\n\t\t\tremove_variable = spec_xs_bad\n"
AFTER_PANIC = "" if not ON else "\t\t\t\tif = {\n\t\t\t\t\tlimit = { has_variable = spec_c_drop }\n\t\t\t\t\tspec_pick_driver = yes\n\t\t\t\t}\n"
# no credit, for the tab's previews
BLOCKED = ("OR = { has_variable = spec_panic spec_crunch_lend <= 0 has_modifier = spec_ld_crash AND = { has_variable = spec_conf var:spec_conf < spec_panic_at } }"
           if ON else "OR = { has_variable = spec_panic has_modifier = spec_ld_crash }")
# the panic event's texts: (key suffix, extra trigger), the first that fits wins
PANIC_DESCS = [("_bad", "has_variable = spec_crunch"), ("", "")] if ON else [("", "")]
# in spec_shut_down
SHUT_DOWN = "" if not ON else "".join(f"\tif = {{\n\t\tlimit = {{ has_modifier = {m} }}\n\t\tremove_modifier = {m}\n\t}}\n" for m in ("spec_lev_boom", "spec_credit_crunch", "spec_credit_crunch_v2", "spec_lev_record",
                                                                                                                                                 *(("spec_credit_net_mod",) if NETWORK else ()), *(("spec_lev_carry_mod",) if CARRY_ON else ())))  # and boom_shut()
# the bank bailout: Bad Debts cut by BAILOUT_CUT at a treasury cost of BAILOUT_COST x points squared of GDP. Worst case, 40 points
# halved, about 5% of GDP: more than a rescue (2%), as the state takes over losses rather than lending through a panic. Squared, as
# small Bad Debts were dear for what they cut (10 points cost 1.25%, now 0.3%)
BAILOUT_CUT, BAILOUT_COST = tuning.get("LEV_BAILOUT_CUT", 0.5), tuning.get("LEV_BAILOUT_COST", 0.00003)
BAILOUT_VALUES = [] if not ON else [
    # in two steps: the engine reads no 3e-05, and too many decimals lose precision
    f"spec_bailout_share = {{\n\tvalue = spec_crunch_sv\n\tmultiply = spec_crunch_sv\n\tmultiply = {BAILOUT_COST * 100:g}\n\tdivide = 100\n}}",
    "spec_bailout_cost = {\n\tvalue = gdp\n\tmultiply = spec_bailout_share\n\tdivide = 1000\n\tround = yes\n\tmultiply = 1000\n\tmin = 1000\n}",
    months("spec_bailout_months", 1 - BAILOUT_CUT),
]


def bailout_effect(igs):
    """The effect, its cost and the interest groups' anger shown as plain lines, the cut itself as one line."""
    return "" if not ON else f"""# the bank bailout, once per spell of Bad Debts, from the market tab
spec_bailout = {{
	hidden_effect = {{ {MIGRATE_CALL} }}
	custom_tooltip = spec_bailout_fx_tt
	custom_tooltip = {{
		text = spec_bailout_cost_tt
		add_treasury = {{ value = spec_bailout_cost multiply = -1 }}
	}}
{igs}	hidden_effect = {{
		# the button's tooltip previews this effect even with no Bad Debts: read nothing that is unset
		if = {{
			limit = {{ has_variable = spec_crunch has_variable = spec_crunch_bite }}
			remove_modifier = spec_credit_crunch_v2
			set_variable = {{ name = spec_crunch value = {{ value = var:spec_crunch multiply = {1 - BAILOUT_CUT:g} }} }}
			if = {{
				limit = {{ var:spec_crunch_bite > var:spec_crunch }}
				set_variable = {{ name = spec_crunch_bite value = var:spec_crunch }}
			}}
			add_modifier = {{
				name = spec_credit_crunch_v2
				multiplier = {{ value = var:spec_crunch_bite multiply = spec_impact }}
			}}
		}}
		set_variable = spec_bailed
{cycle.rescued(2)}	}}
}}

"""


BAILOUT_SGUI = "" if not ON else """spec_sgui_bailout = {
	scope = country
	is_valid = { spec_can_bailout = yes }
	effect = { spec_bailout = yes }
}
"""
BAILOUT_TRIGGER = "" if not ON else """spec_can_bailout = {
	custom_tooltip = {
		text = spec_bailout_debts_tt
		has_variable = spec_crunch
	}
	has_technology_researched = banking
	in_default = no
	custom_tooltip = {
		text = spec_bailed_tt
		NOT = { has_variable = spec_bailed }
	}
}
"""
ROOT = "ROOT.GetCountry.MakeScope"
RECORD_LOC = (' spec_lev_record: "Sound Credit"\n spec_lev_record_desc: "Retired in 1.4.0, the [concept_spec_credit_network] took its place."\n'
              if not RECORD else '')  # retired: its modifier is still defined, for older saves
RECORD_LOC = RECORD_LOC or (
    ' spec_lev_record: "Sound Credit"\n'
    f' spec_lev_record_desc: "Years of well-run borrowing have built lasting faith in the country\'s credit, so builders finish sooner. In calm years it grows'
    f' slowly toward #P {RECORD_BUILD * 100:+.2g}%#! construction efficiency for each month of [concept_spec_leverage]'
    + (f', and #P {RECORD_BUILD * (1 + RECORD_PAST) * 100:+.2g}%#! for each month past #v {RECORD_FROM:g}#!.' if RECORD_PAST else '.') +
    ' Panics and [concept_spec_bad_debts] wear it away, and the deeper the [concept_spec_leverage], the faster it goes."\n')
FULL_TEXT = " and ".join(t for t in ((f"#P {TP_FULL * 100:+g}%#! [concept_throughput]" if TP_FULL else ""),
                                      (f"#P {INV_FULL * 100:+g}%#! investment" if INV_FULL else "")) if t)
TAPER_TEXT = "" if not TAPERED else (
    f"Each month of [concept_spec_leverage] adds #P {REWARD * 100:+g}%#! [concept_throughput], up to #P {boom_pct(REWARD_MAX):+g}%#! at #v {REWARD_MAX:g}#! months"
    + (f", then #P {TAPER * 100:+g}%#! more each month up to #P {boom_pct(RUIN):+g}%#! at #v {RUIN:g}#!." if TAPER else "."))
BOOM_DESC = "Retired in 1.4.0, the [concept_spec_credit_network] took its place." if not BOOM else f"Borrowed money keeps the works busy. {TAPER_TEXT}" if TAPERED else (
            f"Borrowed money keeps the works busy{' and the investors building' if INV_FULL else ''}. The more [concept_spec_leverage],"
             f" the bigger the bonus, up to {FULL_TEXT} at #v {RUIN:g}#! months.{' The first months add the most.' if CURVE < 1 else ''}"
             if SMOOTH else f"Borrowed money keeps the works busy, adding #P {REWARD * 100:+g}%#! [concept_throughput] for each whole month"
             f" of [concept_spec_leverage], up to #P {REWARD * REWARD_MAX * 100:+g}%#!")
pct = lambda x, d=1: f"{round(x * 100, d):g}%"
# 2026-11-29 the user: written for a player who knows nothing of the model, short; the exact rule lives in the tuner
NET_TEXT = "" if not NETWORK else (
    "Banks, contractors and railway companies grow up around a [concept_country] that borrows in calm years, and its builders work faster. "
    f"The more [concept_spec_leverage], the bigger the network gets, up to #P +{pct(NET_CAP, 0)}#! construction efficiency."
    + (f" A share of it goes to the industries booming now." if NET_BOOM else "")
    + "\\n\\nA [concept_spec_financial_panic] breaks part of it, more the higher the [concept_spec_leverage]. "
    "Once borrowing stops, it fades slowly over many years.")
CARRY_TEXT = "" if not CARRY_ON else (
    "Servicing the country's debts ties up builders and money, "
    + (f"#N -{pct(CARRY, 1)}#! construction efficiency for each month of [concept_spec_leverage] past #v {CARRY_FROM:g}#!" if CARRY else "")
    + (((", and " if CARRY else "") if CARRY_ANY else ", and under [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_loose$')] credit " if CARRY else "under [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_loose$')] credit ")
       + f"#N -{pct(CARRY_HI, 1)}#! for the first month past what the [Concept('concept_spec_credit_policy','$concept_spec_credit_policy_normal$')] would lend, {'and as much again for each month more' if CARRY_HI_POW == 1 else 'rising with the square of the months past it' if CARRY_HI_POW == 2 else f'rising steeply with the months past it (to the power #v {CARRY_HI_POW:.1f}#!)'}"
       if CARRY_HI and CARRY_HI_FROM < 0 else f", and #N -{pct(CARRY_HI, 1)}#! more for each month past #v {CARRY_HI_FROM:g}#!" if CARRY_HI else "") + ".")
NET_LOC = ("" if not NETWORK else f' spec_credit_net_mod: "Credit Network"\n spec_credit_net_mod_desc: "{NET_TEXT}"\n'
           ' concept_spec_credit_network: "Credit Network"\n'
           f' concept_spec_credit_network_desc: "{NET_TEXT}"\n') + (  # and boom_loc()
           "" if not CARRY_ON else f' spec_lev_carry_mod: "Carrying Cost"\n spec_lev_carry_mod_desc: "{CARRY_TEXT}"\n')
LOC = "" if not ON else f"""{NET_LOC} spec_lev_boom: "Credit Boom"
 spec_bailout_fx_tt: "[concept_spec_bad_debts] fall by #P {BAILOUT_CUT:.0%}#!, clearing in #v [{ROOT}.ScriptValue('spec_bailout_months')|0]#! months instead of #v [{ROOT}.ScriptValue('spec_crunch_months')|0]#!"
 spec_bailout_cost_tt: "[concept_treasury] #N -@money![{ROOT}.ScriptValue('spec_bailout_cost')|D]#!, about #v [{ROOT}.ScriptValue('spec_bailout_share')|%0]#! of [concept_gdp]"
 spec_bailout_debts_tt: "There are [concept_spec_bad_debts] to clear"
 spec_bailed_tt: "The state has not bought up bad loans since these [concept_spec_bad_debts] began"
 spec_lev_boom_desc: "{BOOM_DESC}"
{RECORD_LOC} spec_credit_crunch_v2: "$spec_credit_crunch$"
 spec_credit_crunch_v2_desc: "$spec_credit_crunch_desc$"
 spec_credit_crunch: "Bad Debts"
 spec_credit_crunch_desc: "The banks are still counting their losses from the last boom. They lend #N less#! the more there is, and nothing while it is past what [concept_spec_lending_standards] allow.\\n#v Lend to the Banks#! does not clear it\\n#v Buy Up Bad Loans#! clears {BAILOUT_CUT:.0%} of it, once while it lasts"
"""
# the AI buys up bad loans too, borrowing what its gold lacks as a player does; about one month in seven while it can
AI_BAILOUT_CHANCE = tuning.get("AI_BAILOUT_CHANCE", 15)
AI_BAILOUT = "" if not ON else """				if = {
					limit = {
						spec_can_bailout = yes
						scaled_debt < 0.6
						NOT = { spec_nearly_broke = yes }
						}
					random = {
						chance = """ + str(AI_BAILOUT_CHANCE) + """
						spec_bailout = yes
					}
				}
"""
# the LOG line's own values, for generate.log_values: a log build only
LOG_VALUES = [] if not ON else ["spec_log_fever = {\n\tvalue = 0\n\tif = {\n\t\tlimit = { has_variable = spec_ai_fever }\n\t\tvalue = 1\n\t}\n}",
                                "spec_log_pop = {\n\tvalue = total_population\n}"]
LOG = "" if not ON else " fever=[THIS.ScriptValue('spec_log_fever')] lev=[THIS.ScriptValue('spec_lev')] crunch=[THIS.ScriptValue('spec_crunch_sv')] bite=[THIS.ScriptValue('spec_crunch_bite_sv')] adj=[THIS.ScriptValue('spec_lev_adj')] fade=[THIS.ScriptValue('spec_lev_fade_sv')] pop=[THIS.ScriptValue('spec_log_pop')]"


if __name__ == "__main__":
    import generate
    got = {}
    generate.write = lambda rel, text: got.setdefault(rel, text)  # values() writes its file: keep it here instead
    generate.values()
    sv = got["common/script_values/spec_values.txt"]
    assert not __import__("re").search(r"\de-\d", sv), "the engine reads no scientific notation"
    for s in (MONTHLY, on_panic(30), limit(), BLOCKED, *values(30, 40)):
        assert s.count("{") == s.count("}"), s
    if ON:
        assert limit().split("\n\n")[0].rstrip().endswith(f"max = {RUIN}\n}}"), "the credit limit stops at the ruin line"
        crunch_if = next(v for v in values(30, 40) if v.startswith("spec_crunch_if"))
        assert crunch_if.count("spec_crunch_stress") == 1, "Bad Debts grow with stress, not stress squared"
        assert "spec_panic_at" in NO_CREDIT and "spec_ld_crash" in BLOCKED and "spec_panic_at" in BLOCKED
        # Bad Debts cut lending gradually: the rate carries the factor, and only a full stop blocks it
        assert "has_variable = spec_crunch" not in NO_CREDIT + BLOCKED and CREDIT.strip() in sv[sv.index("spec_credit_rate = {"):][:200]
        # the income average holds through a panic or Bad Debts; no lending this month, no bigger bonus
        assert MONTHLY.index("NOT = {{ has_variable = spec_crunch }}".replace("{{", "{").replace("}}", "}")) < MONTHLY.index("spec_lev_avg value = spec_lev_avg_next")
        assert (not BOOM or "local_var:spec_lent <= 0" in MONTHLY) and "name = spec_lent value = var:spec_credit_given" in generate.monthly(False)
        # the bailout re-arms only for bigger Bad Debts, and costs points squared: 40 points 4.8% of GDP, 10 points 0.3%
        assert "limit = { spec_crunch_if > spec_crunch_sv }\n\t\t\tremove_variable = spec_bailed" in on_panic(30)
        assert tuning.get("LEV_BAILOUT_COST", None) is not None or (abs(40 ** 2 * BAILOUT_COST - 0.048) < 1e-9 and abs(10 ** 2 * BAILOUT_COST - 0.003) < 1e-9)
        # Bad Debts fade only once felt in full: they peak at the size shown, and last the months shown (MONTHLY's order: fade, then bite)
        assert "var:spec_crunch_bite >= var:spec_crunch" in MONTHLY and MONTHLY.index("subtract = spec_crunch_fade") < MONTHLY.index("spec_crunch_bite add")
        import math
        for c, b0, f in ((40, 3, CRUNCH_FADE), (22, 3, CRUNCH_FADE), (40, 3, CRUNCH_FADE_TIGHT), (10, 10, CRUNCH_FADE), (13, 30, CRUNCH_FADE)):
            left, b, n = c, min(b0, c), 0
            peak = b
            while left > 0:
                if b >= left:
                    left -= f
                b, n = min(b + CRUNCH_RAMP, left), n + 1
                peak = max(peak, b)
            assert peak == c and n == math.ceil(max(c - b0, 0) / CRUNCH_RAMP) + math.ceil(c / f), (c, b0, n)
        # the lasting reward: built only in calm months with the bonus held, worn away in a panic or Bad Debts, never below 0
        assert not RECORD or (MONTHLY.index("multiply = spec_lev_record_keep") < MONTHLY.index("add = spec_lev_record_to")
                              and "min = 0\n}" in next(v for v in values(30, 40) if v.startswith("spec_lev_record_keep")))
        # retired (1.4.0): never added, and an older save's taken off
        assert RECORD or ("name = spec_lev_record\n" not in MONTHLY and "remove_modifier = spec_lev_record\n" in MONTHLY)
        assert BOOM or ("name = spec_lev_boom\n" not in MONTHLY and "remove_modifier = spec_lev_boom\n" in MONTHLY)
        # the Credit Network: decay, then growth in calm months, then a burst's cut; a panic's cut in on_panic, before the recall
        assert not NETWORK or (NET_MONTHLY.index("multiply = " + num(1 - NET_DECAY)) < NET_MONTHLY.index("spec_net_gap") < NET_MONTHLY.index("spec_burst_now")
                               and "spec_net_cut_share" in on_panic(30) and NET_MARK and BURST_MARK in ON_BURST)
        assert abs(panic_rise(RUIN) - PANIC_SPAN - PANIC_AT_TOP) < 1e-9 and panic_rise(RISK) == 0
        assert all(s in "\n".join(values(30, 40)) for s in ("spec_crunch_months = {\n\tvalue = spec_crunch_sv\n\tsubtract = spec_crunch_bite_sv", "divide = spec_crunch_fade"))
    # credit: confidence's share capped at CREDIT_FLOW_MAX, then the rate, then the ceiling and the room against leverage's income
    credit = sv[sv.index("spec_credit = {"):]
    credit = credit[:credit.index("\n}") + 2]
    order = [f"max = {generate.CREDIT_FLOW_MAX}", "multiply = spec_pool_month", "multiply = spec_credit_rate", "max = spec_credit_ceiling", "max = spec_credit_room"]
    assert [credit.index(o) for o in order] == sorted(credit.index(o) for o in order), credit
    assert ("value = spec_lev_income" if ON else "value = spec_pool_month") in sv[sv.index("spec_credit_room = {"):][:60]
    # the runoff comes off in full, the pool pays what it holds
    assert "subtract = local_var:spec_runoff" in generate.monthly(False) and "spec_credit_repay = {\n\tvalue = spec_credit_runoff\n\tmax = investment_pool" in sv
    print("leverage ok")
