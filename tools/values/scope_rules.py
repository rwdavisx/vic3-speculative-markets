"""Why each value that moves the game's rules leaves the simulator's results unchanged: tools/values/scope.json.

py -3 -B tools/values/scope_rules.py     inventory.json's "game only" values -> scope.json, each with a kind and a reason

Kinds:
  logged   the simulator takes what it does from a game's log instead (a replayed input)
  outside  a part of the game the simulator leaves out on purpose
  display  only shapes what is shown or logged, though it sits in the game's script
  switch   a feature switch; the simulator assumes the shipped setting
  derived  worked out from other values in the generators; those are what to change
  check    the simulator reads it, and the test runs never reached it: tools/inventory.py deep tests it
  deep     moved the simulator's results in inventory.py deep's larger runs
  tested   on a path no run reaches; a test in tests/test_inventory_reach.py shows the simulator uses it (why names the test)
  fix      the simulator should model it and does not yet
  fixed    now modelled: the next inventory must find it simulated, or check fails

A value no rule or line below covers stops this script: each new one needs a decision, written here."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
ENGINE = "\n".join((TOOLS / "tuner" / f).read_text(encoding="utf-8") for f in ("engine.py", "fiscal.py"))

MODULES = {  # whole modules the simulator leaves out
    "rivals": ("outside", "Exchange rivalries (contests, raids, lures, press) are player and AI duels between named countries; the simulator steps one economy against a replayed world"),
    "bluechips": ("outside", "Blue Chips need named companies and their prosperity, which the simulator has no model of"),
    "companies": ("outside", "companies and their buildings: the simulator has no buildings or companies, only GDP and pool income"),
    "stories": ("outside", "story events are flavour with small timed modifiers"),
    "ig_stances": ("outside", "interest group stances on goods: the simulator has no interest groups beyond the governing ones' credit preferences"),
    "movements": ("outside", "political movements: no politics in the simulator"),
    "market_tab": ("display", "the Finance tab"), "charts": ("display", "the Finance tab's charts"), "market_news": ("display", "the market news bulletins"),
    "interest_board": ("display", "the goods board's arrows"), "power_bloc": ("outside", "power blocs: the 1.3.1 log has no member with a bloc limit, and the simulator has no blocs"),
}
DISPLAY = {"generate.TOAST_SHARE", "generate.PANIC_NEAR", "journal.GLIDE", "journal.STAGES", "journal.EXCESS_MAX", "diplomacy.WAR_SLOTS",
           "diplomacy.SOURCES", "economy.PLAYS", "centres.SHOWN", "exposure.SHOWN", "cycle.OVER_SHOWN", "sectors.CHART_NAMED_SECTORS",
           "centres.TIE_EDGE", "centres.SQ_STEPS"}
SWITCH = re.compile(r"(_ON$|\.(BRAKE|EARN|LINKS|NAMES_ON|PLEDGE_ON|BUTTONS|SMOOTH|RECORD)$)")
LOGS = re.compile(r"\.LOG$|_LOG$")

# one line each, by name
BY_NAME = {
    # the Exchange's score and Standing: the simulator ranks each economy's own score among the 1.3.1 log's (fit.py --exchange)
    **{k: ("logged", "part of the Exchange score; the simulator takes each country's score from the 1.3.1 game log (fit.py --exchange) and applies its own trust")
       for k in ("CENTRE_MONTHS", "EXCH_CAP_PER", "EXCH_SIZE_X", "EXCH_SIZE_ROOT", "EXCH_SMOOTH", "EXCH_REACH", "EXCH_WEALTH", "EXCH_FD_CAP", "EXCH_FD_STEP",
                 "EXCH_CO_CAP", "EXCH_CO_STEP", "EXCH_RANK", "EXCH_TECHS", "EXCH_ECON", "EXCH_ISSUE_SCORE", "EXCH_SEAT_MARGIN")},
    **{k: ("fixed", "Standing (engine.exchange_month)")
       for k in ("EXCH_NATIONAL", "EXCH_HOLD", "EXCH_REG_NATIONAL", "EXCH_REG_HOLD", "EXCH_WORLD_PLACES", "EXCH_HYPE")},
    "EXCH_FLIGHT": ("logged", "capital flight by Standing: the replayed foreign hits carry the logged country's flight (engine.inputs)"),
    "EXCH_PLEDGE_FLIGHT": ("logged", "capital flight while pledged: in the replayed foreign hits"),
    "EXCH_WORLD_SHELTER": ("logged", "a World Centre's shelter from foreign panics: in the replayed foreign hits"),
    "EXCH_RIVAL_FLIGHT": ("outside", "capital flight between rival Exchanges (rivals)"),
    "CENTRE_STEP": ("outside", "prestige from a Financial Centre place: no prestige in the simulator"),
    "EXCH_PRESTIGE": ("outside", "prestige: no prestige in the simulator"), "TRUST_PRESTIGE": ("outside", "prestige: no prestige in the simulator"),
    "EXCH_WORLD_FX": ("outside", "a World Centre's influence: no diplomacy in the simulator"),
    "CENTRE_TRUST_FX": ("outside", "trust's modifiers other than those the simulator adds (TRUST_ALLOC_STEP, TRUST_IND_DISTRUST): loan interest and minting are not in its growth model"),
    "TRUST_IND_DISTRUST": ("logged", "Industrialists' approval: the simulator replays the logged Business Mood, which carries it"),
    "centres.CAUGHT_CUT": ("fixed", "caught panics (engine.caught)"),
    "centres.PLEDGE_BROKEN_MONTHS": ("outside", "the Broken Pledge modifier's length: one break in all logged games"),
    "centres.AI_CROWD": ("outside", "the AI's choice of speciality: specialities are not modelled"),
    "centres.AI_SWITCH": ("outside", "the AI's choice of speciality: specialities are not modelled"),
    "centres.PURSUE_BASE": ("outside", "specialities are not modelled"), "EXCH_PURSUE_COST": ("outside", "specialities are not modelled"),
    "EXCH_PURSUE_MONTHS": ("outside", "specialities are not modelled"), "EXCH_PURSUE_LOCK": ("outside", "specialities are not modelled"),
    "EXCH_PURSUE_FX": ("outside", "specialities are not modelled"), "EXCH_NAME_FX": ("outside", "specialities are not modelled"),
    "EXCH_COST_SCALE": ("outside", "specialities are not modelled"), "centres.APPROVAL_COST": ("outside", "specialities are not modelled"),
    "centres.CHARTER_ROOM": ("outside", "the AI's charter choice: AI charters are not modelled, a player bot's are (player_finance_orders)"),
    "EXCH_EARN_TC": ("outside", "earning a charter needs Trade Centers and companies the simulator has not got"),
    "EXCH_EARN_SOUND": ("outside", "earning a charter: AI charters are not modelled"), "EXCH_EARN_CO": ("outside", "earning a charter needs companies"),
    "EXCH_EARN_PROSPER": ("outside", "earning a charter needs companies"), "EXCH_CO_STRENGTH": ("outside", "Company Strength needs companies"),
    "EXCH_LINK_PROSPER": ("outside", "Market Mood from the Share Market's tally needs companies"),
    "EXCH_LINK_IND": ("outside", "Industrialists' political strength: 0 as shipped, and no politics in the simulator"),
    # generate
    "generate.HYPE_MIN": ("tested", "tests/test_inventory_reach.py::test_hype_min"),
    "generate.FLIGHT_BASE": ("logged", "capital flight: in the replayed foreign hits"), "generate.FLIGHT_TECHS": ("logged", "capital flight: in the replayed foreign hits"),
    "generate.IMPACT": ("fixed", "the Market Impact rule (input impact)"),
    "generate.GLUT_HYPE": ("deep", "moves the simulator in the deep runs (inventory.py deep)"),
    "generate.BAND_INVEST": ("derived", "from BAND_INVEST_STEP"), "generate.BAND_RATE": ("derived", "from BAND_RATE_STEP"), "generate.BAND_TRADE": ("derived", "from BAND_TRADE_STEP"),
    "BAND_RATE_STEP": ("outside", "loan interest by confidence tier: no interest rates in the growth model"),
    "BAND_TRADE_STEP": ("outside", "trade volume by confidence tier: no trade in the growth model"),
    "PANIC_TAX": ("fixed", "read from the mod (engine.PANIC_TAX)"),
    "PANIC_RELIEF": ("fixed", "read from the mod (engine.PANIC_RELIEF)"),
    "generate.PANIC_APPROVAL": ("logged", "approval in a panic: the simulator replays the logged Business Mood"),
    "generate.PANIC_RADICALS": ("outside", "radicals: no population in the simulator"),
    "generate.RESCUE_MONTHS_PRIVATE": ("tested", "tests/test_inventory_reach.py::test_rescue_months_private"),
    "generate.RESCUE_SCALE": ("fixed", "read from the mod (engine.rescue_cost)"),
    "generate.MANIA_TAX": ("fixed", "the Mania levy's money to the treasury (engine took only its confidence)"),
    "generate.MANIA_AI": ("derived", "from the MANIA_AI_* settings"), "generate.EVENT_MODIFIERS": ("outside", "the events' interest group modifiers: no politics"),
    "generate.LINKS": ("logged", "panic contagion between tied countries: the replayed foreign hits carry it"),
    "OWNED_FROM": ("logged", "contagion through ownership: in the replayed foreign hits"), "OWNED_FULL": ("logged", "contagion through ownership: in the replayed foreign hits"),
    "generate.TRADE_RELIANCE": ("logged", "contagion through trade: in the replayed foreign hits"),
    "REACH": ("logged", "how far a panic spreads: in the replayed foreign hits"), "REACH_MINOR": ("logged", "how far a panic spreads: in the replayed foreign hits"),
    "generate.CAUGHT_DAYS": ("tested", "tests/test_inventory_reach.py::test_caught_days_and_from"), "generate.CAUGHT_FROM": ("tested", "tests/test_inventory_reach.py::test_caught_days_and_from"),
    "generate.STANCES": ("derived", "the three credit policies' names and codes"),
    "generate.UNSTANDARD": ("logged", "foreign losses without Currency Standards: in the replayed foreign hits"),
    # leverage
    "leverage.HELD_MAX": ("derived", "from LEV_RUIN"), "leverage.POINT_SCALE": ("derived", "from LEV_CRUNCH_THROUGHPUT"),
    "leverage.AI_LIMIT": ("derived", "from AI_LEV_LIMIT and AI_LEV_SCALE"), "leverage.FEVER": ("derived", "from AI_FEVER and AI_FEVER_SCALE"),
    "leverage.LADDER_STEPS": ("derived", "from LEV_LADDER"),
    "LEV_LAND_LOST": ("outside", "losing land: the simulator has no territory"), "LEV_RELIEF_MONTHS": ("outside", "losing land: the simulator has no territory"),
    # diplomacy, economy, vanilla_ties
    **{f"diplomacy.{k}": ("logged", "wars and plays: the simulator replays each followed country's logged war and play turmoil")
       for k in ("PLAY_TURMOIL", "WAR_BASE", "WAR_ALL_MAX", "WAR_ALL_MIN", "WAR_RISK_ARMY", "WAR_RISK_NAVY", "WAR_GDP_FREE", "WAR_GRACE_MONTHS",
                 "WAR_STAKES_FULL", "WAR_ROWS", "WAR_END", "WAR_STAKES_MIN")},
    "diplomacy.FLIGHT_GAIN": ("logged", "capital flight: in the replayed foreign hits"), "diplomacy.FLIGHT_FROM": ("logged", "capital flight's gate: in the replayed foreign hits"),
    "economy.BUSINESS": ("logged", "Business Mood: the simulator replays each followed country's logged Industrialist approval"),
    "economy.DEFAULT_FROM": ("display", "Default Risk's warning line"),
    "economy.DEFAULT_COST": ("logged", "default: the simulator replays the logged turmoil, defaults included"),
    "economy.REVOLUTION_COST": ("logged", "revolutions: in the replayed turmoil"),
    "economy.BROKE_WEEKS": ("tested", "tests/test_inventory_reach.py::test_broke_weeks"), "economy.BROKE_COST": ("logged", "nearly bankrupt: in the replayed turmoil"),
    "vanilla_ties.TRADE_TIE": ("logged", "trade ties: in the replayed foreign hits"), "vanilla_ties.EXCHANGE_TIE": ("logged", "market ties: in the replayed foreign hits"),
    "DEBT_MAX": ("deep", "moves the simulator in the deep runs (inventory.py deep)"),
    "vanilla_ties.FD_SHARE_FULL": ("logged", "market depth: the simulator replays each followed country's logged depth"),
    "DEPTH_MAX": ("logged", "market depth: replayed"), "vanilla_ties.MANOR_STEADY": ("logged", "steadiness: replayed"),
    "vanilla_ties.MANOR_TYPICAL": ("logged", "steadiness: replayed"), "STEADY_MAX": ("logged", "steadiness: replayed"),
    # journal
    "journal.CONVERT_DEBT": ("deep", "moves the simulator in the deep runs (inventory.py deep)"), "journal.CONVERT_RATE": ("outside", "loan interest: not in the growth model"),
    "journal.CONVERT_YEARS": ("outside", "a conversion's length only times its loan interest cut and the landowners' modifier: no interest or politics in the simulator"),
    "journal.RELIEF_MONTHS": ("outside", "Relief Works: the AI's relief is not modelled (AI_RELIEF_CHANCE)"), "AI_RELIEF_CHANCE": ("outside", "Relief Works are not modelled"),
    "journal.SUSPEND_LEGIT": ("outside", "legitimacy: no politics"), "journal.SUSPEND_YEARS": ("outside", "legitimacy: no politics"),
    "journal.INQUIRY_AUTHORITY": ("outside", "Authority while an inquiry sits: the simulator's Authority is a drawn input"),
    "journal.SOUND_PRESTIGE": ("outside", "prestige: no prestige in the simulator"), "journal.REFORM_AI": ("derived", "from the REFORM_AI_* settings"),
    "journal.IG_MODIFIERS": ("outside", "interest group modifiers: no politics"),
    # depression
    "SECOND_CHANCE": ("tested", "tests/test_inventory_reach.py::test_second_chance"),
    "depression.MAX_PER_GAME": ("tested", "tests/test_inventory_reach.py::test_max_per_game"), "DEPRESSION_MAX": ("tested", "tests/test_inventory_reach.py::test_depression_max"),
    "SPREAD_MIN": ("logged", "joining the Long Depression: the simulator draws each country's tie (ld_join, fitted)"),
    "WORLD_DRIFT": ("outside", "the world recovery gauge: the simulator draws each phase's length (ld_months, fitted)"),
    "depression.OWN_DRIFT": ("outside", "a country's own recovery gauge: phase lengths are drawn"),
    "LD_WORLD": ("outside", "the depression events' choices"), "depression.WORLD": ("derived", "from LD_WORLD"),
    "depression.TARIFF_HIT": ("outside", "the depression events' tariffs"), "depression.EVENT_CHANCE": ("outside", "the depression events"),
    "depression.EVENT_GAP": ("outside", "the depression events"), "depression.IG_MODS": ("outside", "interest group modifiers: no politics"),
    "depression.MODS": ("fixed", "the phases' investment and construction (engine.feedback); their trade, loan interest and district pay stay outside"),
    # levers, cycle, exposure, credit_ai, monetary
    "EXCH_ISSUE_EXPO": ("outside", "Great Issues: not modelled"), "EXCH_ISSUE_TRUST": ("outside", "Great Issues: not modelled"),
    "levers.COOL_MONTHS": ("outside", "Great Issues: not modelled"), "levers.ISSUE_MONTHS": ("outside", "Great Issues: not modelled"),
    "levers.ISSUE_WORD": ("outside", "Great Issues: not modelled"), "levers.ISSUE_AI_CONF": ("outside", "Great Issues: not modelled"),
    "levers.GRACE_DAYS": ("tested", "tests/test_inventory_reach.py::test_wait_months_and_grace_days"), "levers.WAIT_MONTHS": ("tested", "tests/test_inventory_reach.py::test_wait_months_and_grace_days"),
    "levers.MODIFIERS": ("derived", "the levers' modifiers, from LEVER_THROUGHPUT"),
    "cycle.BB_FULL": ("fixed", "boom building by industry (engine.feedback)"),
    "OVER_PER": ("fixed", "with the supply built taken as the input over_end (engine.inputs)"),
    "cycle.BURN_LEVEL": ("outside", "which states a boom's end hits: no states"),
    "EXP_MULT_MAX": ("deep", "moves the simulator in the deep runs (inventory.py deep)"),
    "credit_ai.IG_APPROVAL": ("outside", "interest group approval of the credit policy: no politics"),
    "credit_ai.PREFS": ("fixed", "the observed governments' lean read it (engine.finances hard-coded +1 and -1)"),
    "RESCUE_SCALE": ("deep", "moves the simulator in the deep runs (inventory.py deep)"),
    "credit_ai.RESCUE_CHANCE": ("derived", "from RESCUE_CHANCE and RESCUE_SCALE"),
    "monetary.GOLD_LOAN": ("outside", "loan interest: not in the growth model"),
    "AI_LOOSE": ("tested", "tests/test_inventory_reach.py::test_ai_loose"),
    "EXCH_KNOWN_HYPE": ("deep", "moves the simulator in the deep runs (inventory.py deep)"), "EXCH_KNOWN_LOSS": ("deep", "moves the simulator in the deep runs (inventory.py deep)"),
    "EXCH_KNOWN_CREDIT": ("deep", "moves the simulator in the deep runs (inventory.py deep)"),
    "EXCH_CHARTER_COST": ("tested", "tests/test_inventory_reach.py::test_charter_cost_and_lock"), "EXCH_CHARTER_LOCK": ("tested", "tests/test_inventory_reach.py::test_charter_cost_and_lock"),
    "EXCH_PLEDGE_DEBT": ("tested", "tests/test_inventory_reach.py::test_exch_pledge_debt"), "EXCH_PLEDGE_BREAK": ("tested", "tests/test_inventory_reach.py::test_exch_pledge_break"),
    "AI_PLEDGE_DEBT": ("tested", "tests/test_inventory_reach.py::test_ai_pledge_debt"), "AI_PLEDGE_LEAVE": ("tested", "tests/test_inventory_reach.py::test_ai_pledge_leave"),
    "BC_FALL_CONF": ("outside", "Blue Chips need companies"),
    "SUBSIDY_SHARE": ("tested", "tests/test_inventory_reach.py::test_subsidy_share"),  # the AI rarely encourages in the standard runs
    "centres.NAME_FX": ("outside", "specialities are not modelled"), "centres.PURSUE_FX": ("outside", "specialities are not modelled"),
}
# constants made settings keep their decision under either name (renamed.json: module.NAME -> KEY)
RENAMED = json.loads((HERE / "renamed.json").read_text(encoding="utf-8")) if (HERE / "renamed.json").exists() else {}
BY_NAME |= {RENAMED[k]: v for k, v in list(BY_NAME.items()) if k in RENAMED}


def classify(v):
    name, module = v["name"], v["module"]
    if v["kind"] == "setting" and module == "" and name in BY_NAME:
        return BY_NAME[name]
    if name in BY_NAME:
        return BY_NAME[name]
    if v["derived"]:
        return "derived", f"worked out in the generators: {v['source'][:120]}"
    if LOGS.search(name):
        return "display", "the --log build's telemetry"
    if SWITCH.search(name) and v["value"] in ("1", "True", "0", "False"):
        return "switch", "a feature switch; the simulator assumes it as shipped"
    if name in DISPLAY:
        return "display", "shown or laid out, nothing played"
    if module in MODULES:
        return MODULES[module]
    return None


if __name__ == "__main__":
    inv = json.loads((HERE / "inventory.json").read_text(encoding="utf-8"))
    out, open_ = {}, []
    for v in inv["values"]:
        if v["status"] != "game only":
            continue
        c = classify(v)
        if c is None:
            open_.append(f"{v['name']} = {v['value'][:40]} | {v['module']} | {', '.join(v['feeds'][:3])} | {v['doc'][:80]}")
            continue
        out[v["name"]] = {"kind": c[0], "why": c[1]}
    if open_:
        print("\n".join(open_))
        sys.exit(f"{len(open_)} values with no decision: add them to BY_NAME")
    (HERE / "scope.json").write_text(json.dumps(dict(sorted(out.items())), indent=1) + "\n", encoding="utf-8", newline="\n")
    from collections import Counter
    print(Counter(x["kind"] for x in out.values()), f"-> {len(out)} in scope.json")
