"""The world's historical Exchanges, as vanilla's flavoured companies: an Exchange seated in one of these states
(centres._seat, var:spec_exch_seat) takes its name, emblem and lore line, var:spec_exch_house is its place in HOUSES.
Any other Exchange is "<city> Exchange" with its region's emblem (var:spec_xs_reg, centres.REGIONS).

At International Standing or higher a house holds its Famous Instrument (var:spec_instr, the prestige goods of
finance): prestige and a trade-off on two of the Exchange's hooks (centres.FX_WORDS). Seats follow the state, so a
conquered Holland or an Exchange moved to Lancashire carries the name with it.

Quoted goods (QUOTE_ON): an Exchange quotes one good on its floor for each step of Standing above Provincial
(var:spec_quote_<g>, the count var:spec_quote_n). The trust its boom's end wins or loses counts QUOTE_TRUST times
(centres.boom_end); dropping a quote while the good runs hot costs trust by how hot. A goods-backed instrument
(INSTR_GOOD) is held only while its good is quoted. The AI quotes its instrument's good, then its main goods, yearly."""
import tuning

INSTR_STAND = tuning.get("EXCH_INSTR_STAND", 2)       # International Standing
INSTR_PRESTIGE = tuning.get("EXCH_INSTR_PRESTIGE", 10)
GOLD = "has_law_or_variant = law_type:law_spec_gold_standard"
QUOTE_ON = tuning.get("EXCHANGE_ON", 1) and tuning.get("EXCH_QUOTE_ON", 1)
QUOTE_TRUST = tuning.get("EXCH_QUOTE_TRUST", 1.5)     # times a quoted good's boom-end trust result (centres.TRUST_END)
UNQUOTE_TRUST = tuning.get("EXCH_UNQUOTE_TRUST", 3)   # trust lost dropping a quote, for each Investor Interest step above Keen
QUOTE_SHARE = tuning.get("CENTRES_MAIN_SHARE", 0.01)  # centres.MAIN_SHARE: a good must be this much of our trade to quote
AI_QUOTE_W = tuning.get("EXCH_AI_QUOTE_W", 0.08)      # the AI quotes goods of at least this share of its trade
GOODS = []  # generate.main fills it before the Exchange's script is written

