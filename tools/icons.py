"""The mod's own icons. Codex paints each one into art/raw/<name>.png; build() trims, squares and resizes it into a
DDS in the mod. A slot without art yet falls back to the vanilla icon it replaces (or to nothing), so the mod
always builds and each icon switches over as soon as its painting exists."""
import math
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

import law_metal
from game_path import GAME

ART = Path(__file__).resolve().parent.parent / "art" / "raw"
DIR = "gfx/interface/icons/spec_markets"
V = "gfx/interface/icons"

# name: (size in pixels, vanilla fallback or None, what to paint)
SLOTS = {
    # Boom Ending tiers (generate.UNWINDS 1 to 3), one family that worsens: build() sets each on a tinted medallion
    # with its numeral, as vanilla's acceptance tiers and commander ranks
    "ending_0": (128, None, "a neat upright stack of gold coins standing firm and level on a solid stone plinth, calm and secure"),
    "ending_1": (128, None, "a tall stack of gold coins leaning slightly, its top three coins sliding off"),
    "ending_2": (128, None, "a stack of gold coins broken in half, coins tumbling and scattering, one torn share certificate"),
    "ending_3": (128, None, "a small classical bank building collapsing, a fallen column and cracked pediment, coins spilling from the rubble"),
    # the Exchange's four Standings (centres.tier), one family: iron, bronze, silver, gold
    **{f"exch_tier_{t}": (96, f"{V}/company_charter_icons/investment_charter.dds", d) for t, d in enumerate([
        "a plain iron-grey medallion with a small market hall", "a bronze medallion with a columned exchange building",
        "a silver medallion with the exchange building between laurel branches",
        "a gold medallion with a globe under a small crown, in a laurel wreath"])},
    # the Banking tab's Bank Rescue block: the panic card and the pledge row
    "bank_rescue": (128, f"{V}/alert_icons/bankruptcy.dds", "a red and white cork life ring hanging on the front of a small classical bank building with columns"),
    "rescue_pledge": (128, f"{V}/diplomatic_action_icons/guarantee_independence.dds", "a folded parchment bond tied with a ribbon and sealed with a large red wax seal, resting on a small stack of gold coins"),
    "state_panic": (256, f"{V}/invention_icons/investment_banks.dds",
                    "a crowd's raised hands at the closed iron doors of a bank, a torn share certificate on the ground"),
    "state_wary": (256, f"{V}/invention_icons/investment_banks.dds",
                   "a brass stock ticker machine with its paper tape curling downward, a few coins beside it"),
    "state_steady": (256, f"{V}/invention_icons/investment_banks.dds",
                     "a neat stack of share certificates tied with a ribbon beside a small stack of gold coins"),
    "state_buoyant": (256, f"{V}/invention_icons/investment_banks.dds",
                      "share certificates fanned out on top of growing stacks of gold coins, a small green ledger"),
    "state_mania": (256, f"{V}/invention_icons/investment_banks.dds",
                    "an overflowing heap of gold coins and share certificates spilling from an open strongbox"),
    "mod_panic": (120, f"{V}/timed_modifier_icons/modifier_coins_negative.dds",
                  "a torn share certificate, the whole object tinted dull red like the attached red coin modifier icon"),
    "mod_crunch": (120, f"{V}/timed_modifier_icons/modifier_coins_negative.dds",
                   "a padlocked strongbox, the whole object tinted dull red like the attached red coin modifier icon"),
    "mod_tight": (120, f"{V}/timed_modifier_icons/modifier_coins_negative.dds",
                  "a coin purse pulled shut with a cord, the whole object tinted dull red like the attached red coin modifier icon"),
    "mod_loose": (120, f"{V}/timed_modifier_icons/modifier_coins_positive.dds",
                  "an open coin purse with coins spilling out, the whole object tinted green like the attached green coin modifier icon"),
    "je_markets": (150, f"{V}/event_icons/event_trade.dds",
                   "a 19th century stock exchange building facade with a rising line of share prices on a paper chart in front"),
    "event_mania": (150, f"{V}/event_icons/event_trade.dds",
                    "a champagne glass standing on a pile of share certificates and gold coins"),
    "event_panic": (150, f"{V}/event_icons/event_protest.dds",
                    "a bank ledger slammed shut with scattered falling share certificates around it"),
    "crash_risk": (120, f"{V}/generic_icons/warning.dds",
                   "a gold coin split by a deep jagged crack through its middle, the two halves slightly apart, bold dark outline so it reads clearly at 24 pixels"),
    "driver_boom": (64, None, "a stack of gold coins with a small upward arrow made of brass"),
    "driver_crash": (64, None, "a broken stack of coins toppling over"),
    "driver_turmoil": (64, None, "a cannon ball resting on a torn banknote"),
    "driver_tight": (64, None, "a coin purse pulled shut with a cord"),
    "driver_foreign": (64, None, "a globe on a brass stand with a crack running across it"),
    # the per-good speculation levers' toggle buttons
    "lever_restrain": (64, f"{V}/generic_icons/map_list_lock.dds",
                       "a rolled share certificate bound tight with an iron chain and a closed brass padlock, "
                       "bold dark outline so it reads clearly at 24 pixels"),
    "lever_encourage": (64, f"{V}/generic_icons/upgrade_arrow.dds",
                        "a gloved hand offering a small stack of gold coins, a green upward arrow above it, "
                        "bold dark outline so it reads clearly at 24 pixels"),
    "lever_issue": (64, f"{V}/timed_modifier_icons/modifier_coins_positive.dds",
                    "a crisp new share certificate with an ornate border and a red wax seal, a small brass bell ringing "
                    "above it, bold dark outline so it reads clearly at 24 pixels"),
    # quote the good on the Exchange's floor (exchanges.quote_item)
    "lever_quote": (64, f"{V}/invention_icons/stock_exchanges.dds",
                    "a slate price board on a small wooden easel with a column of chalked tick marks and a brass hand bell "
                    "beside it, bold dark outline so it reads clearly at 24 pixels"),
}
# investor interest in a good, var:spec_word 1..6: one family of gold coins that heats up from Fleeing to Feverish
_OUTLINE = ", bold dark outline so it reads clearly at 24 pixels"
SLOTS.update({f"interest_{w}": (64, f"{V}/{fb}.dds", d + _OUTLINE) for w, fb, d in [
    ("fleeing", "generic_icons/down_down",
     "a tipped over leather coin purse with gold coins rolling and flying away from it to one side"),
    ("doubtful", "timed_modifier_icons/modifier_coins_negative",
     "a brass balance scale tipped steeply to one side, a single gold coin on the low pan and the high pan empty"),
    ("calm", "ai_attitude_icons/disinterested",
     "a brass balance scale hanging perfectly level with an equal small stack of gold coins on each pan"),
    ("keen", "timed_modifier_icons/modifier_coins_positive",
     "two short stacks of gold coins, the right one a little taller, one more coin dropping onto it"),
    ("eager", "generic_icons/up_up",
     "three stacks of gold coins rising like stairs from left to right with a green upward arrow climbing over them"),
    ("feverish", "timed_modifier_icons/modifier_fire_negative",
     "a copper kettle boiling over with gold coins on bright orange flames, coins and steam bursting from under the lid"),
]})

# the names an Exchange can be known for (centres.NAMES): Codex paints each (art/raw/name_<key>.png)
SLOTS.update({f"name_{k}": (128, f"{V}/{fb}.dds", d) for k, fb, d in [
    ("price", "invention_icons/international_exchange_standards", "a wooden auctioneer's gavel on a sack of grain with a price tag"),
    ("harbour", "invention_icons/banking", "a heavy dark-green iron safe with a brass anchor emblem"),
    ("companies", "invention_icons/stock_exchanges", "a bundle of share certificates tied with a red ribbon and wax seal"),
    ("floor", "building_icons/building_trade_center", "a brass hand bell on a wooden stand with order slips"),
    ("sound", "invention_icons/investment_banks", "an open ledger with a quill and a neat stack of gold coins"),
    ("pockets", "invention_icons/mutual_funds", "a fat leather money bag with gold coins spilling out"),
    ("door", "generic_icons/diplomatic_treaties", "a rolled treaty with ribbon and seal before a half-open door"),
    ("futures", "building_icons/wheat_farm", "a sheaf of golden wheat bound with a paper futures contract and wax seal"),
    ("lender", "invention_icons/central_banking", "a bound government bond with a foreign crest beside a stack of gold coins"),
    ("railway", "invention_icons/railways", "a steam locomotive bursting through a share certificate"),
]})