# key, state, name, Famous Instrument, its hooks, lore (vanilla's #lore line), emblem to paint, extra condition
HOUSES = [
    ("london", "HOME_COUNTIES", "London Stock Exchange", "Consols", {"shore": 1.15, "hype": 1.1},
     "In Capel Court the price of the Consols is read each morning as other cities read the weather.",
     "a heraldic shield with a red cross on white and a gold sword, supported by two small griffins, on a scroll", GOLD),
    ("manchester", "LANCASHIRE", "Manchester Royal Exchange", "Cotton Bills", {"tie_trade": 1.15, "crash": 1.1},
     "Under the great dome the spinners and merchants of a whole county strike their bargains on a handshake.",
     "a large glass dome of a trading hall seen from the front, with a ring of white cotton bolls around it, on a red enamel shield, no trees", ""),
    ("paris", "ILE_DE_FRANCE", "Paris Bourse", "Rentes", {"bad": 0.85, "hype": 0.9},
     "Every concierge in Paris keeps a little Rente, and every minister watches its price.",
     "the columned front of the Palais Brongniart in gold on a deep blue enamel oval with a laurel border", ""),
    ("amsterdam", "HOLLAND", "Amsterdam Beurs", "Dutch Loans", {"lure": 1.15, "bad": 1.1},
     "The oldest bourse in the world has lent to half the crowned heads of Europe.",
     "three white saltire crosses stacked on a black pale, on a red shield under a small gold crown", ""),
    ("brussels", "FLANDERS", "Brussels Bourse", "Société Générale Shares", {"blue": 1.15, "crash": 1.1},
     "One great bank owns half the mines and mills of the kingdom, and its shares trade here.",
     "a golden lion rampant on a black shield inside a gilded oval cartouche", ""),
    ("new_york", "NEW_YORK", "New York Stock Exchange", "Railroad Bonds", {"blue": 1.15, "burst": 1.15},
     "Under a buttonwood tree two dozen brokers once agreed their terms; now a continent's railroads are sold on Wall Street.",
     "a buttonwood tree in a round brass seal with a ring of small stars, green patina in the recesses", ""),
    ("chicago", "ILLINOIS", "Chicago Board of Trade", "Wheat Futures", {"crash": 0.85, "hype": 0.9},
     "The prairie's whole harvest is bought and sold in the pit before a single ear is cut.",
     "a sheaf of golden wheat crossed with a plough on a dark green enamel octagon with a gold rim", ""),
    ("philadelphia", "PENNSYLVANIA", "Philadelphia Stock Exchange", "Canal Shares", {"tie_inv": 1.15, "burst": 1.1},
     "America's first exchange still counts its canals and coal roads among the soundest of investments.",
     "a cracked bronze bell over a keystone, on a round ivory medallion with a blue rim", ""),
    ("berlin", "BRANDENBURG", "Berlin Börse", "Great Bank Shares", {"loss": 0.85, "ceiling": 0.9},
     "The great banks of Berlin sit on the boards of the companies they lend to, and they lend with care.",
     "a black eagle with spread wings on a white shield, a small bear on its breast, in an iron-grey frame", ""),
    ("frankfurt", "HESSE", "Frankfurt Börse", "Sovereign Loans", {"lure": 1.15, "panic": 1.1},
     "From a narrow street of counting-houses the bankers of Frankfurt float the debts of empires.",
     "a white eagle on a red shield before five crossed gold arrows bound with a ribbon", ""),
    ("hamburg", "ELBE", "Hamburg Börse", "Bills on Hamburg", {"tie_trade": 1.15, "flight": 1.1},
     "A bill drawn on Hamburg is good in every port from Valparaíso to Riga.",
     "a white three-towered castle gate on a red shield, a small ship's anchor below it", ""),
    ("vienna", "AUSTRIA", "Vienna Börse", "Gründer Shares", {"hype": 1.15, "burst": 1.15},
     "New companies are founded here faster than their builders can lay a single brick.",
     "a gold double-headed eagle on a black and gold ground in a round frame with a laurel wreath", ""),
    ("st_petersburg", "INGRIA", "St Petersburg Exchange", "Imperial Loans", {"rescue": 0.85, "hype": 0.9},
     "The Treasury sets the tone on the Neva, and the exchange takes care to follow it.",
     "two crossed silver anchors under a gold sceptre on a red shield, a rostral column behind", ""),
    ("moscow", "MOSCOW", "Moscow Exchange", "Merchant Bills", {"tie_trade": 1.1, "ceiling": 0.9},
     "Old-believer merchants trade here by their word, and their word is worth more than paper.",
     "a mounted rider slaying a dragon in silver on a red shield, a small gold bundle of grain", ""),
    ("milan", "LOMBARDY", "Milan Borsa", "Silk Bills", {"tie_trade": 1.1, "crash": 1.1},
     "Raw silk from a hundred valleys is pledged here against bills on Lyon and London.",
     "a red cross on a white shield beside a skein of golden silk on a spool, in a gilded frame", ""),
    ("madrid", "NEW_CASTILE", "Madrid Bolsa", "Railway Concessions", {"lure": 1.1, "burst": 1.15},
     "Concessions for railways yet unbuilt change hands here at prices that would buy the railway twice.",
     "a bear standing against a strawberry tree on a silver shield under a gold crown", ""),
    ("barcelona", "CATALONIA", "Barcelona Bolsa", "Gold Fever Shares", {"hype": 1.15, "panic": 1.15},
     "When the vines of France fail, Barcelona grows rich, and its clerks buy shares in anything at all.",
     "four red vertical stripes on gold on a lozenge, a small spinning wheel beneath", ""),
    ("lisbon", "ESTREMADURA", "Lisbon Exchange", "Colonial Loans", {"lure": 1.1, "bad": 1.1},
     "The merchants of the Praça do Comércio lend on the strength of colonies they have never seen.",
     "a sailing ship with two black ravens on a gold ground, in a round blue and white tiled medallion", ""),
    ("copenhagen", "ZEALAND", "Copenhagen Børsen", "Sound Dues Bills", {"tie_trade": 1.15, "credit": 0.9},
     "Under a spire of four twisted dragons' tails the Baltic's trade is reckoned and settled.",
     "a tall twisted spire made of four intertwined green copper dragon tails, standing upright on a gabled red brick roof, on a white and red enamel lozenge, no ships", ""),
    ("stockholm", "SVEALAND", "Stockholm Exchange", "Iron Bonds", {"blue": 1.1, "hype": 0.9},
     "Swedish iron is the best in the world, and so the bonds secured on it are the dullest and the safest.",
     "three gold crowns on a blue shield above a dark iron ingot with a stamped mark", ""),
    ("christiania", "EASTERN_NORWAY", "Christiania Exchange", "Shipping Shares", {"tie_trade": 1.15, "crash": 1.1},
     "Half the town owns a share in some ship, and the other half owns a share in two.",
     "a golden lion holding an axe on a red shield, a small sailing ship below", ""),
    ("zurich", "EAST_SWITZERLAND", "Zürich Exchange", "Swiss Deposits", {"shore": 1.2, "credit": 0.85},
     "Money that fears its own government crosses the mountains and asks no questions here.",
     "a white cross on a red square shield above a small steel strongbox with a brass keyhole", ""),
    ("constantinople", "EASTERN_THRACE", "Galata Bourse", "Ottoman Consolidated Debt", {"lure": 1.15, "bad": 1.2},
     "In the lanes of Galata the Sultan's bonds are bought by bankers who expect to be paid in tobacco and salt.",
     "a white crescent and star on a red oval within a gilded Ottoman frame, a small tower beside it", ""),
    ("alexandria", "LOWER_EGYPT", "Alexandria Cotton Exchange", "Cotton Futures", {"crash": 0.85, "flight": 0.9},
     "Egypt's long-staple cotton is sold here before it has left the Nile.",
     "an open cotton boll on its stem before a small lighthouse, on a sand-coloured round seal", ""),
    ("bombay", "BOMBAY", "Bombay Brokers' Exchange", "Cotton Shares", {"hype": 1.15, "crash": 1.15},
     "Under a banyan tree in Dalal Street the brokers made and lost fortunes on cotton in a single season.",
     "a spreading banyan tree on a round saffron and gold medallion with a ring of small beads", ""),
    ("calcutta", "WEST_BENGAL", "Calcutta Exchange", "Jute Shares", {"tie_inv": 1.1, "crash": 1.1},
     "The jute mills of the Hooghly raise their capital here, from Scots agents and Marwari financiers alike.",
     "a bundle of golden jute fibre tied with a cord before a river boat sail, on a dark green round seal", ""),
    ("osaka", "KANSAI", "Dōjima Rice Exchange", "Rice Tickets", {"crash": 0.85, "credit": 0.9},
     "The world's first futures market traded rice that had not yet been grown, by the light of a burning fuse.",
     "a straw rice bale bound with rope and a slow-match fuse, on a round black lacquer seal with a gold rim", ""),
    ("tokyo", "KANTO", "Tokyo Stock Exchange", "Kōsai Bonds", {"ceiling": 1.1, "bad": 1.1},
     "The bonds that paid off the samurai now pay for the new nation's mills and railways.",
     "a stylized gold chrysanthemum on a vermilion lacquer roundel with a thin black rim", ""),
    ("shanghai", "SUZHOU", "Shanghai Sharebrokers' Association", "Treaty Port Shares", {"lure": 1.1, "flight": 1.1},
     "On the Bund the shares of steamship lines and godowns change hands in three currencies at once.",
     "a small junk with a square sail before a domed customs house, on a round jade green seal", ""),
    ("canton", "GUANGDONG", "Canton Cohong", "Hong Bills", {"tie_trade": 1.15, "raid": 1.1},
     "Thirteen merchant houses hold the empire's trade with the barbarians, and their bills are good everywhere.",
     "a lacquered red merchant's seal with a coiled dragon around a square-holed coin, gold edging", ""),
    ("rio", "RIO_DE_JANEIRO", "Rio de Janeiro Bolsa", "Coffee Bills", {"lure": 1.1, "crash": 1.1},
     "Every bag of coffee leaving the bay is already pledged against a bill on London.",
     "a coffee branch with red berries around an armillary sphere, on a round green and gold medallion", ""),
    ("buenos_aires", "BUENOS_AIRES", "Buenos Aires Bolsa", "Cédulas", {"lure": 1.2, "panic": 1.15},
     "Mortgage bonds on the endless pampa sell in London faster than the land can be surveyed.",
     "a rising sun with a face over two clasped hands holding a pike, on a sky blue and white oval", ""),
    ("mexico", "MEXICO", "Mexico City Exchange", "Silver Bills", {"credit": 1.1, "crash": 1.1},
     "The world still counts in Mexican silver dollars, and the bills drawn on them are minted here.",
     "an eagle on a cactus holding a serpent, before a stack of silver coins, in a round silver frame", ""),
    ("santiago", "SANTIAGO", "Santiago Bolsa", "Nitrate Shares", {"hype": 1.1, "burst": 1.1},
     "Every ship that leaves the desert ports carries nitrate, and every clerk in Santiago holds a share of it.",
     "a white five-pointed star on blue above red, before a sack of white nitrate crystals, round seal", ""),
    ("montreal", "QUEBEC", "Montreal Stock Exchange", "Timber Bonds", {"tie_inv": 1.1, "ceiling": 0.9},
     "The fur trade's old counting-houses now finance the timber, canals and railways of a whole dominion.",
     "a beaver on a log beneath a maple leaf, on a round dark red enamel badge with a gold rim", ""),
    ("melbourne", "VICTORIA", "Melbourne Stock Exchange", "Gold Mining Scrip", {"hype": 1.15, "crash": 1.15},
     "Scrip in deep leads and quartz reefs sells in Collins Street before the shaft is sunk.",
     "a gold nugget and a miner's pick crossed with a shovel, under a small Southern Cross, round navy seal", ""),
    ("sydney", "NEW_SOUTH_WALES", "Sydney Stock Exchange", "Wool Bills", {"tie_trade": 1.1, "credit": 0.9},
     "The colony's wool clip is sold in London and pledged here months before shearing.",
     "a ram's head over a golden fleece on a round sky blue medallion with a gold rim", ""),
]
# the emblems of every other Exchange, by centres.REGIONS (var:spec_xs_reg 1..6)
GENERIC = [
    "a small classical exchange hall with four columns and a clock in its pediment, in grey stone on a round bronze seal",
    "a colonial arcaded customs house with a bell tower, on a round terracotta seal",
    "a brick exchange building with a cupola and a weather vane, on a round dark green seal",
    "a domed caravanserai gate with a pointed arch over a merchant's scale, on a round turquoise tiled seal",
    "a merchant's brass scale hanging over a bale of cloth before a carved gateway, on a round saffron seal",
    "a pagoda-roofed counting house with a string of square-holed coins, on a round dark red lacquer seal",
]
# emblems only for picking on the founding panel
EXTRA = [
    "a charging bull with lowered horns, on a round dark green seal",
    "a rearing bear, on a round deep red seal",
    "a three-masted merchant ship under full sail over waves, on a round navy blue seal",
    "a domed straw beehive skep with honeybees flying around it, symbol of industry, on a round ochre yellow seal (no staff, no snakes, no wings)",
    "a winged caduceus staff of Mercury with two snakes, on a round silver seal",
    "a lighthouse throwing rays over a harbour, on a round slate blue seal",
]
# a country's own emblem, for an Exchange whose seat is no historical house's: (tag, emblem)
NATIONS = [
    ("SAR", "the white cross of Savoy on red beneath a crown, over a bale of silk, on a round red seal"),
    ("TUS", "the Florentine red lily over a gold florin coin, on a round cream seal"),
    ("SIC", "Mount Vesuvius smoking over the Bay of Naples with a moored felucca, on a round blue seal"),
    ("PAP", "the crossed keys of Saint Peter over a sack of coins, on a round gold and white seal"),
    ("ITA", "a laurel-wreathed Italia head beside a bundle of wheat, on a round green, white and red seal"),
    ("BAV", "white and blue lozenges behind a beer barrel and a hop vine, on a round sky blue seal"),
    ("SAX", "the green crancelin bend over a Leipzig trade-fair bale and scales, on a round black and gold seal"),
    ("WUR", "three black antlers over a vineyard and a wine press, on a round gold seal"),
    ("HAN", "the white horse of Hanover leaping over a merchant's ledger, on a round red seal"),
    ("GER", "a black imperial eagle clutching a bundle of share certificates, on a round gold seal"),
    ("BAD", "a red diagonal band over a Rhine barge laden with timber, on a round yellow seal"),
    ("HUN", "the Holy Crown of Hungary over a sheaf of wheat and the Danube, on a round red and green seal"),
    ("POL", "a white eagle over a Warsaw merchant's counting table, on a round crimson seal"),
    ("KRA", "a fortified city gate with three towers over a salt block, on a round blue seal"),
    ("GRE", "the owl of Athena perched on a silver drachma coin, on a round blue and white seal"),
    ("SER", "a double-headed white eagle over a herd of pigs and an oak, on a round red seal"),
    ("ROM", "an eagle with a cross in its beak over an oil derrick and wheat, on a round blue and yellow seal"),
    ("BUL", "a golden lion rampant over a basket of roses, on a round dark red seal"),
    ("NOR", "a golden lion with an axe over a herring boat, on a round red seal"),
    ("FIN", "a crowned lion with a sword standing over a log raft on a lake, on a round crimson seal"),
    ("IRE", "a golden harp beside a bale of linen, on a round green seal"),
    ("PER", "the lion and sun over a woven carpet, on a round turquoise seal"),
    ("TUN", "a crescent over a merchant galley and olive branches, on a round red seal"),
    ("MOR", "a green interlaced star over a camel caravan, on a round deep red seal"),
    ("ETH", "the crowned Lion of Judah holding a cross over coffee branches, on a round green, gold and red seal"),
    ("TRN", "a miner's pick and a gold nugget beneath a wagon, on a round green seal"),
    ("ORA", "an orange tree over an ox wagon on the veld, on a round orange seal"),
    ("SAF", "a springbok over a heap of gold ore and a diamond, on a round dark green seal"),
    ("AFG", "a domed mosque gate behind crossed swords and a pomegranate, on a round black seal"),
    ("PAN", "a Sikh khanda emblem over the five rivers of the Punjab, on a round saffron seal"),
    ("HYD", "the Charminar arches over a heap of diamonds, on a round yellow seal"),
    ("SIA", "a white elephant over a sheaf of rice, on a round red seal"),
    ("BUR", "a golden peacock over a teak log raft on a river, on a round dark green seal"),
    ("KOR", "a red and blue taeguk over a bundle of ginseng roots, on a round white seal"),
    ("DAI", "a golden dragon over a sampan loaded with rice sacks, on a round yellow seal"),
    ("PHI", "a sun with eight rays over a bundle of abaca hemp, on a round blue and red seal"),
    ("HAW", "a royal feather helmet over sugar cane and a whaling ship, on a round red and yellow seal"),
    ("CAN", "a beaver gnawing a maple log beside a timber raft, on a round red seal"),
    ("NZL", "a southern cross of four stars over a flock of sheep and a wool bale, on a round navy seal"),
    ("GCO", "a condor over a cornucopia of coffee and gold, on a round yellow, blue and red seal"),
    ("CLM", "a condor over a coffee branch and an emerald, on a round yellow seal"),
    ("PEU", "a vicuna over a guano heap and a sailing ship, on a round red and white seal"),
    ("BOL", "the silver mountain of Potosi with a mine entrance, on a round red, yellow and green seal"),
    ("VNZ", "a galloping white horse over cacao pods, on a round yellow seal"),
    ("URU", "a sun of May over a herd of cattle and a hide, on a round sky blue seal"),
    ("PRG", "a lion and a liberty cap over yerba mate leaves, on a round red and blue seal"),
    ("ECU", "a condor over a snow-capped volcano and a banana bunch, on a round yellow seal"),
    ("CUB", "a palm tree over sugar cane and a cigar bundle, on a round blue seal"),
    ("TEX", "a lone star over a cotton bale and a longhorn, on a round blue seal"),
    ("CSA", "a cotton bale and a magnolia flower beside a riverboat, on a round grey seal"),
    ("UCA", "five volcanoes between two seas with a rising sun over indigo plants, on a round blue seal"),
    ("HAI", "a royal palm with a liberty cap over coffee branches and cannons, on a round blue and red seal"),
    ("DEI", "a VOC-style spice ship over nutmeg and pepper, on a round orange seal"),
]
# the designer's name styles: (before the city, after it). Unset is the Exchange's own name: its house's, else the
# city in its country's language (LANG); style 1 is its house's landmark (LANDMARKS), skipped where there is none
STYLES = [("", " Stock Exchange"), ("", " Bourse"), ("Royal Exchange of ", ""), ("", " Börse"), ("Bolsa de ", ""),
          ("", " Board of Trade"), ("Merchants' Hall of ", ""), ("", " Commodity Exchange"), ("", " Beurs"), ("Borsa di ", ""),
          ("", " Corn Exchange"), ("", " Royal Exchange"), ("", " Mercantile Exchange"), ("", " Bankers' Exchange")]