# the historical Exchanges' emblems and the regions' generic ones (exchanges.HOUSES, GENERIC), as vanilla's
# flavoured company icons: one flat badge or seal each, 256 as theirs
import exchanges
SLOTS.update({f"house_{k}": (256, f"{V}/company_charter_icons/investment_charter.dds", d) for k, _, _, _, _, _, d, _ in exchanges.HOUSES})
SLOTS.update({f"house_generic_{r}": (256, f"{V}/company_charter_icons/investment_charter.dds", d) for r, d in enumerate(exchanges.GENERIC, 1)})
SLOTS.update({f"house_extra_{e}": (256, f"{V}/company_charter_icons/investment_charter.dds", d) for e, d in enumerate(exchanges.EXTRA, 1)})
SLOTS.update({f"house_nation_{t.lower()}": (256, f"{V}/company_charter_icons/investment_charter.dds", d) for t, d in exchanges.NATIONS})


from sectors import GROUPS

for sector, (title, members) in GROUPS.items():
    SLOTS[f"sector_{sector}"] = (96, f"{V}/goods_icons/{members.split()[0]}.dds", title)


SHADOW = "emblem_shadow"  # build() draws it


def art(name):
    """A slot's painting; a law icon's is its flat emblem, which law_metal finishes."""
    return ART / ("emblem" if name.startswith("law_") else "") / f"{name}.png"


BANNER = (1112, 700)  # the banner crop, twice exchanges.hero's painting


def has(name):
    return art(name).exists()


def path(name):
    """Texture path for a slot: the mod's own icon once painted, else its vanilla fallback (None means no icon)."""
    return f"{DIR}/{name}.dds" if has(name) else (SLOTS[name][1] if name in SLOTS else None)


# the Commodity Exchange charter (centres.CARDS 1), an object like vanilla's Banking safe and Stock Exchanges
# certificates beside it (owner 2026-12-03: "the commodity exchange icon is a vanilla square.. i want a custom icon")
SLOTS["charter_commodity"] = (256, f"{V}/building_icons/building_trade_center.dds",
                              "a polished brass merchant's balance scale on a dark wooden base, one pan holding a small "
                              "burlap sack of grain and the other a tied bale of white cotton, a little wooden crate and "
                              "a few gold coins at its foot; a single free-standing object seen from slightly above, no "
                              "building, no frame, no square tile")
# the two charters of the five (centres.CARDS 4 and 5), objects in the same family
SLOTS["charter_curb"] = (256, f"{V}/invention_icons/mutual_funds.dds",
                         "a street broker's polished brass hand bell with a turned wooden handle standing beside a "
                         "worn black top hat, a few folded share slips tucked in the hat band, a handful of gold "
                         "coins on the cobblestone at their foot; a single free-standing group of objects seen from "
                         "slightly above, no building, no frame, no square tile")
SLOTS["charter_freeport"] = (256, f"{V}/invention_icons/international_trade.dds",
                             "a small brass-bound wooden sea chest with its lid open showing gold and silver coins of "
                             "many nations, a brass ship's lantern and a coil of rope beside it, a broken red wax "
                             "customs seal on the lid; a single free-standing group of objects seen from slightly "
                             "above, no building, no frame, no square tile")
# the Hall's five levels (hall.NAMES), one family growing grander, as discs on the Overview's track down the
# painting's left edge under the world rank badge (hall.track)
SLOTS.update({f"hallicon_{i}": (128, f"{V}/building_icons/building_financial_district.dds",
                                d + "; one small free-standing building seen from the front and slightly above, on a little "
                                "patch of cobbles, no people, no frame, no medallion, no square tile")
              for i, d in enumerate([
                  "a modest two-storey timber-framed coffee house with a bow window and a hanging brass coffee pot sign",
                  "a plain brick exchange hall with an open arcade of round arches along its ground floor and a small clock gable",
                  "a stone bourse with a temple front of six columns under a triangular pediment, wide steps before it",
                  "a grand stone bourse with a long colonnade, a pediment full of sculpture and a low copper dome behind it",
                  "a palace of commerce: a vast pale stone palace front with a tall gilded dome, corner pavilions, statues along "
                  "its roofline and a great arched entrance"], 1)})
# a blue chip company (companies.BLUE_*): its badge on the Companies rows, and @spec_blue_chip! in text
SLOTS["blue_chip"] = (64, f"{V}/company_charter_icons/investment_charter.dds",
                      "a round deep blue enamel medal with a polished gold rim and a small gold five-pointed star in its "
                      "centre, hanging from a short deep blue silk ribbon" + _OUTLINE)

# the Bank Rate's seven buttons (market_tab.STANCE_ICONS), replacing vanilla's budget coins at their size: one purse,
# open and spilling at the Minimum, chained shut at the Maximum (owner 2026-12-08 "unique icons for each level")
_PURSE = ("a soft brown leather drawstring coin purse", "; simple chunky shapes with little fine detail like the attached "
          "coin icons, so it reads at 24 pixels; the same purse in every icon of its family")
SLOTS.update({f"rate_{k}": (70, f"gfx/interface/budget/budget_set_{fb}.dds", f"{_PURSE[0]} {d}{_PURSE[1]}") for k, fb, d in [
    ("loose", "very_low", "lying open on its side, a generous spill of gold coins pouring out of its mouth"),
    ("cheap", "very_low", "standing upright with its mouth loosely open, two gold coins resting beside it"),
    ("easy", "low", "standing upright with its mouth half gathered, the drawstring hanging loose and untied, no coins"),
    ("normal", "medium", "standing upright, full and closed, its drawstring tied in a neat bow"),
    ("dear", "high", "standing upright, its neck pulled tight and closed with a small dark iron padlock"),
    ("steep", "high", "standing upright, one dark iron chain looped once around its middle and fastened by a small iron padlock"),
    ("tight", "very_high", "standing upright, bound round twice with a heavy dark iron chain fastened by a large iron padlock"),
]})

# the Speculative Excess alert (journal.spec_bubble_alert), replacing vanilla's expensive goods
SLOTS["excess_alert"] = (100, f"{V}/alert_icons/expensive_goods.dds",
                         "a large iridescent soap bubble swelling up out of a heap of share certificates and gold coins, "
                         "a thin bright crack running across its skin as it is about to burst" + _OUTLINE)
# the Monetary Standard laws (monetary.py), in the style and size of vanilla's law icons
SLOTS.update({f"law_spec_{k}": (302, f"{V}/law_icons/{fb}.dds", d) for k, fb, d in [
    # layered, as vanilla's (laissez_faire's arrow behind its factory): every part apart from the next by a thin gap,
    # which law_metal inks and bevels, so the emblem has internal edges and is not one flat blob
    ("bimetallism", "mercantilism", "two round coins, the right one overlapping in front of the left one and separated "
     "from it by a thin transparent gap that follows its edge; each coin has a raised rim, shown by a thin transparent "
     "ring just inside its edge, and a plain round face with no hole; above them a small balance beam on a post, "
     "standing apart from the coins with a thin gap between"),
    ("gold_standard", "laissez_faire", "a trapezoid gold ingot seen from the front, its sloping top face drawn as a "
     "separate band split from the front face by a thin transparent gap, a small crown cut into the front face; an "
     "upward arrow standing behind the ingot, separated from it by a thin gap that follows the ingot's outline; a flat "
     "base bar under the ingot, apart from it by a thin gap"),
    ("fiat_money", "interventionism", "three rectangular banknotes fanned out, each lying in front of the one behind, "
     "separated by thin transparent gaps that follow the front note's edge; the front note has a thin transparent "
     "border line just inside its edge like an engraved frame, and a round seal in its middle with a raised rim shown "
     "by a thin transparent ring"),
]})
# vanilla's law icons are flat emblems: a silhouette with cut-out details, in one painted metal finish. paint.sh
# draws the emblem (art/raw/emblem/) and law_metal gives it vanilla's metal
LAW_EMBLEM = (" Draw it as a FLAT EMBLEM exactly like the attached law icons: one bold simple silhouette with cut-out "
              "holes and gaps for its details, no perspective, no shading, no outline drawing, a single plain light grey "
              "fill on a transparent background.")