# an Exchange's own name by its primary culture's language, first match: (language trait, before, after)
LANG = [("germanophone", "", " Börse"), ("francophone", "Bourse de ", ""), ("hispanophone", "Bolsa de ", ""),
        ("lusophone", "Bolsa de ", ""), ("italian", "Borsa di ", ""), ("dutch", "Beurs van ", ""),
        ("scandinavian", "", " Børs"), ("oghuz", "", " Borsası"), ("east_slavic", "", " Birzha"),
        ("japanese", "", " Torihikijo"), ("mandarin", "", " Jiaoyisuo"), ("yue", "", " Jiaoyisuo"), ("korean", "", " Georaeso"),
        ("greek", "", " Chrimatistirio"), ("arabic", "", " Bourse")]
LANDMARKS = {"new_york": "Wall Street", "london": "Change Alley", "paris": "Palais Brongniart", "amsterdam": "Damrak",
             "tokyo": "Kabutocho", "osaka": "Dojima Rice Exchange", "bombay": "Dalal Street", "shanghai": "The Bund",
             "chicago": "LaSalle Street", "philadelphia": "Merchants' Exchange", "st_petersburg": "Strelka Bourse",
             "vienna": "Schottenring", "berlin": "Burgstrasse", "brussels": "Palais de la Bourse", "constantinople": "Galata",
             "hamburg": "Adolphsplatz", "milan": "Piazza Affari", "calcutta": "Dalhousie Square"}
KEYS = [h[0] for h in HOUSES]
N = {k: i + 1 for i, k in enumerate(KEYS)}
# the goods-backed instruments: held only while the good is quoted (the rest are debt, bills and shares)
INSTR_GOOD = {"manchester": "fabric", "chicago": "grain", "osaka": "grain", "milan": "silk", "stockholm": "iron",
              "christiania": "clippers", "alexandria": "fabric", "bombay": "fabric", "calcutta": "fabric", "rio": "coffee",
              "montreal": "wood", "sydney": "fabric", "santiago": "fertilizer", "canton": "tea"} if QUOTE_ON else {}


def icon(k):
    import icons
    return icons.path(f"house_{k}")


def month(t):
    """Monthly, after the seat: which house the Exchange is, and whether it holds its Famous Instrument."""
    u = t + "\t"
    out = f"{t}if = {{\n{u}limit = {{ exists = var:spec_exch_seat }}\n"
    for i, (k, state, *_) in enumerate(HOUSES):
        out += (f"{u}{'if' if i == 0 else 'else_if'} = {{\n{u}\tlimit = {{ var:spec_exch_seat = {{ state_region = s:STATE_{state} }} }}\n"
                f"{u}\tset_variable = {{ name = spec_exch_house value = {N[k]} }}\n{u}}}\n")
    out += f"{u}else = {{\n{u}\tremove_variable = spec_exch_house\n{u}}}\n{t}}}\n{t}else = {{\n{u}remove_variable = spec_exch_house\n{t}}}\n"
    # the country's own emblem (NATIONS), for an Exchange in no house's seat
    out += "".join(f"{t}{'if' if j == 0 else 'else_if'} = {{\n{u}limit = {{ c:{tag} ?= this }}\n"
                   f"{u}set_variable = {{ name = spec_exch_nat value = {j + 1} }}\n{t}}}\n" for j, (tag, _) in enumerate(NATIONS))
    out += f"{t}else = {{\n{u}remove_variable = spec_exch_nat\n{t}}}\n"
    # a house with its own condition (London's gold) is barred without it
    bar = "".join(f" AND = {{ var:spec_exch_house = {N[k]} NOT = {{ {cond} }} }}" for k, *_, cond in HOUSES if cond)
    bar += "".join(f" AND = {{ var:spec_exch_house = {N[k]} NOT = {{ has_variable = spec_quote_{g} }} }}" for k, g in INSTR_GOOD.items())
    return out + (f"{t}if = {{\n{u}limit = {{\n{u}\thas_variable = spec_exch_house\n{u}\thas_variable = spec_exch_stand\n"
                  f"{u}\tvar:spec_exch_stand >= {INSTR_STAND}\n" + (f"{u}\tNOR = {{{bar} }}\n" if bar else "") + f"{u}}}\n"
                  f"{u}set_variable = {{ name = spec_instr value = var:spec_exch_house }}\n"
                  f"{u}if = {{\n{u}\tlimit = {{ NOT = {{ has_modifier = spec_exch_instrument }} }}\n{u}\tadd_modifier = {{ name = spec_exch_instrument }}\n{u}}}\n{t}}}\n"
                  f"{t}else = {{\n{u}remove_variable = spec_instr\n"
                  f"{u}if = {{\n{u}\tlimit = {{ has_modifier = spec_exch_instrument }}\n{u}\tremove_modifier = spec_exch_instrument\n{u}}}\n{t}}}\n")


def clear_vars():
    return ["spec_exch_house", "spec_exch_nat", "spec_instr"] +(["spec_quote_n"] + [f"spec_quote_{g}" for g in GOODS] if QUOTE_ON else [])


CLEAR_MODS = ["spec_exch_instrument"]

# -- quoted goods ------------------------------------------------------------------------------------------

SLOT_FREE = "OR = { NOT = { has_variable = spec_quote_n } var:spec_quote_n < var:spec_exch_stand }"


def _chain(body, trigger=False):
    """One branch per good, picked by scope:spec_good (levers._chain)."""
    pre = "trigger_" if trigger else ""
    return "".join(f"\t{pre}{'if' if i == 0 else 'else_if'} = {{\n\t\tlimit = {{ scope:spec_good = {{ this = g:{g} }} }}\n"
                   f"\t\t{body(g)}\n\t}}\n" for i, g in enumerate(GOODS))


def quote_script():
    """{mod path: text}: the quote's trigger, toggle effect and scripted GUI."""
    import centres
    hot = f"var:spec_word_$G$ subtract = 4 multiply = {UNQUOTE_TRUST:g}"
    lose = centres._record_trust(centres._lose(hot, "\t\t\t"), "goods", "\t\t\t")
    triggers = f"""# quoting good G, or dropping it (exchanges.py)
spec_quote_free = {{
	trigger_if = {{
		limit = {{ NOT = {{ has_variable = spec_quote_$G$ }} }}
		custom_tooltip = {{
			text = spec_quote_slot_tt
			has_variable = spec_exch_stand
			var:spec_exch_stand >= 1
			{SLOT_FREE}
		}}
		custom_tooltip = {{
			text = spec_quote_traded_tt
			spec_weight_$G$ >= {QUOTE_SHARE:g}
		}}
	}}
}}

spec_can_quote = {{
{_chain(lambda g: f"spec_quote_free = {{ G = {g} }}", trigger=True)}}}
"""
    effects = f"""spec_quote_toggle = {{
	if = {{
		limit = {{ has_variable = spec_quote_$G$ }}
		remove_variable = spec_quote_$G$
		change_variable = {{ name = spec_quote_n add = -1 }}
		if = {{
			limit = {{ has_variable = spec_centre_trust var:spec_word_$G$ >= 5 }}
{lose}		}}
	}}
	else = {{
		set_variable = {{ name = spec_quote_$G$ value = 1 }}
		if = {{
			limit = {{ NOT = {{ has_variable = spec_quote_n }} }}
			set_variable = {{ name = spec_quote_n value = 0 }}
		}}
		change_variable = {{ name = spec_quote_n add = 1 }}
	}}
}}
"""
    sguis = f"""spec_sgui_quote = {{
	scope = country
	saved_scopes = {{ spec_good }}
	is_valid = {{ spec_can_quote = yes }}
	effect = {{
		if = {{
			limit = {{ spec_can_quote = yes }}
{_chain(lambda g: f"spec_quote_toggle = {{ G = {g} }}")}		}}
	}}
}}
"""
    return {"common/scripted_triggers/spec_quote_triggers.txt": triggers,
            "common/scripted_effects/spec_quote_effects.txt": effects,
            "common/scripted_guis/spec_quote_sguis.txt": sguis}


def ai_quote(t):
    """Yearly, global scope: each AI Exchange of National Standing or better fills its free quotes, its instrument's
    good first, then its goods of at least AI_QUOTE_W of its trade in a fixed order. It never drops one."""
    if not QUOTE_ON:
        return ""
    u = t + "\t"
    one = lambda g, extra: (f"{u}if = {{\n{u}\tlimit = {{ {extra}{SLOT_FREE} NOT = {{ has_variable = spec_quote_{g} }} "
                            f"spec_weight_{g} >= {{w}} }}\n{u}\tspec_quote_toggle = {{ G = {g} }}\n{u}}}\n")
    body = "".join(one(g, f"var:spec_exch_house ?= {N[k]} ").replace("{w}", f"{QUOTE_SHARE:g}") for k, g in INSTR_GOOD.items())
    body += "".join(one(g, "").replace("{w}", f"{AI_QUOTE_W:g}") for g in GOODS)
    return (f"{t}# the AI's quoted goods (exchanges.py)\n{t}every_country = {{\n"
            # spec_weight_<g> divides by spec_mv_total: without it 362 Div/0 a year (2026-12-02 log)
            f"{u}limit = {{ is_player = no has_variable = spec_exch_stand var:spec_exch_stand >= 1 "
            f"has_variable = spec_mv_total var:spec_mv_total > 0 }}\n{body}{t}}}\n")


def tail(hook):
    """A script value's tail for the hook: the held instrument's multiplier."""
    return "".join(f"\tif = {{\n\t\tlimit = {{ var:spec_instr ?= {N[k]} }}\n\t\tmultiply = {fx[hook]:g}\n\t}}\n"
                   for k, _, _, _, fx, *_ in HOUSES if hook in fx)


MODIFIER = f"""spec_exch_instrument = {{
	icon = gfx/interface/icons/timed_modifier_icons/modifier_coins_positive.dds
	country_prestige_add = {INSTR_PRESTIGE}
}}
"""