# the Financial Integration power bloc principle (power_bloc.py), on vanilla's tier backgrounds as its principle icons
SLOTS["principle_financial_integration"] = (210, f"{V}/principles_icons/foreign_investment.dds",
                                            "three gold coins of different national mints linked together by a single gold chain, "
                                            "resting on a ledger, in the flat engraved style of vanilla's principle icons")
# Rival Exchanges (rivals.py): the action cards, the two parts' headers
SLOTS.update({f"rival_{k}": (96, f"{V}/{fb}.dds", d + _OUTLINE) for k, fb, d in [
    ("raid", "generic_icons/down_down", "a heavy dark bronze bear paw pressing a share certificate down, gold coins scattering from under it"),
    ("lure", "timed_modifier_icons/modifier_coins_positive", "a red and steel horseshoe magnet pulling a stream of gold coins out of a tipped leather purse"),
    ("press", "timed_modifier_icons/modifier_documents_negative", "a folded broadsheet newspaper with blank grey columns, a quill pen and a spilled ink pot on it"),
    ("shore", "generic_icons/map_list_lock", "a stout wall of timber posts and sandbags standing in front of a neat stack of gold coins"),
    ("hold", "lens_toolbar_icons/rivalry", "a gloved fist gripping a thick taut hemp rope, as in a tug of war, a gold coin tied into the rope beside it"),
    ("out", "lens_toolbar_icons/rivalry", "a gentleman's slim duelling sword pointing right across a single gold coin"),
    ("in", "lens_toolbar_icons/rivalry", "a round dented iron shield with a deep red stripe, a broken arrow glancing off it"),
]})
# the Speculation tab's Effects on Our Economy tiles (hero.TILES), replacing the vanilla icons they borrowed
SLOTS.update({f"so_{k}": (96, f"{V}/{fb}.dds", d + _OUTLINE) for k, fb, d in [
    ("invest", "company_charter_icons/investment_charter", "a fat leather money bag pouring gold coins onto a small red brick factory with a smoking chimney"),
    ("tp", "generic_icons/gdp", "a large brass cogwheel with wooden crates of finished goods stacked against it and a green upward arrow rising behind"),
    ("build", "company_icons/basic_construction", "a wooden scaffold around a half built red brick wall, a timber crane lifting a stone block onto it"),
    ("trade", "generic_icons/trade", "a merchant's cargo of a wooden crate, a barrel and a tied sack on a dockside, a small sailing ship's bow behind them"),
]})
# event pictures (stories): the event window stretches its picture over the whole window, 1120 wide and about 650 to 750
# high (it grows with the text), so 1.65 to 1; made 2.1 to 1 the painting came out tall and thin (2026-11-16)
NEUTRAL = ", plain dark civilian clothes, no flags, banners, uniforms, signs or national emblems anywhere"
PICTURES = {"picture_rival":"two rival stockbrokers in top hats and frock coats glaring at each other across a crowded "
                             "19th century trading floor, torn share certificates and ticker tape in the air between them",
            # story events (stories.py), samples for the event revamp (2026-12-09)
            "picture_bank_run": "a crowd of anxious depositors in shawls, bowler hats and cloth caps pressing against the "
                                "iron-barred doors of a 19th century stone bank on a grey morning, a pale clerk peering "
                                "out through the bars, a policeman holding the crowd back, papers blowing on wet cobbles",
            "picture_swindle": "a crowded 19th century courtroom: a sleek company promoter in a fine frock coat standing in "
                               "the dock and looking away, angry small investors in the gallery waving worthless share "
                               "certificates, a judge in a wig high on the bench, lawyers with ledgers, tall windows of grey light",
            "picture_share_craze": "a 19th century coffee house turned share market: shopkeepers, clerks, a widow in black "
                                   "and a young dandy crowding round a broker's table waving banknotes, share prospectuses "
                                   "pinned to the panelled walls, warm gaslight and pipe smoke, eager faces",
            # the events revamp (EVENTS_REVAMP.md), one painting an event; NEUTRAL keeps them fit for any country
            **{k: v + NEUTRAL for k, v in {
                "picture_mania": "a 19th century share market at the height of a mania: brokers standing on chairs and tables "
                                 "waving fistfuls of papers, a crush of eager buyers at the rail, hats in the air, golden light "
                                 "through a glass roof, a few sober old clerks watching uneasily",
                "picture_panic": "a 19th century trading floor in panic: brokers pushing for the doors, papers trampled on the "
                                 "floor, a broker slumped on a bench with his head in his hands, an overturned chair, cold grey light",
                "picture_inquiry": "a 19th century commission of inquiry: a grave row of commissioners behind a long table of "
                                   "green baize piled with ledgers, a nervous banker giving evidence, a clerk taking notes",
                "picture_sound_finance": "a sober 19th century finance minister signing a new law at a heavy desk, neat stacks "
                                         "of gold coins and closed ledgers, senior bankers standing by in approval, morning light",
                "picture_market_breaks": "a merchant sitting on unsold sacks and bales piled to the rafters of a dim 19th century "
                                         "warehouse, a trader beside him tearing up a bill of sale, dust in the light",
                "picture_foreign_news": "merchants on a busy 19th century quay snatching newspapers from a boy as a mail steamer "
                                        "comes in, alarmed faces, a clerk running toward the city with a message",
                "picture_confidence_returns": "a bright 19th century city street on a spring morning: shutters coming up, "
                                              "merchants shaking hands at a shop door, carts loaded with goods, a busy hopeful crowd",
                "picture_deputation": "a deputation of 19th century manufacturers in top hats presenting a rolled petition to a "
                                      "minister in a grand gilded office, the minister weighing it with folded hands",
                "picture_bubble_warning": "a stern 19th century newspaper editor writing by lamplight at a cluttered desk, "
                                          "proofs pinned to the wall, a printing press running in the room behind",
                "picture_bluechip_new": "the directors of a great 19th century company toasting with champagne in a panelled "
                                        "boardroom, a model locomotive and a steamship model on the long table",
                "picture_bluechip_slips": "an anxious 19th century shareholders' meeting: the chairman on a platform facing "
                                          "angry shareholders on their feet, directors whispering behind him",
                "picture_company_year": "a 19th century banquet hall in honour of an industrialist: long tables with candles, "
                                        "guests raising glasses, the guest of honour standing to speak",
                "picture_depression": "an idle 19th century factory in winter: cold chimneys, a chained iron gate, workers "
                                      "waiting outside in thin coats in the snow, a grey heavy sky",
                "picture_tariffs": "a 19th century customs house on a crowded quay: officials in plain dark coats opening crates "
                                   "and weighing sacks, merchants arguing, ships waiting at anchor behind",
                "picture_relief_works": "gangs of 19th century labourers digging a road cutting with picks, shovels and "
                                        "wheelbarrows, a foreman with a ledger, a cold overcast sky",
                "picture_banks_siege": "worried 19th century bankers by candlelight in a back room after hours, counting a few "
                                       "remaining bags of gold, shutters closed, an open strongbox nearly empty",
                "picture_currency": "a heated 19th century meeting of bankers and farmers' leaders round a table with a brass "
                                    "balance scale weighing gold coins against a heap of silver coins",
                "picture_unemployed": "a long column of unemployed 19th century workers marching through city streets in the "
                                      "rain carrying their tools, women and children watching from doorways",
                "picture_reform_calls": "a packed 19th century public meeting hall: a speaker at a lectern with raised fist, "
                                        "workers, clerks and shopkeepers on the benches, some cheering, some arguing",
                "picture_depression_lifts": "19th century factory chimneys smoking again at dawn, workers streaming in through "
                                            "open gates, carts of coal and raw goods arriving",
                "picture_loan_request": "a foreign envoy presenting a sealed letter to bankers in a panelled 19th century "
                                        "office, a globe and maps spread on the table, the bankers weighing him up",
                "picture_loan_offer": "a confident foreign banker sliding a contract across a polished table toward a hesitant "
                                      "minister, small bags of gold coins beside the inkwell",
                "picture_foreign_debt": "a 19th century treasury official at a desk buried in foreign bonds and bills, a "
                                        "creditor's agent waiting by the door with his hat in hand",
                "picture_railway_mania": "a 19th century railway share craze: crowds jostling at a broker's counter for railway "
                                         "scrip, a model locomotive in the window, surveyors' maps of lines across the walls",
                "picture_corner": "a 19th century warehouse full to the roof with one goods, sacks stacked high, a smug "
                                  "syndicate of rich men inspecting it while angry buyers are kept outside",
                "picture_forgery": "a trusted 19th century bank cashier caught at night by lamplight at his high desk, forged "
                                   "transfer papers spread out, two directors and a policeman in the doorway",
                "picture_financier_death": "the funeral of a great 19th century financier: a black-plumed hearse, mourners in "
                                           "top hats, bankers whispering anxiously among themselves",
                "picture_telegraph": "a 19th century telegraph office beside a share market: operators at clicking instruments, "
                                     "messenger boys racing out with slips, brokers crowding the counter",
                "picture_gold_strike": "a 19th century gold rush camp: prospectors panning a river, tents and sluices, a "
                                       "nugget held up to the light, a steamer loading gold in the distance",
                "picture_bucket_shop": "a shabby 19th century back-street gambling den posing as a broker's office, clerks "
                                       "and labourers betting their wages at a counter, a sly proprietor",
                "picture_great_fire": "a great fire in a 19th century city at night, warehouses and offices burning, "
                                      "insurance agents and owners watching in horror from the street",
                "picture_bear_ring": "a ring of 19th century bear speculators whispering in a dark corner of an exchange, one "
                                     "passing a note, other brokers glancing at them with suspicion",
                "picture_mining_craze": "a 19th century share craze for distant mines: a promoter showing glittering ore "
                                        "samples and a painted map of far mountains to an eager crowd",
                "picture_savings_bank": "working families queueing at a modest new 19th century savings bank, a clerk writing "
                                        "small deposits into passbooks, coins on the counter, a hopeful mood",
                "picture_great_merger": "two great 19th century financiers shaking hands over a signed agreement in a grand "
                                        "boardroom, their directors on either side, rivals watching through a glass door",
            }.items()},
            # the Exchange tab's banner, one building a charter (centres.CARDS order), seen from its square
            "picture_charter_1": "the exterior of a great 19th century commodity exchange seen from its busy square in warm "
                                 "afternoon light: a broad neoclassical stone hall under a tall arched iron and glass roof, "
                                 "porters carrying sacks of grain and bales of cotton up its steps, merchants in top hats "
                                 "inspecting samples, carts and barrels on the cobbles",
            "picture_charter_2": "the exterior of a 19th century money market, a sober bankers' exchange of pale stone on a "
                                 "busy city street: a columned portico over heavy bronze doors, bankers in frock coats and "
                                 "top hats climbing the steps, clerks hurrying with ledgers and strongboxes, a black "
                                 "carriage at the kerb, gas lamps and a grey overcast sky",
            "picture_charter_3": "the exterior of a grand 19th century share market seen from the street: a towering "
                                 "neoclassical temple front with a carved pediment over tall Corinthian columns and wide "
                                 "steps crowded with brokers waving papers, newsboys selling share lists, stone statues "
                                 "on the roof, crowds and cabs in the square in bright morning light, no flags, banners "
                                 "or national emblems anywhere",
            "picture_charter_4": "a 19th century curb market in full cry: brokers trading in the open street outside a "
                                 "row of tall brick offices, men in top hats and bowlers shouting and signalling with "
                                 "their hands to clerks leaning from the upper windows, messenger boys running, an "
                                 "iron lamp post, rain-wet cobbles under a low grey sky, no flags, banners or national "
                                 "emblems anywhere",
            "picture_charter_5": "the exterior of a 19th century free port exchange on a busy quay in bright sea light: "
                                 "a long arcaded hall of pale stone beside the water, tall sailing ships and a steamer "
                                 "moored close, dockers unloading crates and barrels, merchants of many nations "
                                 "bargaining under the arcade, cranes and warehouses behind, no flags, banners or "
                                 "national emblems anywhere"}