def custom_loc():
    """Customizable localization by the Exchange's house (vanilla's GetCustom): its name, emblem, lore and instrument."""
    def one(name, keyf, generic=None):
        out = f"spec_exch_{name} = {{\n\ttype = country\n\trandom_valid = no\n"
        out += "".join(f"\ttext = {{\n\t\ttrigger = {{ var:spec_exch_house ?= {N[k]} }}\n\t\tlocalization_key = {keyf(k)}\n\t}}\n" for k in KEYS)
        if generic:
            out += "".join(f"\ttext = {{\n\t\ttrigger = {{ var:spec_xs_reg ?= {r} }}\n\t\tlocalization_key = {generic(r)}\n\t}}\n"
                           for r in range(1, len(GENERIC)))
            out += f"\ttext = {{\n\t\tlocalization_key = {generic(len(GENERIC))}\n\t}}\n"
        return out + "}\n"
    def style(part):
        return (f"spec_exch_{part} = {{\n\ttype = country\n\trandom_valid = no\n"
                + "".join(f"\ttext = {{\n\t\ttrigger = {{ var:spec_exch_style ?= {s} }}\n\t\tlocalization_key = SPEC_EXCH_{part.upper()}_{s}\n\t}}\n"
                          for s in range(2, len(STYLES) + 2)) + "}\n")
    def lang(part):
        out = f"spec_exch_l{part} = {{\n\ttype = country\n\trandom_valid = no\n"
        out += "".join(f"\ttext = {{\n\t\ttrigger = {{ any_primary_culture = {{ has_discrimination_trait = language_{t} }} }}\n"
                       f"\t\tlocalization_key = SPEC_EXCH_L{part.upper()}_{t}\n\t}}\n" for t, *_ in LANG)
        return out + f"\ttext = {{\n\t\tlocalization_key = SPEC_EXCH_L{part.upper()}\n\t}}\n}}\n"
    land = ("spec_exch_landmark = {\n\ttype = country\n\trandom_valid = no\n"
            + "".join(f"\ttext = {{\n\t\ttrigger = {{ var:spec_exch_house ?= {N[k]} }}\n\t\tlocalization_key = SPEC_HOUSE_LAND_{k}\n\t}}\n" for k in LANDMARKS)
            + "\ttext = {\n\t\tlocalization_key = SPEC_EXCH_NO_LAND\n\t}\n}\n")
    return (one("name", lambda k: f"SPEC_HOUSE_{k}") + one("lore", lambda k: f"SPEC_HOUSE_LORE_{k}", lambda r: "SPEC_HOUSE_LORE_G")
            + one("instr", lambda k: f"SPEC_HOUSE_INSTR_{k}") + one("instr_tt", lambda k: f"SPEC_HOUSE_INSTR_TT_{k}")
            + style("pre") + style("post") + lang("pre") + lang("post") + land)


H, G, E = len(HOUSES), len(GENERIC), len(EXTRA)
EMBLEMS = H + G + E + len(NATIONS)  # the picker's order: houses, regions, symbols, nations
NSTYLE = len(STYLES) + 1  # 1 the landmark, then STYLES
HAS_LAND = "OR = { " + " ".join(f"var:spec_exch_house ?= {N[k]}" for k in LANDMARKS) + " }"


def found_script():
    """{mod path: text}: the designer's pickers. Name and emblem arrows cycle a variable through 1..n and back to unset
    (the Exchange's own); a name past the landmark it lacks steps on; each emblem in the grid has its own button."""
    def cyc(var, n, step, skip=""):
        first, back = (1, f"var:{var} > {n}") if step > 0 else (n, f"var:{var} < 1")
        hop = (f"\t\tif = {{\n\t\t\tlimit = {{ has_variable = {var} {skip} }}\n\t\t\tchange_variable = {{ name = {var} add = {step} }}\n\t\t}}\n"
               if skip else "")
        return (f"\t\tif = {{\n\t\t\tlimit = {{ NOT = {{ has_variable = {var} }} }}\n\t\t\tset_variable = {{ name = {var} value = {first} }}\n\t\t}}\n"
                f"\t\telse = {{\n\t\t\tchange_variable = {{ name = {var} add = {step} }}\n\t\t}}\n{hop}"
                f"\t\tif = {{\n\t\t\tlimit = {{ has_variable = {var} {back} }}\n\t\t\tremove_variable = {var}\n\t\t}}\n")
    sg = lambda name, body: f"{name} = {{\n\tscope = country\n\teffect = {{\n{body}\t}}\n}}\n"
    no_land = f"var:spec_exch_style = 1 NOT = {{ {HAS_LAND} }}"
    out = ""
    for d, step in (("next", 1), ("prev", -1)):
        out += sg(f"spec_sgui_exch_style_{d}", cyc("spec_exch_style", NSTYLE, step, no_land))
    pick = lambda i: (f"\t\tset_variable = {{ name = spec_exch_style value = {i} }}\n" if i else "\t\tremove_variable = spec_exch_style\n")
    out += sg("spec_sgui_exch_style_random", "\t\trandom_list = {\n" + "".join(
        f"\t\t\t1 = {{\n\t{pick(i)}\t\t\t}}\n" for i in [0] + list(range(2, NSTYLE + 1))) + "\t\t}\n")
    out += sg("spec_sgui_exch_emblem_0", "\t\tremove_variable = spec_exch_emblem\n")
    out += "".join(sg(f"spec_sgui_exch_emblem_{i}", f"\t\tset_variable = {{ name = spec_exch_emblem value = {i} }}\n")
                   for i in range(1, EMBLEMS + 1))
    return {"common/scripted_guis/spec_exch_found_sguis.txt": out}


def build(write):
    write("common/customizable_localization/spec_exch_custom_loc.txt", custom_loc())
    for rel, text in found_script().items():
        write(rel, text)
    if QUOTE_ON:
        assert GOODS, "generate.main sets exchanges.GOODS"
        for rel, text in quote_script().items():
            write(rel, text)


def _lines(fx):
    from centres import FX_WORDS, FX_LINE
    def one(hook, x):
        good = FX_WORDS[hook][1]
        col = "v" if not good else "P" if (x > 1) == (good > 0) else "N"
        return f"#{col} {x - 1:+.0%}#! {FX_LINE[hook]}"
    return "\\n".join(one(h, x) for h, x in fx.items())


def name_keys():
    """SPEC_EXCH_NAME (the tab's Country) and SPEC_EXCH_NAME_ME (the player): the designer's pick (the house's landmark,
    or a style around the city), else the Exchange's own: its house's name, else the city in its country's language."""
    out = ""
    for me, c in (("", "Country"), ("_ME", "GetPlayer")):
        var = lambda n: f"{c}.MakeScope.Var('{n}')"
        land = f"EqualTo_CFixedPoint({var('spec_exch_style')}.GetValueWithDefault('(CFixedPoint)0'), '(CFixedPoint)1')"
        out += (f" SPEC_EXCH_NAME{me}: \"[SelectLocalization({var('spec_exch_style')}.IsSet, 'SPEC_EXCH_PICKED{me}', 'SPEC_EXCH_OWN{me}')]\"\n"
                f" SPEC_EXCH_PICKED{me}: \"[SelectLocalization({land}, 'SPEC_EXCH_LAND{me}', 'SPEC_EXCH_STYLED{me}')]\"\n"
                f" SPEC_EXCH_LAND{me}: \"[{c}.GetCustom('spec_exch_landmark')]\"\n"
                f" SPEC_EXCH_STYLED{me}: \"[{c}.GetCustom('spec_exch_pre')]$SPEC_EXCH_CITY{me}$[{c}.GetCustom('spec_exch_post')]\"\n"
                f" SPEC_EXCH_OWN{me}: \"[SelectLocalization({var('spec_exch_house')}.IsSet, 'SPEC_EXCH_HOUSE{me}', 'SPEC_EXCH_GENERIC{me}')]\"\n"
                f" SPEC_EXCH_HOUSE{me}: \"[{c}.GetCustom('spec_exch_name')]\"\n"
                f" SPEC_EXCH_GENERIC{me}: \"[{c}.GetCustom('spec_exch_lpre')]$SPEC_EXCH_CITY{me}$[{c}.GetCustom('spec_exch_lpost')]\"\n")
    out += "".join(f' SPEC_EXCH_LPRE_{t}: "{pre}"\n SPEC_EXCH_LPOST_{t}: "{post}"\n' for t, pre, post in LANG)
    out += ' SPEC_EXCH_LPRE: ""\n SPEC_EXCH_LPOST: " Exchange"\n SPEC_EXCH_NO_LAND: ""\n'
    return out + "".join(f' SPEC_HOUSE_LAND_{k}: "{n}"\n' for k, n in LANDMARKS.items())


def loc():
    import icons
    out = name_keys() + found_loc()
    out += ' SPEC_HOUSE_LORE_G: "A market of local renown, where the merchants of the province meet to settle their bills."\n'
    for k, _, name, instr, fx, lore, _, need in HOUSES:
        cond = (" while the country is on the #v Gold Standard#!" if need else
                f" while [GetGoods('{INSTR_GOOD[k]}').GetName] is quoted on its floor" if k in INSTR_GOOD else "")
        out += (f' SPEC_HOUSE_{k}: "{name}"\n SPEC_HOUSE_LORE_{k}: "{lore}"\n SPEC_HOUSE_INSTR_{k}: "{instr}"\n'
                f' SPEC_HOUSE_INSTR_TT_{k}: "#header {instr}#!\\n$TOOLTIP_DELIMITER$\\n'
                f'The {name} is known the world over for its #v {instr}#! at #v International#! Standing or higher{cond}.\\n'
                f'$TOOLTIP_DELIMITER$\\n#P +{INSTR_PRESTIGE}#! Prestige\\n{_lines(fx)}"\n')
    P = "GetPlayer.MakeScope"
    held = f"{P}.Var('spec_instr').IsSet"
    out += (' spec_exch_instrument: "Famous Instrument"\n'
            f" SPEC_HOUSE_INSTR_LINE: \"[SelectLocalization({held}, 'SPEC_HOUSE_INSTR_ON', 'SPEC_HOUSE_INSTR_OFF')]\"\n"
            ' SPEC_HOUSE_INSTR_ON: "Its #v [GetPlayer.GetCustom(\'spec_exch_instr\')]#! trade the world over."\n'
            ' SPEC_HOUSE_INSTR_OFF: "#weak Its [GetPlayer.GetCustom(\'spec_exch_instr\')] are not yet traded the world over.#!"\n'
            ' SPEC_HOUSE_INSTR_TT: "[GetPlayer.GetCustom(\'spec_exch_instr_tt\')]"\n'
            ' SPEC_HOUSE_LORE: "#lore [GetPlayer.GetCustom(\'spec_exch_lore\')]#!"\n')
    return out + (_quote_loc() if QUOTE_ON else "")


def _quote_loc():
    P = "Country.MakeScope"
    val = lambda name, c=P: f"{c}.Var('{name}').GetValueWithDefault('(CFixedPoint)0')"
    quoted = f"GreaterThan_CFixedPoint({P}.Var(Concatenate('spec_quote_', Goods.GetKey)).GetValueWithDefault('(CFixedPoint)0'), '(CFixedPoint)0')"
    return (f' SPEC_LEVER_QUOTE_TT: "#header Quote [Goods.GetName] on Our Floor#!\\n$TOOLTIP_DELIMITER$\\n'
            f'The trust our [concept_spec_exchange] wins or loses when a boom in [Goods.GetName] ends counts #v x{QUOTE_TRUST:g}#!: '
            f'a [concept_spec_correction] earns more, a [concept_spec_collapse] costs more.\\n\\n'
            f'We quote #v [{val("spec_quote_n")}|0]#! of #v [{val("spec_exch_stand")}|0]#! goods, one for each step of Standing above #v Provincial#!. '
            f'Dropping a quote while [concept_spec_investor_interest] is #v Eager#! or hotter costs #N {UNQUOTE_TRUST:g}#! trust for each step above #v Keen#!.'
            f"[AddLocalizationIf({quoted}, 'SPEC_QUOTE_DROP')]\\n\\n[GetScriptedGui('spec_sgui_quote').IsValidTooltip(GuiScope.SetRoot({P}).AddScope('spec_good', Goods.MakeScope).End)]\"\n"
            ' SPEC_QUOTE_DROP: "\\n\\n#instruction Click to drop the quote#!"\n'
            ' spec_quote_slot_tt: "Our [concept_spec_exchange] has a free quote: one for each step of Standing above #v Provincial#!"\n'
            f' spec_quote_traded_tt: "It makes up at least #v {QUOTE_SHARE:.0%}#! of our market\'s trade"\n'
            f' SPEC_QUOTE_LINE: "We quote #v [{val("spec_quote_n", "GetPlayer.MakeScope")}|0]#! of #v [{val("spec_exch_stand", "GetPlayer.MakeScope")}|0]#! goods on our floor. '
            f'Their booms\' ends move our trust #v x{QUOTE_TRUST:g}#!."\n'
            ' SPEC_QUOTE_LINE_TT: "#header Quoted Goods#!\\n$TOOLTIP_DELIMITER$\\nQuote a good from its row in the goods list, beside the [concept_spec_intervention] buttons."\n')


def quote_item():
    """For levers.strip: the Quote toggle in a goods row (datacontext Goods), its state read from variables."""
    import icons
    import levers
    P = "Country.MakeScope"
    num = lambda e: f"{P}.Var({e}).GetValueWithDefault('(CFixedPoint)0')"
    key, stand, n = "Concatenate('spec_quote_', Goods.GetKey)", "'spec_exch_stand'", "'spec_quote_n'"
    quoted = f"GreaterThan_CFixedPoint({num(key)}, '(CFixedPoint)0')"
    free = f"GreaterThan_CFixedPoint({num(stand)}, {num(n)})"
    traded = f"GreaterThanOrEqualTo_CFixedPoint({P}.ScriptValue(Concatenate('spec_weight_', Goods.GetKey)), '(CFixedPoint){QUOTE_SHARE:g}')"
    can = f"And(Country.IsLocalPlayer, Or({quoted}, And({free}, {traded})))"
    run = f"GetScriptedGui('spec_sgui_quote').Execute(GuiScope.SetRoot({P}).AddScope('spec_good', Goods.MakeScope).End)"
    return levers._item("SPEC_LEVER_QUOTE_TT", icons.path("lever_quote"), can, run, quoted, "increase_button_sound")


def quoted_icons(size=28):
    """The player's quoted goods, by their vanilla icons: one per good, shown when quoted."""
    return "".join(f"icon = {{\n\tsize = {{ {size} {size} }}\n\tvisible = \"[GetPlayer.MakeScope.Var('spec_quote_{g}').IsSet]\"\n"
                   f"\ttexture = \"[GetGoods('{g}').GetTexture]\"\n\ttooltip = \"[GetGoods('{g}').GetName]\"\n}}\n" for g in GOODS)


def _emblem_textures():
    """[(index, texture, tooltip)] in EMBLEMS order: houses, regions, symbols, nations."""
    import icons
    return ([(N[k], icon(k), f"SPEC_HOUSE_{k}") for k in KEYS]
            + [(H + r, icons.path(f"house_generic_{r}"), "") for r in range(1, G + 1)]
            + [(H + G + e, icons.path(f"house_extra_{e}"), "") for e in range(1, E + 1)]
            + [(H + G + E + j, icons.path(f"house_nation_{t.lower()}"), t) for j, (t, _) in enumerate(NATIONS, 1)])