# the Exchange's backdrop (exchanges.hero banner), chosen in the "Our Exchange" popup: one exchange building each,
# painted wide (3:2) and kept only as the banner crop (2026-12-02, owner: "12 options to let players and AI choose")
BACKDROPS = {f"backdrop_{i}": d for i, d in enumerate([
    "a great neoclassical bourse on a city square: a rectangular temple of pale stone ringed on all sides by tall "
    "Corinthian columns, wide steps crowded with brokers in top hats, cabs and omnibuses on the cobbles, warm afternoon light",
    "a royal exchange at a busy street junction: a grand portico of eight Corinthian columns under a carved pediment, a "
    "bell tower behind, crowds of merchants, clerks and hansom cabs, soft grey light after rain on wet cobbles",
    "a merchants' exchange on a canal: a long red brick hall with white stone trim and a square clock tower, barges moored "
    "along the quay unloading barrels and sacks, merchants in dark coats crossing a bridge, pale northern light",
    "a Hanseatic merchants' hall in a northern port: a tall gothic red brick building with stepped gables and pointed "
    "windows, a harbour of tall-masted ships behind, porters wheeling casks and timber across the square, cool morning light",
    "a renaissance exchange: a long low red brick building with rows of ornate gables and a slender green copper spire "
    "twisted like entwined dragon tails, beside a quiet canal with small sailing boats, crisp clear sky",
    "a merchants' loggia on an Italian piazza: a renaissance arcade of round stone arches under a tiled roof, merchants "
    "bargaining over bolts of silk beneath the arches, a marble fountain, terracotta houses, golden Mediterranean light",
    "an Iberian silk exchange: a late gothic stone hall with crenellated parapets and great pointed doorways, orange trees "
    "and palms in a sunny plaza, merchants in wide hats and ladies in mantillas, deep blue sky",
    "an exchange on a broad river spit in a northern imperial capital: a Greek Doric temple of pale stone on a granite "
    "embankment flanked by two tall red rostral columns, sailing ships and barges on the wide river, cold golden evening light",
    "a merchants' exchange on a narrow financial street: a massive granite Greek revival building with a giant columned "
    "portico and a low dome, brokers trading on the pavement in the open air, horse-drawn drays, brick counting houses either side, bright morning sun",
    "a rice exchange beside a river in a Japanese merchant city: long wooden halls with dark tiled roofs and paper screens, "
    "merchants in kimono signalling bids with their hands, stacks of straw rice bales on the bank, flat-bottomed boats, soft hazy light",
    "a merchants' caravanserai turned exchange: a great stone han with domed roofs and an arcaded courtyard gate, merchants "
    "in fezzes and turbans with bales of cotton and tobacco, minarets in the distance, hot afternoon light",
    "a cotton exchange in a tropical port: a white stucco building with deep shaded verandahs and arched colonnades, "
    "merchants in light linen suits, bullock carts loaded with cotton bales, palm trees, a hazy harbour behind",
], 1)}
# each great Exchange (exchanges.HOUSES) its own building, as it stood in the 19th century (owner 2026-12-02: "for all of
# the unique exchanges we have in game we should have a unique exchange building image"); its "Its Own" building
BACKDROPS.update({f"hall_{k}": d for k, d in {
    "london": "the Royal Exchange of London at a crowded street junction: a grand portico of eight tall Corinthian columns "
              "under a sculpted pediment, a slender clock tower behind, the long windowless stone wall of a great bank beside it, "
              "omnibuses, hansom cabs and brokers in top hats",
    "manchester": "a massive classical cotton exchange of soot-stained stone in an industrial city: a tall portico and a domed "
                  "corner tower, cotton merchants crowding the street, mill chimneys smoking behind, grey drizzle",
    "paris": "a Roman temple of pale stone ringed on all four sides by tall Corinthian columns, standing alone on a square of "
             "chestnut trees, wide steps crowded with brokers in top hats, carriages and omnibuses, warm afternoon light",
    "amsterdam": "an old merchants' exchange built over a city river: a Dutch renaissance brick building with an arcaded "
                 "courtyard and a small bell tower standing on arches over the water, barges beneath, tall gabled canal houses",
    "brussels": "a lavish second empire stone palace on a new boulevard: a deep columned portico over broad steps flanked by "
                "stone lions, rooftop statues and a central dome, gas lamps and carriages",
    "new_york": "a massive granite Greek revival exchange on a narrow financial street: a long row of giant Ionic columns and "
                "a low dome, brokers trading on the pavement, brick counting houses either side, horse-drawn drays",
    "chicago": "a towering granite Romanesque grain exchange with a tall clock tower closing the end of a street of new "
               "office blocks, grain wagons and cable cars below, smoke and bustle of a booming prairie city",
    "philadelphia": "a white marble Greek revival exchange on a street corner: a semicircular colonnade of Corinthian columns "
                    "crowned by a tall lantern tower, red brick houses, carriages on cobbles, bright morning",
    "berlin": "a long neo-renaissance stone exchange with a two-storey colonnade facing a river quay, barges moored on the "
              "river, a great cathedral dome beyond, Prussian officers and bankers on the embankment",
    "frankfurt": "a neo-renaissance sandstone palace with a central portico of paired columns crowned by statues, a square "
                 "with gas lamps and bankers' carriages, old half-timbered houses behind",
    "hamburg": "a sober classical exchange of rendered stone with tall round-arched windows near an old harbour, ships' masts "
               "and warehouses behind, merchants and porters with casks in the square",
    "vienna": "a palace of red brick and white stone on a broad tree-lined boulevard: neo-renaissance corner towers and a "
              "pillared entrance, fiacres and elegant crowds in the street",
    "st_petersburg": "a white Doric temple exchange on the point of an island where a great river divides, two tall red "
                     "rostral columns studded with ships' prows on either side, ships crowding the river, a golden spire across the water",
    "moscow": "a classical exchange with a colonnaded portico on a merchant street of an old Russian city, onion domes and "
              "church towers behind, sledges and merchants in fur coats in the snow",
    "milan": "a medieval merchants' palace on a piazza raised on an open arcade of pointed arches with a clock tower, the "
             "pinnacled spires of a great white marble cathedral beyond, silk merchants under the arcade",
    "madrid": "a neoclassical palace of granite and pale stone with a Corinthian portico on a leafy plaza, carriages and "
              "gentlemen in capes, bright Castilian sun",
    "barcelona": "a neoclassical stone merchants' exchange facing a Mediterranean harbour, a portico of tall columns, palm "
                 "trees, sailing ships and fishing boats along the quay",
    "lisbon": "a great riverfront square ringed by yellow arcaded buildings with a triumphal arch and an equestrian statue, "
              "merchants trading under the arcades, ships on the wide river",
    "copenhagen": "a long red brick renaissance exchange with rows of ornate sandstone gables and a green copper spire of "
                  "four twisted dragon tails, on the edge of a canal beside a palace, small boats moored",
    "stockholm": "a pale yellow classical exchange with a small cupola on a cobbled old town square, colourful merchants' "
                 "houses with stepped gables around it, a church spire, crisp northern light",
    "christiania": "a small neoclassical exchange with a temple portico by a fjord harbour, timber warehouses and sailing "
                   "ships, pine-covered hills behind",
    "zurich": "a neo-renaissance stone exchange on a lakeside promenade, snow-capped Alps beyond the lake, steamboats on the "
              "water, bankers in dark coats",
    "constantinople": "a steep street of stone banking houses climbing a hill below a tall round stone tower with a conical "
                      "roof, bankers in frock coats and fezzes, a busy harbour and domes and minarets across the water",
    "alexandria": "a cotton exchange on a Mediterranean harbour: a stone arcaded building with balconies, bales of cotton on "
                  "camel and donkey carts, steamships and felucca sails in the harbour",
    "bombay": "native share brokers in turbans and white robes trading under a vast banyan tree on a street of a colonial "
              "port city, gothic stone buildings and a clock tower behind",
    "calcutta": "a white classical exchange with a long colonnade and verandahs above a river landing, jute bales on boats, "
                "palm trees and pinnacled government buildings in the haze",
    "osaka": "a rice exchange on the bank of a river in a Japanese merchant city: open wooden halls under heavy tiled roofs, "
             "rice merchants in kimono signalling bids with their hands, straw rice bales stacked by canal boats",
    "tokyo": "a Meiji-era western-style exchange of white stucco and wood with a small clock tower beside a canal, a stone "
             "bridge, rickshaws, men in kimono and in western suits",
    "shanghai": "a riverfront of a Chinese treaty port: a row of colonial stone trading houses with deep verandahs facing a "
                "busy river of junks and steamers, Chinese and European brokers on the waterfront",
    "canton": "a row of European-style merchant houses with verandahs on a Chinese river waterfront, Chinese merchants in "
              "silk robes, junks and sampans crowding the river",
    "rio": "a white neoclassical exchange on a harbour square in a tropical capital, palm trees, coffee sacks on carts, "
           "steep green mountains rising behind the bay",
    "buenos_aires": "an Italianate stone exchange on a busy plaza, carts of hides and wool, merchants in top hats, a white "
                    "colonial cathedral, the wide brown estuary beyond",
    "mexico": "a colonial baroque palace of red volcanic stone and carved grey stone on a vast main square, merchants under "
              "arcades, a great cathedral",
    "santiago": "a French-style stone exchange on a street corner, the snow-capped Andes towering behind the city, "
                "carriages and men in ponchos",
    "montreal": "a grey stone classical exchange on a busy street of a northern river port, sleighs in the snow, church spires",
    "melbourne": "a grand Victorian stone exchange in a booming colonial city: arcades and a clock tower, crowds of the gold "
                 "rush, wide streets and gum trees",
    "sydney": "a sandstone colonial exchange with a clock tower near a harbour of tall ships, great fig trees, men in straw "
              "boaters",
}.items()})
PICTURE_SIZE = (1648, 1000)  # a multiple of 4 for DXT1 (was 1650); the event window stretches it anyway
GAME_GFX = GAME.as_posix() + "/"
RIVALRY = f"{DIR}/rival_out.dds"  # the painted "we rival" icon (SLOTS rival_out)
RIVALRY_OFF = f"{DIR}/rival_out_off.dds"
# the mod's concepts without an icon of their own (concepts.CONCEPTS): one painted object each, shown on the concept's
# tooltip and as @spec_<concept>! before its name, as vanilla's @aut! Authority
SLOTS.update({f"concept_{c}": (128, f"{V}/{fb}.dds", d + _OUTLINE) for c, fb, d in [
    ("credit_policy", "invention_icons/central_banking", "a large brass valve wheel on a short iron pipe, a thin trickle of gold coins falling from its spout"),
    ("outstanding_credit", "invention_icons/banking", "a long paper loan ledger unrolling from a brass spindle, a quill pen resting across it"),
    ("credit_ceiling", "invention_icons/central_banking", "a tall glass jar of gold coins filled exactly to a brass line marked around its side"),
    ("long_depression", "event_icons/event_trade", "a cold idle brick factory with smokeless chimneys behind a chained and padlocked iron gate, grey muted tones"),
    ("sound_finance", "invention_icons/investment_banks", "a solid granite classical column standing on three stacked gold ingots"),
    ("banking_reforms", "generic_icons/diplomatic_treaties", "a thick bound parliamentary report tied with a red ribbon, a quill and brass inkwell beside it"),
    ("intervention", "invention_icons/central_banking", "a gloved hand steadying a brass balance scale that holds a few gold coins"),
    ("market_conditions", "invention_icons/international_exchange_standards", "a round brass barometer with a cream dial and a black needle"),
    ("baseline", "invention_icons/investment_banks", "a brass and wood spirit level lying perfectly level on a short stack of gold coins"),
    ("market_mood", "invention_icons/stock_exchanges", "a brass weathervane with an arrow turning on top of a small copper cupola"),
    ("market_tie", "generic_icons/diplomatic_treaties", "two large gold coins linked together by a short heavy iron chain"),
    ("capital_flight", "invention_icons/mutual_funds", "a leather money bag with small white feathered wings flying away, a few coins falling from it"),
    ("war_news", "event_icons/event_trade", "a folded newspaper with blank grey columns beside a brass field telescope and a small cannon ball"),
    ("financial_centre", "building_icons/building_trade_center", "a small domed classical exchange building inside a gilded laurel wreath"),
    ("company_strength", "invention_icons/stock_exchanges", "an iron-bound oak strongbox with a brass company seal on its lid, share certificates tucked under it"),
    ("leverage", "invention_icons/banking", "a wooden lever on a brass fulcrum lifting a heavy stack of gold coins"),
    ("bad_debts", "timed_modifier_icons/modifier_coins_negative", "a heap of torn loan bills spilling from an open ledger, the whole object tinted dull red"),
    ("lending_standards", "invention_icons/investment_banks", "a banker's brass magnifying glass held over a loan bill with a red seal"),
    ("trust", "generic_icons/legitimacy", "a gentleman's firm handshake over a closed leather ledger with a brass clasp"),
    ("exchange", "invention_icons/stock_exchanges", "the columned front of a small classical stock exchange with a pediment and a flag on its roof"),
    ("renown", "generic_icons/prestige", "a gilded laurel wreath around a small gold medal"),
    # 2026-12-06: unpainted until art/paint.sh concept_<name>; the vanilla icon shows meanwhile
    ("speciality", "invention_icons/international_exchange_standards", "a small brass signpost with three pointed arms on a round wooden base"),
    ("charter", "company_charter_icons/investment_charter", "a rolled parchment charter tied with a red ribbon and hung with a large red wax seal"),
    ("investor_reaction", "timed_modifier_icons/modifier_coins_positive", "a brass stock ticker machine under a glass dome with a curl of paper tape spilling from it"),
]})
# 1.4.0: the Credit Network, the Finance tab's Credit block and its concept (CONCEPT_ICON), as the mod_* slots
SLOTS["credit_network"] = (120, f"{V}/timed_modifier_icons/modifier_coins_positive.dds",
                           "an open brass-cornered bank ledger with taut red cords running from its pages to three red wax bank seals set "
                           "around it, cords and seals forming a small web, bold simple shapes so it reads clearly at 48 pixels")
# the Debt Service concept (concepts.DEBT_SERVICE_LOC): named credit_ so art/paint.ps1 paints it against the credit icons
SLOTS["credit_debt_service"] = (120, f"{V}/timed_modifier_icons/modifier_coins_negative.dds",
                                "a short stack of gold coins bound to a closed leather bank ledger by a heavy dark iron chain and a "
                                "small brass padlock, bold simple shapes so it reads clearly at 24 pixels")
# the financial temperament of rulers, heirs and interest group leaders (credit_ai.TRAIT, 1 Prudent to 5 Speculator): a painting set on a vanilla
# trait card (trait_card), named credit_ so art/paint.ps1 paints it against the credit icons. Until one is painted its
# trait shows the vanilla trait icon named here
TRAIT_ART = [
    ("meticulous", "a stout iron-bound oak strongbox, shut tight, with a heavy brass padlock hanging from its hasp"),
    ("persistent", "a neat tall stack of gold coins standing under a clear glass bell jar on a dark wooden base"),
    ("tactful", "a brass banker's balance scale with its two pans hanging perfectly level, a few gold coins in each pan"),
    ("ambitious", "a black silk top hat turned upside down and brimming over with gold coins and rolled banknotes"),
    ("reckless", "two ivory dice tumbling over a loose fan of banknotes and a few scattered gold coins"),
]
for _i, (_fb, _d) in enumerate(TRAIT_ART, 1):
    SLOTS[f"credit_trait_{_i}"] = (240, f"{V}/character_trait_icons/{_fb}.dds", _d + ", bold simple shapes so it reads clearly at 32 pixels")