def emblem(c, size, x=0, tooltip="", anchor="vcenter", y=0):
    """The Exchange's emblem for the scope c (GetPlayer, Country): the designer's pick, else its house's, else its
    country's (NATIONS), else its region's. ponytail: one stacked icon per emblem, as a texture cannot come from
    localization (2026-12-01, blank in game)."""
    val = lambda n: f"'(CFixedPoint){n}'"
    var = lambda n: f"{c}.MakeScope.Var('{n}')"
    eq = lambda n, i: f"EqualTo_CFixedPoint({var(n)}.GetValueWithDefault({val(0)}), {val(i)})"
    own = f"Not({var('spec_exch_emblem')}.IsSet)"
    no_house = f"Not({var('spec_exch_house')}.IsSet)"
    reg = f"EqualTo_CFixedPoint({var('spec_xs_reg')}.GetValueWithDefault({val(G)}), {val('{r}')})"
    tt = f'\ttooltip = "{tooltip}"\n' if tooltip else ""
    out = ""
    for i, tex, _ in _emblem_textures():
        if i <= H:
            dflt = eq("spec_exch_house", i)
        elif i <= H + G:
            dflt = f"And({no_house}, And(Not({var('spec_exch_nat')}.IsSet), {reg.replace('{r}', str(i - H))}))"
        elif i <= H + G + E:
            dflt = ""
        else:
            dflt = f"And({no_house}, {eq('spec_exch_nat', i - H - G - E)})"
        vis = f"Or({eq('spec_exch_emblem', i)}, And({own}, {dflt}))" if dflt else eq("spec_exch_emblem", i)
        out += (f"icon = {{\n\tsize = {{ {size} {size} }}\n\tposition = {{ {x} {y} }}\n\tparentanchor = {anchor}\n"
                f'\tvisible = "[{vis}]"\n\ttexture = "{tex}"\n{tt}}}\n')
    return out


DESIGN = "spec_exch_design"  # GetVariableSystem: the Finance window shows the designer
GRID, SEATS = "spec_exch_grid", "spec_exch_seats"  # GetVariableSystem: the designer's emblem grid, seat list open
OPEN_DESIGN = f"[GetVariableSystem.Set('{DESIGN}', '1')]"


def _sg(name):
    return f"[GetScriptedGui('{name}').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"


def _ind(text, n):
    return "".join("\t" * n + line + "\n" if line else "\n" for line in text.splitlines())


def hero(w):
    """Exchange tab, top: as a company's panel, the trading floor behind the Exchange's emblem, name, seat, lore and
    Famous Instrument, tinted in our map colour, with the button to the designer."""
    import icons
    has = "GetPlayer.MakeScope.Var('spec_exch_house').IsSet"
    tw = w - 250
    PG = "gfx/interface/icons/goods_icons/prestige_goods/trade_good_icon_prestige_"
    back = (f"\ticon = {{\n\t\tsize = {{ 100% 100% }}\n\t\ttexture = \"{icons.path('picture_rival')}\"\n\t\tfittype = centercrop\n\t\talpha = 0.45\n"
            "\t\tmodify_texture = {\n\t\t\ttexture = \"gfx/interface/masks/fade_vertical_center.dds\"\n\t\t\tspriteType = Corneredstretched\n"
            "\t\t\tblend_mode = alphamultiply\n\t\t}\n\t}\n") if icons.has("picture_rival") else ""
    return f"""widget = {{
	size = {{ {w} 290 }}
	background = {{
		using = entry_bg_fancy
	}}
{back}	background = {{
		using = fade_top_entry_header_colored
		color = "[GetPlayer.GetMapColor]"
	}}
{_ind(emblem("GetPlayer", 190, 20, "SPEC_HERO_EMBLEM_TT", "top|left", 24), 1)}	textbox = {{
		position = {{ 226 20 }}
		size = {{ {tw} 36 }}
		align = left|nobaseline
		elide = right
		using = fontsize_xl
		text = "SPEC_FOUND_NAME_NOW"
	}}
	textbox = {{
		position = {{ 226 58 }}
		size = {{ {tw} 22 }}
		align = left|nobaseline
		elide = right
		text = "SPEC_HERO_SEAT"
	}}
	textbox = {{
		position = {{ 226 86 }}
		size = {{ {tw} 96 }}
		multiline = yes
		align = left|top
		text = "SPEC_HOUSE_LORE"
	}}
	widget = {{
		visible = "[{has}]"
		position = {{ 226 186 }}
		size = {{ {tw} 56 }}
		tooltip = "SPEC_HOUSE_INSTR_TT"
		icon = {{
			size = {{ 52 52 }}
			parentanchor = vcenter
			texture = "gfx/interface/market_view/trade_good_icon_bg.dds"
		}}
		icon = {{
			size = {{ 36 36 }}
			position = {{ 8 0 }}
			parentanchor = vcenter
			texture = "gfx/interface/icons/timed_modifier_icons/modifier_coins_positive.dds"
		}}
		icon = {{
			size = {{ 52 52 }}
			parentanchor = vcenter
			texture = "{PG}frame.dds"
		}}
		textbox = {{
			position = {{ 62 0 }}
			size = {{ {tw - 62} 52 }}
			parentanchor = vcenter
			multiline = yes
			align = left|nobaseline
			text = "SPEC_HOUSE_INSTR_LINE"
		}}
	}}
	button = {{
		position = {{ -16 -14 }}
		size = {{ 230 38 }}
		parentanchor = bottom|right
		using = default_button_primary
		align = center|nobaseline
		onclick = "{OPEN_DESIGN}"
		text = "SPEC_DESIGN_OPEN"
		tooltip = "SPEC_DESIGN_OPEN_TT"
	}}
}}
""" + ("" if not QUOTE_ON else f"""widget = {{
	size = {{ {w} 44 }}
	tooltip = "SPEC_QUOTE_LINE_TT"
	textbox = {{
		position = {{ 16 2 }}
		size = {{ {w - 32} 20 }}
		align = left|nobaseline
		elide = right
		text = "SPEC_QUOTE_LINE"
	}}
	flowcontainer = {{
		position = {{ 16 22 }}
		spacing = 4
		ignoreinvisible = yes
{_ind(quoted_icons(20), 2)}	}}
}}
""")


def _name_row(w):
    """The designer's name: a field showing it, arrows through the styles inside it, a die beside it."""
    fw = w - 100
    move = lambda kind, d, x, anchor: f"""	{kind} = {{
		position = {{ {x} 0 }}
		size = {{ 30 30 }}
		parentanchor = {anchor}|vcenter
		onclick = "{_sg(f'spec_sgui_exch_style_{d}')}"
		tooltip = "SPEC_DESIGN_NAME_TT"
	}}
"""
    return f"""widget = {{
	size = {{ {w} 60 }}
	widget = {{
		position = {{ 20 0 }}
		size = {{ {fw} 44 }}
		parentanchor = vcenter
		background = {{
			using = text_edit_bg
		}}
		textbox = {{
			position = {{ 0 0 }}
			size = {{ {fw - 90} 44 }}
			parentanchor = center
			align = center|nobaseline
			elide = right
			fontsize = 18
			text = "SPEC_FOUND_NAME_NOW"
		}}
{move("button_icon_move_left", "prev", 6, "left")}{move("button_icon_move_right", "next", -6, "right")}	}}
	button_icon_round_action = {{
		position = {{ -24 0 }}
		size = {{ 44 44 }}
		parentanchor = right|vcenter
		onclick = "{_sg('spec_sgui_exch_style_random')}"
		tooltip = "SPEC_DESIGN_RANDOM_TT"
		blockoverride "icon" {{
			texture = "gfx/interface/buttons/button_icons/randomise.dds"
		}}
		blockoverride "icon_size" {{
			size = {{ 75% 75% }}
		}}
	}}
}}
"""


def _cards(w):
    """The designer's two framed cards, as a power bloc's emblem and statue: Emblem opens the grid, Seat the seat list."""
    card = lambda flag, other, title, tt, inner: f"""widget = {{
	size = {{ 220 220 }}
	background = {{
		using = entry_bg_fancy
	}}
	background = {{
		using = fade_top_entry_header_colored
		color = "[GetPlayer.GetMapColor]"
	}}
	icon = {{
		visible = "[GetVariableSystem.Exists('{flag}')]"
		size = {{ 100% 100% }}
		using = highlighted_square_selection
	}}
{_ind(inner, 1)}	textbox = {{
		position = {{ 0 -8 }}
		size = {{ 200 26 }}
		parentanchor = bottom|hcenter
		align = center|nobaseline
		elide = right
		text = "{title}"
	}}
	button_normal = {{
		size = {{ 100% 100% }}
		onclick = "[GetVariableSystem.Toggle('{flag}')]"
		onclick = "[GetVariableSystem.Clear('{other}')]"
		tooltip = "{tt}"
	}}
}}
"""
    seat = """icon = {
	size = { 120 120 }
	position = { 0 30 }
	parentanchor = top|hcenter
	texture = "gfx/interface/icons/building_icons/building_financial_district.dds"
}
"""
    return f"""flowcontainer = {{
	parentanchor = hcenter
	spacing = 24
{_ind(card(GRID, SEATS, "SPEC_DESIGN_EMBLEM", "SPEC_DESIGN_EMBLEM_TT", emblem("GetPlayer", 160, 0, "", "top|hcenter", 18))
      + card(SEATS, GRID, "SPEC_DESIGN_SEAT", "SPEC_DESIGN_SEAT_TT", seat), 1)}}}
"""