TRAIT_CARD = "gfx/interface/icons/character_trait_icons/meticulous.dds"  # the card the paintings are set on
TRAIT_FRAME = 30  # its frame's width: the silhouette lives inside it
TRAIT_INK = (20, 78)  # the darkest and lightest grey of vanilla's trait silhouettes, which the paintings are mapped onto


def trait_path(i):
    """The texture of financial temperament i's trait."""
    return path(f"credit_trait_{i}")


def trait_card(obj):
    """A painting on a vanilla trait card (240 x 320, drawn at 32 x 45): the card's own silhouette painted out, each
    pixel much darker than its row's paper tone taking that tone, then the painting centred a little low, as vanilla's."""
    im = Image.open(GAME / TRAIT_CARD).convert("RGBA")
    w, h = im.size
    rgb = im.convert("RGB")
    px = rgb.load()
    tone, mask = Image.new("RGB", (w, h)), Image.new("L", (w, h), 0)
    tp, mp = tone.load(), mask.load()
    for y in range(TRAIT_FRAME, h - TRAIT_FRAME + 6):
        row = [px[x, y] for x in range(TRAIT_FRAME, w - TRAIT_FRAME)]
        t = tuple(sorted(c[i] for c in row)[len(row) * 4 // 5] for i in range(3))
        for x in range(TRAIT_FRAME, w - TRAIT_FRAME):
            tp[x, y] = t
            if sum(px[x, y]) < sum(t) - 60 and y >= TRAIT_FRAME + 4 and (y < h - TRAIT_FRAME - 8 or 50 <= x < w - 50):  # not the frame's corners
                mp[x, y] = 255
    mask = mask.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2))
    card = Image.composite(tone.filter(ImageFilter.GaussianBlur(3)), rgb, mask).convert("RGBA")
    card.putalpha(im.getchannel("A"))
    obj = obj.crop(obj.getbbox() or (0, 0, *obj.size))
    obj.thumbnail((round(w * 0.74), round(h * 0.64)), Image.LANCZOS)
    # in vanilla's ink: a dark charcoal silhouette with soft shading, not a full-colour painting (2026-11-28)
    lum = obj.convert("L").filter(ImageFilter.GaussianBlur(1.2)).point(
        lambda v: round(TRAIT_INK[0] + (v / 255) ** 1.5 * (TRAIT_INK[1] - TRAIT_INK[0])))
    ink = Image.merge("RGB", (lum, lum, lum.point(lambda v: min(255, v + 4)))).convert("RGBA")
    ink.putalpha(obj.getchannel("A"))
    obj = ink
    card.alpha_composite(obj, ((w - obj.width) // 2, round(h * 0.525) - obj.height // 2))
    return card


# every concept's icon, painted or reused (concepts.CONCEPTS takes its texture from here)
CONCEPT_ICON = {"market_sector": "je_markets", "market_confidence": "je_markets", "speculative_mania": "state_mania", "financial_panic": "state_panic",
                "foreign_panic": "driver_foreign", "boom_end": "driver_crash", "correction": "ending_1", "bust": "ending_2",
                "collapse": "ending_3", "investor_interest": "driver_boom", "speculative_excess": "excess_alert",
                "blue_chip": "blue_chip", "investor_sentiment": "so_invest", "credit_network": "credit_network",
                "debt_service": "credit_debt_service", "renown": "concept_renown", "hall": "hallicon_3", "quoted_good": "lever_quote",
                "board": "lever_quote", "bubble_burst": "excess_alert", "bear_raid": "rival_raid", "press_campaign": "rival_press",
                "boom": "driver_boom", "bank_rescue": "bank_rescue", "standing": "exch_tier_2", "contest": "rival_out", "great_issue": "lever_issue",
                **{n[8:]: n for n in SLOTS if n.startswith("concept_")}}

TEXT_ICONS = [n for n in SLOTS if n.startswith(("interest_", "ending_", "blue_", "sector_"))]  # in loc as @spec_<name>!


def texticons():
    """gui/spec_texticons.gui, sized like vanilla's goods text icons."""
    return "".join(f"""texticon = {{
	icon = spec_{n}
	iconsize = {{
		texture = "{path(slot)}"
		size = {{ 22 22 }}
		offset = {{ 0 6 }}
		fontsize = 18
	}}
}}
""" for n, slot in [(n, n) for n in TEXT_ICONS] + [(c, n) for c, n in CONCEPT_ICON.items() if c not in TEXT_ICONS])


# vanilla icons measured on opaque pixels (60 icons: inventions, goods, events, modifiers, buildings): mean saturation
# 0.33, luminance spread 47, mean luminance 115. The paintings averaged 0.50 / 52 / 105, so every one loses the same
# share of saturation (a gold icon stays gold, just less loud) and is brought to vanilla's contrast and brightness.
SAT_CUT = 0.72
VANILLA_SPREAD, VANILLA_MEAN = 47, 115


def opaque_stats(im):
    px = [p for p in im.resize((96, 96)).getdata() if p[3] > 200]
    lum = [0.299 * r + 0.587 * g + 0.114 * b for r, g, b, _ in px]
    sat = [(max(p[:3]) - min(p[:3])) / max(max(p[:3]), 1) for p in px]
    mean = sum(lum) / len(lum)
    spread = (sum((x - mean) ** 2 for x in lum) / len(lum)) ** 0.5
    return sum(sat) / len(sat), spread, mean


def grade(im):
    """Bring a painting's saturation, contrast and brightness to vanilla's, never pushing them up much."""
    sat, spread, mean = opaque_stats(im)
    alpha = im.getchannel("A")
    rgb = im.convert("RGB")
    rgb = ImageEnhance.Color(rgb).enhance(SAT_CUT)
    # contrast about the object's own mean: ImageEnhance.Contrast would count the transparent background too
    m = round(mean)
    rgb = Image.blend(Image.new("RGB", rgb.size, (m, m, m)), rgb, min(1.0, max(0.75, VANILLA_SPREAD / spread)))
    rgb = ImageEnhance.Brightness(rgb).enhance(min(1.25, max(0.95, VANILLA_MEAN / mean)))
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    return out


# Boom Ending tiers: the medallion's tint (generate.UNWINDS severity), from ochre to deep red, as vanilla's acceptance
# tiers tint theirs, and the numeral badge of its commander ranks
TIER_TINT = {0: (64, 104, 84), 1: (150, 118, 52), 2: (156, 84, 38), 3: (132, 40, 32)}
NUMERALS = {1: "I", 2: "II", 3: "III"}
NUMERAL_FONT = GAME_GFX + "fonts/EBGaramond/EBGaramond-Bold.ttf"
BRONZE, DARK, CREAM = (176, 140, 78), (28, 24, 20), (246, 238, 220)


def medallion(obj, tier, side=512):
    """The painted object on a round tinted medallion with a bronze rim, and the tier's numeral in a badge below right."""
    out = Image.new("RGBA", (side, side))
    disc = Image.new("RGBA", (side, side))
    d = ImageDraw.Draw(disc)
    r, c = side * 0.46, side / 2
    tint = TIER_TINT[tier]
    for i in range(60, 0, -1):  # darker toward the rim
        k = 0.45 + 0.55 * (1 - i / 60) ** 0.6
        rr = r * i / 60
        d.ellipse((c - rr, c - rr, c + rr, c + rr), fill=tuple(round(v * k) for v in tint) + (255,))
    d.ellipse((c - r, c - r, c + r, c + r), outline=DARK, width=round(side * 0.022))
    d.ellipse((c - r + side * 0.018, c - r + side * 0.018, c + r - side * 0.018, c + r - side * 0.018),
              outline=BRONZE, width=round(side * 0.012))
    out.alpha_composite(disc)
    o = obj.copy()
    o.thumbnail((round(side * 0.76), round(side * 0.76)), Image.LANCZOS)
    out.alpha_composite(o, ((side - o.width) // 2, round(side * 0.47 - o.height / 2)))
    if not tier:  # no risk: no numeral
        return out
    b, bc = side * 0.14, (side * 0.79, side * 0.79)
    d = ImageDraw.Draw(out)
    d.ellipse((bc[0] - b, bc[1] - b, bc[0] + b, bc[1] + b), fill=DARK, outline=BRONZE, width=round(side * 0.014))
    font = ImageFont.truetype(NUMERAL_FONT, round(side * (0.17 if tier < 3 else 0.13)))
    d.text(bc, NUMERALS[tier], font=font, fill=CREAM, anchor="mm")
    return out


def rings(mod, vanilla, colours):
    """The confidence ring in each map mode colour: vanilla's round progress texture (frame 1 the track, frame 2
    the fill) with the fill's light and shade kept and tinted. Returns the names written, ring_<stage>."""
    src = Image.open(vanilla).convert("RGBA")
    h = src.height
    fill = src.crop((h, 0, 2 * h, h))
    lum = fill.convert("L")
    mean = sum(v * n for v, n in enumerate(lum.histogram(fill.getchannel("A")))) / max(1, sum(lum.histogram(fill.getchannel("A"))))
    out = []
    for name, rgb in colours.items():
        c = [int(x) for x in re.findall(r"\d+", rgb)]
        # vanilla's fill shading, its grain strengthened, around a tone as muted as vanilla's own fills
        shade = lum.point(lambda v: min(255, round((v / mean) ** 1.6 * 128)))
        avg = sum(v * n for v, n in enumerate(shade.histogram(fill.getchannel("A")))) / max(1, sum(shade.histogram(fill.getchannel("A"))))
        tinted = Image.merge("RGB", [shade.point(lambda v, ch=ch: min(255, round(v / avg * ch * 0.5))) for ch in c])
        tinted.putalpha(fill.getchannel("A"))
        img = src.copy()
        img.paste(tinted, (h, 0))
        dest = mod / DIR / f"ring_{name}.dds"
        dest.parent.mkdir(parents=True, exist_ok=True)
        img.save(dest)
        out.append(f"ring_{name}")
    return out




# every Exchange emblem reaches this far from its centre, as a fraction of its side, so all read the same size and fit
# a round frame (owner 2026-12-05: "they all need to visually basically take up the same radius")
EMBLEM_R = 0.47


def fit_round(im, r=EMBLEM_R, cut=32):
    """im on a square canvas, centred on its opaque pixels' box (alpha above cut; fainter haze may be clipped) and
    scaled so the farthest of them lies r of the side from the centre."""
    xs, ys = np.nonzero(np.asarray(im.getchannel("A")).T > cut)
    cx, cy = (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2
    side = math.ceil(np.hypot(xs + 0.5 - cx, ys + 0.5 - cy).max() / r)
    canvas = Image.new("RGBA", (side, side))
    canvas.paste(im, (round(side / 2 - cx), round(side / 2 - cy)))
    return canvas


def build(mod):
    out = []
    for name, (size, *_) in SLOTS.items():
        if not has(name):
            continue
        im = Image.open(art(name)).convert("RGBA")
        if name.startswith("law_"):
            dest = mod / DIR / f"{name}.dds"
            dest.parent.mkdir(parents=True, exist_ok=True)
            law_metal.finish(im).resize((size, size), Image.LANCZOS).save(dest)
            out.append(name)
            continue
        if name.startswith("credit_trait_"):
            dest = mod / DIR / f"{name}.dds"
            dest.parent.mkdir(parents=True, exist_ok=True)
            trait_card(grade(im)).save(dest)
            out.append(name)
            continue
        if not name.startswith("rate_"):  # the Bank Rate purses keep their paint: graded, they read washed out beside
            im = grade(im)                # vanilla's budget coins (saturation 0.50), the buttons they replace (owner 2026-12-08)
        if name.startswith("house_"):  # the Exchange emblems: house_, house_generic_, house_extra_, house_nation_
            canvas = fit_round(im)
        else:
            im = im.crop(im.getbbox() or (0, 0, *im.size))
            side = max(im.size)
            sq = Image.new("RGBA", (side, side))
            sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
            # a little breathing room like vanilla icons, then down to the size the game uses
            pad = round(side * 0.06)
            canvas = Image.new("RGBA", (side + 2 * pad, side + 2 * pad))
            canvas.paste(sq, (pad, pad))
        if name.startswith("ending_"):
            canvas = medallion(canvas, int(name[-1]))
        canvas = canvas.resize((size, size), Image.LANCZOS)
        dest = mod / DIR / f"{name}.dds"
        dest.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(dest)
        out.append(name)
    # the rivalry button's off state: a silhouette of our "we rival" icon, as vanilla's subsidized_not (its colour and
    # teal), so the toggle reads off-but-clickable as the subsidize button does. Our icon is a round shield, whose flat
    # silhouette is a plain disc, so it keeps its own light and shade, tinted teal
    src = Image.open(mod / RIVALRY).convert("RGBA")
    grey = ImageOps.colorize(ImageOps.autocontrast(src.convert("L"), cutoff=2), (20, 40, 40), (130, 200, 200)).convert("RGBA")
    grey.putalpha(src.getchannel("A").point(lambda v: round(v * 0.8)))
    (mod / RIVALRY_OFF).parent.mkdir(parents=True, exist_ok=True)
    grey.save(mod / RIVALRY_OFF)
    out.append("rival_out_off")  # generate keeps only files it was told about
    # behind the Exchange's emblem on its banner (owner 2026-12-03: "a drop shadow or something behind the exchange
    # icon"): a soft dark pool, drawn here as vanilla has no round shadow texture
    pool = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(pool).ellipse((40, 40, 216, 216), fill=215)
    shadow = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    shadow.putalpha(pool.filter(ImageFilter.GaussianBlur(26)))
    shadow.save(mod / DIR / f"{SHADOW}.dds")
    out.append(SHADOW)
    for name in PICTURES:
        if not has(name):
            continue
        im = Image.open(ART / f"{name}.png").convert("RGB")
        w, h = PICTURE_SIZE
        # the painting whole, at full height on the left (the part the event's text panel leaves clear); behind and
        # right of it the same painting blurred and darkened, so nothing is cropped or stretched
        k = max(w / im.width, h / im.height)
        back = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        back = back.crop(((back.width - w) // 2, (back.height - h) // 2, (back.width - w) // 2 + w, (back.height - h) // 2 + h))
        back = ImageEnhance.Brightness(back.filter(ImageFilter.GaussianBlur(40))).enhance(0.45)
        front = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
        fade = Image.linear_gradient("L").rotate(-90, expand=True).resize((front.width // 5, h))  # the right edge fades into the blur
        mask = Image.new("L", front.size, 255)
        mask.paste(fade, (front.width - fade.width, 0))
        back.paste(front, (0, 0), mask)
        dest = mod / DIR / f"{name}.dds"
        dest.parent.mkdir(parents=True, exist_ok=True)
        back.save(dest, pixel_format="DXT1")  # DXT1 as the backdrops: about 0.8 MB each instead of 4.7
        out.append(name)
        if not name.startswith(("picture_charter", "picture_rival")):
            continue  # only the Exchange tab and founding show a painting's banner crop
        # the Exchange tab's banner (exchanges.hero): the raw painting cropped to the banner's shape, at twice its
        # 556x350 (was 274 high; owner 2026-12-03: "I cant really see the buildings as well ... id like to see more of them")
        bw, bh = BANNER
        k = max(bw / im.width, bh / im.height)
        ban = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        top = round((ban.height - bh) * 0.35)  # a little above centre: keeps the hats
        ban.crop(((ban.width - bw) // 2, top, (ban.width - bw) // 2 + bw, top + bh)).save(mod / DIR / f"{name}_banner.dds", pixel_format="DXT1")
        out.append(f"{name}_banner")
    for name in BACKDROPS:  # the banner crop only (exchanges.hero, the popup's preview)
        if not has(name):
            continue
        im = Image.open(ART / f"{name}.png").convert("RGB")
        bw, bh = BANNER
        k = max(bw / im.width, bh / im.height)
        ban = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        top = round((ban.height - bh) * 0.35)
        dest = mod / DIR / f"{name}_banner.dds"
        dest.parent.mkdir(parents=True, exist_ok=True)
        # DXT1: 49 opaque paintings, 0.3 MB each instead of 1.8
        ban.crop(((ban.width - bw) // 2, top, (ban.width - bw) // 2 + bw, top + bh)).save(dest, pixel_format="DXT1")
        out.append(f"{name}_banner")
    gui = mod / "gui/spec_texticons.gui"
    gui.parent.mkdir(parents=True, exist_ok=True)
    gui.write_text(texticons(), encoding="utf-8-sig", newline="\n")
    return out


# where vanilla sets a concept's icon before its name: the start of its own description, and a concept that opens a
# line or a #header/#title (tooltip heads, breakdown rows). Running text keeps plain links, as vanilla's does.
_LEAD = re.compile(r"(?:^|(?<=\n)|(?<=#header )|(?<=#title )|(?<=#bold ))"
                   r"(?=\[concept_spec_(\w+)\]|\[Concept\('concept_spec_(\w+)'|\$concept_spec_(\w+)\$)")
_LINK = re.compile(r"\[concept_spec_(\w+)\]|\[Concept\('concept_spec_(\w+)'")  # a link to a concept, in either form
ICON_TAG = re.compile(r"@spec_(\w+)! (?=\[concept_spec_|\[Concept\('concept_spec_|\$concept_spec_)")


# loc keys shown as panel text (generate.panel_keys): concept icons belong in tooltips only, where they tie a link to
# its picture; panel text keeps plain links
PANEL_KEYS = set()
PANEL_ICONS = {"SPEC_FIN_HEAD2_EXCH"}  # but the Finance window's header line, the Exchange with its icon (owner 2026-12-05)


def concept_icons(key, value, allow=None):
    """value with @spec_<concept>! set before each concept that leads a line or heading, and before the concept's
    own description. Idempotent; strip_concept_icons undoes it, so translations are matched on the plain English."""
    def lead(m):
        c = m[1] or m[2] or m[3]
        return f"@spec_{c}! " if c in CONCEPT_ICON and (allow is None or c in allow) else ""
    if key in PANEL_KEYS - PANEL_ICONS:
        return strip_concept_icons(value)
    own = re.fullmatch(r"concept_spec_(\w+)_desc", key)
    if own:  # a concept's text: no icon for itself, one before the first link to each other concept
        seen = {own[1]}

        def first(m):
            c = m[1] or m[2]
            if c in seen or c not in CONCEPT_ICON or (allow is not None and c not in allow):
                return m[0]
            seen.add(c)
            return f"@spec_{c}! {m[0]}"
        return _LINK.sub(first, strip_concept_icons(value))
    return _LEAD.sub(lead, strip_concept_icons(value))


def iconed(value):
    """The concepts concept_icons set an icon for in value, for a translation to get the same ones."""
    return set(re.findall(r"@spec_(\w+)! (?=\[concept_spec_|\[Concept\('concept_spec_|\$concept_spec_)", value))


def strip_concept_icons(value):
    value = ICON_TAG.sub(lambda m: "" if m[1] in CONCEPT_ICON else m[0], value)
    return re.sub(r"^@spec_(\w+)! ", lambda m: "" if m[1] in CONCEPT_ICON else m[0], value)


if __name__ == "__main__":
    t = concept_icons("x", "#header [concept_spec_leverage]#!\n[concept_spec_bad_debts]: #N -1%#!\nSee [concept_spec_exchange].")
    assert t == "#header @spec_leverage! [concept_spec_leverage]#!\n@spec_bad_debts! [concept_spec_bad_debts]: #N -1%#!\nSee [concept_spec_exchange].", t
    d = concept_icons("concept_spec_baseline_desc", "[concept_spec_baseline] is where [concept_spec_market_confidence] goes, [concept_spec_market_confidence] again")
    assert d == "[concept_spec_baseline] is where @spec_market_confidence! [concept_spec_market_confidence] goes, [concept_spec_market_confidence] again", d
    assert concept_icons("concept_spec_baseline_desc", d) == d and iconed(d) == {"market_confidence"}
    assert concept_icons("concept_spec_baseline_desc", d, allow=set()).count("@") == 0
    assert strip_concept_icons(d).count("@") == 0 and strip_concept_icons(t).count("@") == 0
    assert concept_icons("k", "@spec_interest_keen! #v Keen#!") == "@spec_interest_keen! #v Keen#!"
    for box in ((10, 20, 50, 40), (70, 5, 90, 95)):  # a wide and a tall shape, off centre: both centred, same reach
        im = Image.new("RGBA", (120, 100))
        ImageDraw.Draw(im).rectangle(box, fill=(200, 0, 0, 255))
        c = fit_round(im)
        xs, ys = np.nonzero(np.asarray(c.getchannel("A")).T > 32)
        assert abs(xs.min() + xs.max() + 1 - c.width) <= 1 and abs(ys.min() + ys.max() + 1 - c.height) <= 1, box
        assert abs(np.hypot(xs + 0.5 - c.width / 2, ys + 0.5 - c.height / 2).max() / c.width - EMBLEM_R) < 0.02, box
    print("icons ok")