def _grid(w):
    """The emblem grid, open under the cards: its own first, then the Exchanges of history, the nations, the regions and
    symbols, five a row; a click takes one and closes the grid."""
    cell = lambda i, tex, tt: f"""widget = {{
	size = {{ 96 96 }}
	background = {{
		using = entry_bg_simple
	}}
	icon = {{
		visible = "[{'Not(GetPlayer.MakeScope.Var(' + chr(39) + 'spec_exch_emblem' + chr(39) + ').IsSet)' if not i else
                     f"EqualTo_CFixedPoint(GetPlayer.MakeScope.Var('spec_exch_emblem').GetValueWithDefault('(CFixedPoint)0'), '(CFixedPoint){i}')"}]"
		size = {{ 100% 100% }}
		using = highlighted_square_selection
	}}
{_ind(tex, 1)}	button_normal = {{
		size = {{ 100% 100% }}
		onclick = "{_sg(f'spec_sgui_exch_emblem_{i}')}"
		onclick = "[GetVariableSystem.Clear('{GRID}')]"
		tooltip = "{tt}"
	}}
}}
"""
    pic = lambda tex: f'icon = {{\n\tsize = {{ 84 84 }}\n\tparentanchor = center\n\ttexture = "{tex}"\n}}\n'
    own = emblem("GetPlayer", 84, 0, "", "center").replace("spec_exch_emblem')", "spec_exch_none')")  # its default, ignoring the pick
    cells = [cell(0, own, "SPEC_DESIGN_OWN_TT")] + [cell(i, pic(tex), tt) for i, tex, tt in _emblem_textures()]
    groups = [("SPEC_DESIGN_G_OWN", cells[:1]), ("SPEC_DESIGN_G_HOUSES", cells[1:H + 1]),
              ("SPEC_DESIGN_G_NATIONS", cells[H + G + E + 1:]), ("SPEC_DESIGN_G_SYMBOLS", cells[H + 1:H + G + E + 1])]
    out = ""
    for key, cs in groups:
        rows = "".join(f"flowcontainer = {{\n\tspacing = 6\n{_ind(''.join(cs[r:r + 5]), 1)}}}\n" for r in range(0, len(cs), 5))
        out += (f"textbox = {{\n\tsize = {{ {w - 40} 28 }}\n\talign = left|nobaseline\n\ttext = \"{key}\"\n}}\n"
                f"flowcontainer = {{\n\tdirection = vertical\n\tspacing = 6\n{_ind(rows, 1)}}}\n")
    return f"""flowcontainer = {{
	visible = "[GetVariableSystem.Exists('{GRID}')]"
	direction = vertical
	parentanchor = hcenter
	margin_top = 8
	spacing = 4
{_ind(out, 1)}}}
"""


def designer(w):
    """The Finance window's designer page (market_tab.tab_type, while GetVariableSystem has DESIGN), as vanilla's power
    bloc formation: the name, the emblem and seat cards, the charter, the specialities and the Paths to Renown."""
    import centres as exch
    from market_tab import block, header
    seats = exch.seat_block() if exch.MOVE_ON else ""
    look = (_cards(w) + _grid(w)
            + (f"flowcontainer = {{\n\tvisible = \"[GetVariableSystem.Exists('{SEATS}')]\"\n\tdirection = vertical\n\tmargin_top = 8\n"
               f"{_ind(seats, 1)}}}\n" if seats else ""))
    out = block(header("SPEC_DESIGN_H_NAME"), _name_row(w)) + block(header("SPEC_DESIGN_H_LOOK"), look)
    if exch.NAMES_ON:
        out += (block(header("SPEC_H_CHARTER", "SPEC_H_KNOWN_RIGHT"), exch.known_block())
                + block(header("SPEC_H_KNOWN", "SPEC_H_NAMES_RIGHT"), exch.names_block())
                + block(header("SPEC_H_CONTEST"), exch.contest_block()))
    elif exch.EARN:
        out += block(header("SPEC_H_KNOWN", "SPEC_H_KNOWN_RIGHT"), exch.known_block())
    return out


def found_loc():
    out = "".join(f' SPEC_EXCH_PRE_{s}: "{pre}"\n SPEC_EXCH_POST_{s}: "{post}"\n' for s, (pre, post) in enumerate(STYLES, 2))
    E_ = "[concept_spec_exchange]"
    return out + (' SPEC_DESIGN_TITLE: "Our Exchange"\n'
                  ' SPEC_FIN_HEAD: "[SelectLocalization(GetVariableSystem.Exists(\'spec_exch_design\'), \'SPEC_DESIGN_TITLE\', \'SPEC_FINANCE\')]"\n'
                  ' SPEC_DESIGN_OPEN: "Shape Our Exchange"\n'
                  f' SPEC_DESIGN_OPEN_TT: "Choose our {E_}\'s name, emblem and seat, its charter and its specialities."\n'
                  ' SPEC_FOUND_NAME_NOW: "$SPEC_EXCH_NAME_ME$"\n'
                  ' SPEC_HERO_SEAT: "Seated in #v $SPEC_EXCH_CITY_ME$#!"\n'
                  f' SPEC_HERO_EMBLEM_TT: "The emblem of the $SPEC_EXCH_NAME_ME$. Choose another when shaping our {E_}."\n'
                  ' SPEC_DESIGN_H_NAME: "Name"\n'
                  f' SPEC_DESIGN_H_NAME_TT: "#header Name#!\\n$TOOLTIP_DELIMITER$\\nOur {E_} is known by its house\'s name, or by its city in our own tongue, until we give it another."\n'
                  ' SPEC_DESIGN_H_LOOK: "Emblem and Seat"\n'
                  f' SPEC_DESIGN_H_LOOK_TT: "#header Emblem and Seat#!\\n$TOOLTIP_DELIMITER$\\nThe emblem our {E_} shows the world, and the city it sits in."\n'
                  ' SPEC_DESIGN_NAME_TT: "Give our Exchange another name. Past the last it returns to its own."\n'
                  ' SPEC_DESIGN_RANDOM_TT: "Pick a name at random"\n'
                  ' SPEC_DESIGN_EMBLEM: "Emblem"\n'
                  ' SPEC_DESIGN_EMBLEM_TT: "Choose the emblem of our Exchange"\n'
                  ' SPEC_DESIGN_SEAT: "Seated in #v $SPEC_EXCH_CITY_ME$#!"\n'
                  ' SPEC_DESIGN_SEAT_TT: "Choose the city our Exchange sits in"\n'
                  ' SPEC_DESIGN_OWN_TT: "Its own emblem"\n'
                  ' SPEC_DESIGN_G_OWN: "Its Own"\n'
                  ' SPEC_DESIGN_G_HOUSES: "The Great Exchanges"\n'
                  ' SPEC_DESIGN_G_NATIONS: "Nations"\n'
                  ' SPEC_DESIGN_G_SYMBOLS: "Symbols of Trade"\n')


def row_icon(x, size):
    """A ranked row's emblem (the row's Country)."""
    return emblem("Country", size, x, "SPEC_EXCH_NAME")


if __name__ == "__main__":
    assert len(set(KEYS)) == len(KEYS) and len({h[1] for h in HOUSES}) == len(HOUSES)
    assert all(len(h[4]) == 2 for h in HOUSES)
    assert "state_region = s:STATE_HOME_COUNTIES" in month("\t") and "multiply = 1.15" in tail("shore")
    print(len(HOUSES), "houses ok")
