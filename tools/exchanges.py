"""The world's historical Exchanges, as vanilla's flavoured companies: an Exchange seated in one of these states
(centres._seat, var:spec_exch_seat) takes its name, emblem and lore line, var:spec_exch_house is its place in HOUSES.
Any other Exchange is "<city> Exchange" with its region's emblem (var:spec_xs_reg, centres.REGIONS).

At International Standing or higher a house holds its Famous Instrument (var:spec_instr, the prestige goods of
finance): prestige and a trade-off on two of the Exchange's hooks (centres.FX_WORDS). Seats follow the state, so a
conquered Holland or an Exchange moved to Lancashire carries the name with it.

Quoted goods (QUOTE_ON): an Exchange quotes one good on its Board for each level of its Hall above the first
(var:spec_quote_<g>, the count var:spec_quote_n). The trust its boom's end wins or loses counts QUOTE_TRUST times
(centres.boom_end). A good is quoted before it runs hot (below EAGER), dropping one that does costs trust by how
hot, and one carrying a Great Issue (levers.py, floated only in a quoted good) cannot be dropped. A goods-backed instrument
(INSTR_GOOD) is held only while its good is quoted. The AI quotes its instrument's good, then its main goods, yearly."""
import hall
import tuning

INSTR_STAND = tuning.get("EXCH_INSTR_STAND", 2)       # International Standing
INSTR_PRESTIGE = tuning.get("EXCH_INSTR_PRESTIGE", 10)
GOLD = "has_law_or_variant = law_type:law_spec_gold_standard"
QUOTE_ON = tuning.get("EXCHANGE_ON", 1) and tuning.get("EXCH_QUOTE_ON", 1)
QUOTE_TRUST = tuning.get("EXCH_QUOTE_TRUST", 1.5)     # times a quoted good's boom-end trust result (centres.TRUST_END)
UNQUOTE_TRUST = tuning.get("EXCH_UNQUOTE_TRUST", 3)   # trust lost dropping a quote, for each Investor Interest step above Keen
QUOTE_SHARE = tuning.get("CENTRES_MAIN_SHARE", 0.01)  # centres.MAIN_SHARE: a good must be this much of our trade to quote
# the Quoted Good concept's links (owner 2026-12-05), one and many, for the other modules' text
QG = "[concept_spec_quoted_good]" if QUOTE_ON else "quoted good"
QGS = "[Concept('concept_spec_quoted_good','$concept_spec_quoted_goods$')]" if QUOTE_ON else "quoted goods"
BOARD = "[concept_spec_board]" if QUOTE_ON else "Board"
AI_QUOTE_W = tuning.get("EXCH_AI_QUOTE_W", 0.08)      # the AI quotes goods of at least this share of its trade
# spec_weight_<g> is the share over EXPOSURE_FULL, capped at 1: the player's threshold in its units
_FULL = tuning.get("EXPOSURE_FULL", 0.03)
FREEPORT_SHARE = tuning.get("EXCH_FREEPORT_SHARE", 0.5)  # a Free Port Exchange (charter 5) quotes goods of this much of QUOTE_SHARE
QUOTE_W = round(QUOTE_SHARE / _FULL, 3)  # 3 decimals: the engine fails to compare longer ones
GOODS = []  # generate.main fills it before the Exchange's script is written
EAGER = 5  # the Investor Interest word from which a good runs hot (market_tab.WORDS, levers.ISSUE_WORD)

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
     "Under a buttonwood tree two dozen brokers once agreed their terms. Now a continent's railroads are sold on Wall Street.",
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
# the designer's name styles: (before the place, the place, after it, the languages it suits). Unset is the Exchange's
# own name: its house's, else the city in its country's language (LANG); style 1 is its house's landmark (LANDMARKS),
# skipped where there is none. The place: city (the seat's), state (the seat's), adj (the country's adjective), country
# (its name), or none. The die (spec_sgui_exch_style_random) draws only names that suit the country: a language's own
# forms for its speakers, Royal and Imperial for a monarchy (owner 2026-12-05: "lots of good options", plausible).
# The first fourteen keep their numbers for saves.
ROYAL = "royal"
STYLES = [("", "city", " Stock Exchange", ()), ("", "city", " Bourse", ()), ("Royal Exchange of ", "city", "", (ROYAL,)),
          ("", "city", " Börse", ("germanophone",)), ("Bolsa de ", "city", "", ("hispanophone", "lusophone")),
          ("", "city", " Board of Trade", ()), ("Merchants' Hall of ", "city", "", ()), ("", "city", " Commodity Exchange", ()),
          ("", "city", " Beurs", ("dutch",)), ("Borsa di ", "city", "", ("italian",)), ("", "city", " Corn Exchange", ()),
          ("", "city", " Royal Exchange", (ROYAL,)), ("", "city", " Mercantile Exchange", ()), ("", "city", " Bankers' Exchange", ()),
          # the trades a city's exchange was named for
          ("", "city", " Exchange", ()), ("", "city", " Merchants' Exchange", ()), ("", "city", " Produce Exchange", ()),
          ("", "city", " Cotton Exchange", ()), ("", "city", " Coal Exchange", ()), ("", "city", " Wool Exchange", ()),
          ("", "city", " Grain Exchange", ()), ("", "city", " Metal Exchange", ()), ("", "city", " Shipping Exchange", ()),
          ("", "city", " Bullion Exchange", ()), ("", "city", " Exchange Rooms", ()), ("New Exchange of ", "city", "", ()),
          ("Great Bourse of ", "city", "", ()),
          # in the city's own language
          ("Bourse de ", "city", "", ("francophone",)), ("Bourse de Commerce de ", "city", "", ("francophone",)),
          ("Bourse des Valeurs de ", "city", "", ("francophone",)), ("Börse zu ", "city", "", ("germanophone",)),
          ("", "city", " Produktenbörse", ("germanophone",)), ("Bolsa de Comercio de ", "city", "", ("hispanophone",)),
          ("Lonja de ", "city", "", ("hispanophone",)), ("Bolsa de Valores de ", "city", "", ("hispanophone", "lusophone")),
          ("Loggia dei Mercanti di ", "city", "", ("italian",)), ("Borsa Valori di ", "city", "", ("italian",)),
          ("Koopmansbeurs van ", "city", "", ("dutch",)), ("Beurs van ", "city", "", ("dutch",)),
          ("", "city", " Fondsbørs", ("scandinavian",)), ("", "city", " Børs", ("scandinavian",)),
          ("", "city", " Borsası", ("oghuz",)), ("", "city", " Birzha", ("east_slavic",)),
          ("", "city", " Fondovaya Birzha", ("east_slavic",)), ("", "city", " Kabushiki Torihikijo", ("japanese",)),
          ("", "city", " Torihikijo", ("japanese",)), ("", "city", " Jiaoyisuo", ("mandarin", "yue")),
          ("", "city", " Georaeso", ("korean",)), ("", "city", " Chrimatistirio", ("greek",)),
          # the seat's state
          ("", "state", " Exchange", ()), ("", "state", " Board of Trade", ()), ("", "state", " Corn Exchange", ()),
          ("", "state", " Cotton Exchange", ()),
          # the country
          ("", "adj", " Stock Exchange", ()), ("Royal ", "adj", " Exchange", (ROYAL,)), ("Imperial ", "adj", " Bourse", (ROYAL,)),
          ("", "adj", " Board of Trade", ()), ("", "adj", " Mercantile Exchange", ()),
          ("National Exchange of ", "country", "", ()), ("Great Exchange of ", "country", "", ()),
          # no place
          ("The New Bourse", "", "", ()), ("The Old Exchange", "", "", ()), ("The Grand Exchange", "", "", ())]
PLACES = {"city": "GetCityHubName", "state": "GetName"}  # read on the seat's state, else the capital's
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
# each house's own hall by the name it went by (icons.py hall_<key> paints it), where the designer once said "Its Own"
# (owner 2026-12-05: "don't call it 'its own' give it the actual name")
HALLS = {"london": "The Royal Exchange", "manchester": "St Ann's Square Exchange", "paris": "Palais Brongniart",
         "amsterdam": "Beurs van De Keyser", "brussels": "Palais de la Bourse", "new_york": "The Merchants' Exchange",
         "chicago": "Board of Trade Building", "philadelphia": "The Merchants' Exchange",
         "berlin": "Börse an der Burgstrasse", "frankfurt": "Neue Börse", "hamburg": "Börse am Adolphsplatz",
         "vienna": "Börse am Schottenring", "st_petersburg": "The Strelka Bourse", "moscow": "Exchange on Ilyinka",
         "milan": "Palazzo dei Giureconsulti", "madrid": "Palacio de la Bolsa", "barcelona": "Llotja de Mar",
         "lisbon": "Praça do Comércio", "copenhagen": "Børsen", "stockholm": "Börshuset",
         "christiania": "Christiania Børs", "zurich": "Börse an der Bahnhofstrasse", "constantinople": "Voyvoda Street",
         "alexandria": "Minet el-Bassal", "bombay": "The Brokers' Banyan", "calcutta": "Clive Street Exchange",
         "osaka": "Dōjima Kome Kaisho", "tokyo": "Kabutochō Exchange", "shanghai": "The Bund",
         "canton": "The Thirteen Factories", "rio": "Praça do Comércio", "buenos_aires": "Bolsa de Comercio",
         "mexico": "Portal de Mercaderes", "santiago": "Bolsa de Comercio", "montreal": "The Merchants' Exchange",
         "melbourne": "Collins Street Exchange", "sydney": "Bridge Street Exchange"}
assert set(HALLS) == set(KEYS), set(HALLS) ^ set(KEYS)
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
    # the Board's list of quoted goods, rebuilt so old saves and the AI's quotes have it too
    trim = "".join(
        f"{t}if = {{\n{u}limit = {{ has_variable = spec_quote_{g} NOT = {{ has_variable = spec_issue_{g} }} "
        f"has_variable = {hall.SLOTS} var:spec_quote_n > var:{hall.SLOTS} }}\n"
        f"{u}remove_variable = spec_quote_{g}\n{u}change_variable = {{ name = spec_quote_n add = -1 }}\n{t}}}\n"
        # a Board left with fewer places (the seat moved, the Merchants' Bourse left, Standing fell) lets its surplus
        # quotes go, an instrument's good last; one carrying a Great Issue stays until the Issue ends
        for g in sorted(reversed(GOODS), key=lambda g: g in INSTR_GOOD.values()))
    out = ((trim + f"{t}clear_variable_list = spec_quoted\n" + "".join(
        f"{t}if = {{\n{u}limit = {{ has_variable = spec_quote_{g} }}\n{u}add_to_variable_list = {{ name = spec_quoted target = g:{g} }}\n{t}}}\n"
        for g in GOODS)) if QUOTE_ON else "")
    out += f"{t}if = {{\n{u}limit = {{ exists = var:spec_exch_seat }}\n"
    for i, (k, state, *_) in enumerate(HOUSES):
        out += (f"{u}{'if' if i == 0 else 'else_if'} = {{\n{u}\tlimit = {{ var:spec_exch_seat = {{ state_region = s:STATE_{state} }} }}\n"
                f"{u}\tset_variable = {{ name = spec_exch_house value = {N[k]} }}\n{u}}}\n")
    out += f"{u}else = {{\n{u}\tremove_variable = spec_exch_house\n{u}}}\n{t}}}\n{t}else = {{\n{u}remove_variable = spec_exch_house\n{t}}}\n"
    # the landmark name (style 1) belongs to the house; a seat moved to a house without one keeps the Exchange's own name
    out += f"{t}if = {{\n{u}limit = {{ var:spec_exch_style ?= 1 NOT = {{ {HAS_LAND} }} }}\n{u}remove_variable = spec_exch_style\n{t}}}\n"
    out += building_default(t)
    # the seat's marker on the speculation map (map_markers) reads its Exchange here; refreshed monthly, it lapses
    # within days = 40 once the seat moves or the Exchange closes
    out += f"{t}var:spec_exch_seat ?= {{ set_variable = {{ name = spec_exch_here value = prev days = 40 }} }}\n"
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

SLOT_FREE = (f"has_variable = {hall.SLOTS} OR = {{ NOT = {{ has_variable = spec_quote_n }} var:spec_quote_n < var:{hall.SLOTS} }}")
# a Free Port Exchange quotes goods of FREEPORT_SHARE of the usual share. ponytail: any good, not only those we import
QUOTE_W_FP = round(QUOTE_W * FREEPORT_SHARE, 3)
TRADED = (f"OR = {{ spec_weight_$G$ >= {QUOTE_W:.4g} AND = {{ var:spec_exch_known ?= 5 spec_weight_$G$ >= {QUOTE_W_FP:g} }} }}")
# The board may open after measuring trade and before the first interest rating.
# Both player and AI can quote such a good, subject to volume and slot checks.
COOL_ENOUGH = f"OR = {{ NOT = {{ has_variable = spec_word_$G$ }} var:spec_word_$G$ < {EAGER} }}"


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
			{SLOT_FREE}
		}}
		trigger_if = {{
			limit = {{ var:spec_exch_known ?= 5 }}
			custom_tooltip = {{
				text = spec_quote_traded_fp_tt
				spec_weight_$G$ >= {QUOTE_W_FP:g}
			}}
		}}
		trigger_else = {{
			custom_tooltip = {{
				text = spec_quote_traded_tt
				spec_weight_$G$ >= {QUOTE_W:.4g}
			}}
		}}
		# a good is quoted before it runs hot, not once its boom's end can be read (owner 2026-12-05 "move and rules")
		custom_tooltip = {{
			text = spec_quote_cool_tt
			{COOL_ENOUGH}
		}}
	}}
	# and it stays while a Great Issue runs in it
	trigger_else = {{
		custom_tooltip = {{
			text = spec_quote_no_issue_tt
			NOT = {{ has_variable = spec_issue_$G$ }}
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
		remove_list_variable = {{ name = spec_quoted target = g:$G$ }}
		change_variable = {{ name = spec_quote_n add = -1 }}
		if = {{
			limit = {{ has_variable = spec_centre_trust has_variable = spec_word_$G$ var:spec_word_$G$ >= 5 }}
{lose}		}}
	}}
	else = {{
		set_variable = {{ name = spec_quote_$G$ value = 1 }}
		add_to_variable_list = {{ name = spec_quoted target = g:$G$ }}
		remove_list_variable = {{ name = spec_quotable target = g:$G$ }}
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
    # the Board's grid of the goods we could quote, listed afresh each time it opens (board)
    sguis += ("\nspec_sgui_board_pick = {\n\tscope = country\n\teffect = {\n\t\tclear_variable_list = spec_quotable\n" + "".join(
        f"\t\tif = {{\n\t\t\tlimit = {{ NOT = {{ has_variable = spec_quote_{g} }} {TRADED.replace('$G$', g)} }}\n"
        f"\t\t\tadd_to_variable_list = {{ name = spec_quotable target = g:{g} }}\n\t\t}}\n" for g in GOODS) + "\t}\n}\n")
    return {"common/scripted_triggers/spec_quote_triggers.txt": triggers,
            "common/scripted_effects/spec_quote_effects.txt": effects,
            "common/scripted_guis/spec_quote_sguis.txt": sguis}


def ai_quote(t):
    """Yearly, global scope: each AI Exchange of National Standing or better fills its free quotes, its instrument's
    good first, then its goods of at least AI_QUOTE_W of its trade in a fixed order, each while Keen or cooler as
    the player's (spec_quote_free). It never drops one."""
    if not QUOTE_ON:
        return ""
    u = t + "\t"
    one = lambda g, extra, test: (f"{u}if = {{\n{u}\tlimit = {{ {extra}{SLOT_FREE} NOT = {{ has_variable = spec_quote_{g} }} "
                                  f"{test} {COOL_ENOUGH.replace('$G$', g)} }}\n{u}\tspec_quote_toggle = {{ G = {g} }}\n{u}}}\n")
    body = "".join(one(g, f"var:spec_exch_house ?= {N[k]} ", f"spec_weight_{g} >= {QUOTE_W:.4g}") for k, g in INSTR_GOOD.items())
    # spec_weight_<g> stops at EXPOSURE_FULL's share, so the AI's larger share reads the trade value itself
    body += f"{u}set_local_variable = {{ name = spec_ai_quote_min value = {{ value = var:spec_mv_total multiply = {AI_QUOTE_W:g} }} }}\n"
    body += "".join(one(g, "", f"spec_mv_{g} >= local_var:spec_ai_quote_min") for g in GOODS)
    return (f"{t}# the AI's quoted goods (exchanges.py)\n{t}every_country = {{\n"
            # no trade measured yet (no spec_mv_total): every spec_weight_<g> is 0, so skip the Exchange outright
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
    def one(name, keyf, fallback=None):
        out = f"spec_exch_{name} = {{\n\ttype = country\n\trandom_valid = no\n"
        out += "".join(f"\ttext = {{\n\t\ttrigger = {{ var:spec_exch_house ?= {N[k]} }}\n\t\tlocalization_key = {keyf(k)}\n\t}}\n" for k in KEYS)
        if fallback:
            out += f"\ttext = {{\n\t\tlocalization_key = {fallback}\n\t}}\n"
        return out + "}\n"
    def style(part):
        return (f"spec_exch_{part} = {{\n\ttype = country\n\trandom_valid = no\n"
                + "".join(f"\ttext = {{\n\t\ttrigger = {{ var:spec_exch_style ?= {s} }}\n\t\tlocalization_key = SPEC_EXCH_{part.upper()}_{s}\n\t}}\n"
                          for s in range(2, len(STYLES) + 2)) + "}\n")
    def place():
        """The place a style names (STYLES): the seat's city or state (the capital's before the first month), the
        country's adjective or name, or nothing."""
        of = lambda kind: "OR = { " + " ".join(f"var:spec_exch_style ?= {s}" for s, st in enumerate(STYLES, 2) if st[1] == kind) + " }"
        seat = "exists = var:spec_exch_seat"
        out = "spec_exch_place = {\n\ttype = country\n\trandom_valid = no\n"
        for kind in PLACES:
            out += (f"\ttext = {{\n\t\ttrigger = {{ {of(kind)} {seat} }}\n\t\tlocalization_key = SPEC_EXCH_PL_{kind.upper()}\n\t}}\n"
                    f"\ttext = {{\n\t\ttrigger = {{ {of(kind)} }}\n\t\tlocalization_key = SPEC_EXCH_PL_{kind.upper()}_CAP\n\t}}\n")
        for kind in ("adj", "country"):
            out += f"\ttext = {{\n\t\ttrigger = {{ {of(kind)} }}\n\t\tlocalization_key = SPEC_EXCH_PL_{kind.upper()}\n\t}}\n"
        return out + "\ttext = {\n\t\tlocalization_key = SPEC_EXCH_NO_LAND\n\t}\n}\n"
    def lang(part):
        out = f"spec_exch_l{part} = {{\n\ttype = country\n\trandom_valid = no\n"
        out += "".join(f"\ttext = {{\n\t\ttrigger = {{ any_primary_culture = {{ has_discrimination_trait = language_{t} }} }}\n"
                       f"\t\tlocalization_key = SPEC_EXCH_L{part.upper()}_{t}\n\t}}\n" for t, *_ in LANG)
        return out + f"\ttext = {{\n\t\tlocalization_key = SPEC_EXCH_L{part.upper()}\n\t}}\n}}\n"
    land = ("spec_exch_landmark = {\n\ttype = country\n\trandom_valid = no\n"
            + "".join(f"\ttext = {{\n\t\ttrigger = {{ var:spec_exch_house ?= {N[k]} }}\n\t\tlocalization_key = SPEC_HOUSE_LAND_{k}\n\t}}\n" for k in LANDMARKS)
            + "\ttext = {\n\t\tlocalization_key = SPEC_EXCH_NO_LAND\n\t}\n}\n")
    hall = ("spec_exch_hall = {\n\ttype = country\n\trandom_valid = no\n"
            + "".join(f"\ttext = {{\n\t\ttrigger = {{ var:spec_exch_house ?= {N[k]} }}\n\t\tlocalization_key = SPEC_HALL_{k}\n\t}}\n" for k in HALLS)
            + "\ttext = {\n\t\tlocalization_key = SPEC_HALL_NONE\n\t}\n}\n")
    # the whole name in one call (name_keys' order), for toasts about another country: SelectLocalization there
    # cannot read SCOPE
    full = ("spec_exch_full = {\n\ttype = country\n\trandom_valid = no\n"
            + "".join(f"\ttext = {{\n\t\ttrigger = {{ {t} }}\n\t\tlocalization_key = SPEC_EXCH_FULL_{k}\n\t}}\n"
                      for t, k in (("var:spec_exch_style ?= 1", "LAND"), ("has_variable = spec_exch_style", "STYLED"),
                                   ("has_variable = spec_exch_house", "HOUSE")))
            + "\ttext = {\n\t\ttrigger = { exists = var:spec_exch_seat }\n\t\tlocalization_key = SPEC_EXCH_FULL_GENERIC\n\t}\n"
            + "\ttext = {\n\t\tlocalization_key = SPEC_EXCH_FULL_GENERIC_CAP\n\t}\n}\n")
    return (one("name", lambda k: f"SPEC_HOUSE_{k}") + one("lore", lambda k: f"SPEC_HOUSE_LORE_{k}", "SPEC_HOUSE_LORE_G")
            + one("instr", lambda k: f"SPEC_HOUSE_INSTR_{k}") + one("instr_tt", lambda k: f"SPEC_HOUSE_INSTR_TT_{k}")
            + style("pre") + style("post") + place() + lang("pre") + lang("post") + land + full + hall)


H, G, E = len(HOUSES), len(GENERIC), len(EXTRA)
EMBLEMS = H + G + E + len(NATIONS)  # the picker's order: houses, regions, symbols, nations
# the building painted on our banner, chosen in the popup (owner 2026-12-02: "12 options to let players and AI choose
# from"; then "for all of the unique exchanges we have in game we should have a unique exchange building image"):
# unset is a house's own hall (icons hall_<key>, named by HALLS); 1..12 the general buildings (icons backdrop_<i>). An
# Exchange in no house's seat draws a general one, weighted to its capital's region (REGION_BUILDINGS). Unset without
# a house (a save from before) keeps the charter's painting.
BUILDINGS = ["Colonnade Bourse", "Royal Exchange", "Canal Exchange", "Hanseatic Hall", "Dragon Spire", "Merchants' Loggia",
             "Silk Exchange", "Rostral Exchange", "Granite Exchange", "Rice Exchange", "Merchants' Han", "Cotton Exchange"]
# (vanilla's strategic-region groups, common/geographic_regions/06_new_strategic_regions.txt, its buildings); else any
REGION_BUILDINGS = [
    (["western_europe"], [1, 2, 3]),
    (["central_europe"], [4, 1, 2]),
    (["northern_europe"], [5, 4]),
    (["southern_europe"], [6, 7]),
    (["russia", "eastern_europe", "siberia"], [8]),
    (["balkans", "near_east", "north_africa", "nile_basin", "arabia", "greater_persia", "central_asia"], [11]),
    (["northeast_asia", "north_china", "south_china"], [10]),
    (["south_india", "north_india", "himalayas", "indochina", "indonesia", "west_africa", "equatorial_africa",
      "east_africa", "southern_africa"], [12]),
    (["canada", "pacific_coast", "great_plains", "atlantic_coast", "oceania"], [9, 2]),
    (["central_america", "brazil", "andes", "la_plata", "gran_colombia"], [7, 12]),
]
BUILDING = "GetPlayer.MakeScope.Var('spec_exch_building')"
HOUSE = "GetPlayer.MakeScope.Var('spec_exch_house')"


def building_default(t):
    """Monthly, after the house: an Exchange in no house's seat without a building draws one, weighted to its region."""
    u = t + "\t"
    pick = lambda xs, w: (f"{w}random_list = {{\n" + "".join(
        f"{w}\t1 = {{ set_variable = {{ name = spec_exch_building value = {i} }} }}\n" for i in xs) + f"{w}}}\n")
    out = f"{t}if = {{\n{u}limit = {{ NOT = {{ has_variable = spec_exch_house }} NOT = {{ has_variable = spec_exch_building }} }}\n"
    for j, (regions, xs) in enumerate(REGION_BUILDINGS):
        ors = " ".join(f"is_in_geographic_region = geographic_region_{r}" for r in regions)
        out += (f"{u}{'if' if j == 0 else 'else_if'} = {{\n{u}\tlimit = {{ capital ?= {{ OR = {{ {ors} }} }} }}\n"
                + pick(xs, u + "\t") + f"{u}}}\n")
    return out + f"{u}else = {{\n" + pick(range(1, len(BUILDINGS) + 1), u + "\t") + f"{u}}}\n{t}}}\n"
HAS_LAND = "OR = { " + " ".join(f"var:spec_exch_house ?= {N[k]}" for k in LANDMARKS) + " }"


def found_script():
    """{mod path: text}: the designer's pickers. Emblem arrows cycle a variable through 1..n and back to unset (the
    Exchange's own); each emblem in the grid has its own button; the name is typed or drawn by the die."""
    def cyc(var, n, step):
        first, back = (1, f"var:{var} > {n}") if step > 0 else (n, f"var:{var} < 1")
        return (f"\t\tif = {{\n\t\t\tlimit = {{ NOT = {{ has_variable = {var} }} }}\n\t\t\tset_variable = {{ name = {var} value = {first} }}\n\t\t}}\n"
                f"\t\telse = {{\n\t\t\tchange_variable = {{ name = {var} add = {step} }}\n\t\t}}\n"
                f"\t\tif = {{\n\t\t\tlimit = {{ has_variable = {var} {back} }}\n\t\t\tremove_variable = {var}\n\t\t}}\n")
    sg = lambda name, body, valid="": (f"{name} = {{\n\tscope = country\n" + (f"\tis_valid = {{ {valid} }}\n" if valid else "")
                                       + f"\teffect = {{\n{body}\t}}\n}}\n")
    pick =lambda i: (f"\t\tset_variable = {{ name = spec_exch_style value = {i} }}\n" if i else "\t\tremove_variable = spec_exch_style\n")
    # the die draws only names that suit us (STYLES): our own name and the plain English forms once, our language's
    # own forms four times, Royal and Imperial only under a monarchy
    def suits(langs):
        if not langs:
            return 1, ""
        if langs == (ROYAL,):
            return 1, "has_law_or_variant = law_type:law_monarchy"
        speak = " ".join(f"has_discrimination_trait = language_{t}" for t in langs)
        return 4, f"any_primary_culture = {{ OR = {{ {speak} }} }}"
    draws = [(1, "", 0)] + [(*suits(st[3]), s) for s, st in enumerate(STYLES, 2)]
    # owner 2026-12-06 "a name picker", in place of the typed name (the engine cannot keep typed text; a flag made from
    # it came back ERROR_FLAG_INDEX): one button a name, valid only where it suits us, as the die draws
    out = "".join(sg(f"spec_sgui_exch_name_{s}", "\t\tremove_variable = spec_exch_typed\n" + pick(s), tr)
                  for s, tr in [(0, ""), (1, HAS_LAND)] + [(s, tr) for _, tr, s in draws[1:]])
    out += sg("spec_sgui_exch_style_random", "\t\tremove_variable = spec_exch_typed\n\t\trandom_list = {\n" + "".join(
        f"\t\t\t{wt} = {{\n" + (f"\t\t\t\ttrigger = {{ {tr} }}\n" if tr else "") + f"\t{pick(i)}\t\t\t}}\n"
        for wt, tr, i in draws) + "\t\t}\n")
    for d, step in (("next", 1), ("prev", -1)):
        out += sg(f"spec_sgui_exch_emblem_{d}", cyc("spec_exch_emblem", EMBLEMS, step))
    nb = len(BUILDINGS)
    for d, step, first in (("next", 1, 1), ("prev", -1, nb)):
        wrap = f"var:spec_exch_building > {nb}" if step > 0 else "var:spec_exch_building < 1"
        out += sg(f"spec_sgui_exch_building_{d}",
                  f"\t\tif = {{\n\t\t\tlimit = {{ NOT = {{ has_variable = spec_exch_building }} }}\n"
                  f"\t\t\tset_variable = {{ name = spec_exch_building value = {first} }}\n\t\t}}\n"
                  f"\t\telse = {{\n\t\t\tchange_variable = {{ name = spec_exch_building add = {step} }}\n"
                  f"\t\t\tif = {{\n\t\t\t\tlimit = {{ {wrap} }}\n"
                  f"\t\t\t\tif = {{\n\t\t\t\t\tlimit = {{ has_variable = spec_exch_house }}\n\t\t\t\t\tremove_variable = spec_exch_building\n\t\t\t\t}}\n"
                  f"\t\t\t\telse = {{\n\t\t\t\t\tset_variable = {{ name = spec_exch_building value = {first} }}\n\t\t\t\t}}\n"
                  f"\t\t\t}}\n\t\t}}\n")
    # the building grid's own buttons (_bgrid): 0 our house's own hall, then each general one
    out += sg("spec_sgui_exch_building_0", "\t\tremove_variable = spec_exch_building\n")
    out += "".join(sg(f"spec_sgui_exch_building_{i}", f"\t\tset_variable = {{ name = spec_exch_building value = {i} }}\n")
                   for i in range(1, nb + 1))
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
    """SPEC_EXCH_NAME (the tab's Country) and SPEC_EXCH_NAME_ME (the player): the typed name, else the die's pick (the
    house's landmark, or a style around the city), else the Exchange's own: its house's name, else the city in its
    country's language."""
    out = ""
    for me, c in (("", "Country"), ("_ME", "GetPlayer")):
        var = lambda n: f"{c}.MakeScope.Var('{n}')"
        land = f"EqualTo_CFixedPoint({var('spec_exch_style')}.GetValueWithDefault('(CFixedPoint)0'), '(CFixedPoint)1')"
        # the typed name is gone (owner 2026-12-06): a spec_exch_typed left in a save is not read
        out += (f" SPEC_EXCH_NAME{me}: \"[SelectLocalization({var('spec_exch_style')}.IsSet, 'SPEC_EXCH_PICKED{me}', 'SPEC_EXCH_OWN{me}')]\"\n"
                f" SPEC_EXCH_PICKED{me}: \"[SelectLocalization({land}, 'SPEC_EXCH_LAND{me}', 'SPEC_EXCH_STYLED{me}')]\"\n"
                f" SPEC_EXCH_LAND{me}: \"[{c}.GetCustom('spec_exch_landmark')]\"\n"
                f" SPEC_EXCH_STYLED{me}: \"[{c}.GetCustom('spec_exch_pre')][{c}.GetCustom('spec_exch_place')][{c}.GetCustom('spec_exch_post')]\"\n"
                f" SPEC_EXCH_OWN{me}: \"[SelectLocalization({var('spec_exch_house')}.IsSet, 'SPEC_EXCH_HOUSE{me}', 'SPEC_EXCH_GENERIC{me}')]\"\n"
                f" SPEC_EXCH_HOUSE{me}: \"[{c}.GetCustom('spec_exch_name')]\"\n"
                f" SPEC_EXCH_GENERIC{me}: \"[{c}.GetCustom('spec_exch_lpre')]$SPEC_EXCH_CITY{me}$[{c}.GetCustom('spec_exch_lpost')]\"\n")
    out += "".join(f' SPEC_EXCH_LPRE_{t}: "{pre}"\n SPEC_EXCH_LPOST_{t}: "{post}"\n' for t, pre, post in LANG)
    out += ' SPEC_EXCH_LPRE: ""\n SPEC_EXCH_LPOST: " Exchange"\n SPEC_EXCH_NO_LAND: ""\n'
    # spec_exch_full's keys (custom_loc), read on another country, so ROOT is that country
    c, city = "ROOT.GetCountry", "[ROOT.GetCountry.MakeScope.Var('spec_exch_seat').GetState.GetCityHubName]"
    out += (f" SPEC_EXCH_FULL_LAND: \"[{c}.GetCustom('spec_exch_landmark')]\"\n"
            f" SPEC_EXCH_FULL_STYLED: \"[{c}.GetCustom('spec_exch_pre')][{c}.GetCustom('spec_exch_place')][{c}.GetCustom('spec_exch_post')]\"\n"
            f" SPEC_EXCH_FULL_HOUSE: \"[{c}.GetCustom('spec_exch_name')]\"\n"
            f" SPEC_EXCH_FULL_GENERIC: \"[{c}.GetCustom('spec_exch_lpre')]{city}[{c}.GetCustom('spec_exch_lpost')]\"\n"
            # the seat is set at the first monthly update after the opening: the opening toast names the capital
            f" SPEC_EXCH_FULL_GENERIC_CAP: \"[{c}.GetCustom('spec_exch_lpre')][{c}.GetCapital.GetCityHubName][{c}.GetCustom('spec_exch_lpost')]\"\n")
    # spec_exch_place's keys (custom_loc), so ROOT is the country whose name it is
    seat = "ROOT.GetCountry.MakeScope.Var('spec_exch_seat').GetState"
    out += "".join(f' SPEC_EXCH_PL_{k.upper()}: "[{seat}.{f}]"\n SPEC_EXCH_PL_{k.upper()}_CAP: "[ROOT.GetCountry.GetCapital.{f}]"\n'
                   for k, f in PLACES.items())
    out += (' SPEC_EXCH_PL_ADJ: "[ROOT.GetCountry.GetAdjectiveNoFormatting]"\n'
            ' SPEC_EXCH_PL_COUNTRY: "[ROOT.GetCountry.GetNameNoFormatting]"\n')
    return out + "".join(f' SPEC_HOUSE_LAND_{k}: "{n}"\n' for k, n in LANDMARKS.items())


def loc():
    import icons
    out = name_keys() + found_loc() + overview_loc()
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


def _issue_on():
    """GUI test (datacontext Goods): a Great Issue runs in the good."""
    import levers
    return levers.active("issue")


def _quote_run():
    """GUI call (datacontext Goods): quote the good, or drop it if our Board holds it (spec_sgui_quote toggles)."""
    return "GetScriptedGui('spec_sgui_quote').Execute(GuiScope.SetRoot(Country.MakeScope).AddScope('spec_good', Goods.MakeScope).End)"


def _quote_loc():
    import centres
    import levers
    import renown
    P = "Country.MakeScope"
    val = lambda name, c=P: f"{c}.Var('{name}').GetValueWithDefault('(CFixedPoint)0')"
    valid = f"[GetScriptedGui('spec_sgui_quote').IsValidTooltip(GuiScope.SetRoot({P}).AddScope('spec_good', Goods.MakeScope).End)]"
    # a Merchants' Bourse (charter 1) counts a quoted good's boom end CHARTER_QUOTE times
    times = (f"[SelectLocalization(EqualTo_CFixedPoint({val('spec_exch_known')}, '(CFixedPoint)1'), 'SPEC_QUOTE_X_MERCHANT', 'SPEC_QUOTE_X')]"
             if centres.NAMES_ON else "$SPEC_QUOTE_X$")
    stakes = (f"When a boom in [Goods.GetName] ends, the [concept_spec_trust] we win or lose counts #v {times}#!."
              + (f"\\n#P +{renown.QUOTE_GOOD:g}%#! [concept_spec_renown] should it end in a [concept_spec_correction]"
                 f"\\n#N {renown.QUOTE_BAD:g}%#! [concept_spec_renown] should it end in a [concept_spec_collapse]" if renown.ON else "")
              + "\\nA boom we restrain winds down quietly, and wins or loses us nothing.")
    issue = ("\\n\\nOnce [concept_spec_investor_interest] in it runs #v Eager#! or hotter we may float a Great Issue in it."
             if levers.ISSUE_ON else "")
    drop = (f"Dropping a good while [concept_spec_investor_interest] in it runs #v Eager#! or hotter costs us #N {UNQUOTE_TRUST:g}#! "
            "[concept_spec_trust] for each step above #v Keen#!.")
    months = f"[{P}.Var('spec_issue').GetValueWithDefault('(CFixedPoint)0')|0]"
    share = (f"Divide_CFixedPoint({P}.ScriptValue(Concatenate('spec_mv_', Goods.GetKey)), "
             f"Max_CFixedPoint({P}.Var('spec_mv_total').GetValueWithDefault('(CFixedPoint)1'), '(CFixedPoint)1'))")
    roof = f" Each [concept_spec_hall] grander than a #v {hall.NAMES[0]}#! gives it room for one more." if hall.ON else ""
    build, lv = f"{P}.Var('spec_hall_build')", f"{P}.ScriptValue('spec_hall_lv')"
    an = lambda name: "an" if name[0] in "AEIOU" else "a"
    # a locked place's second line only while the masons raise it; what its Hall calls for is in its tooltip
    locks = ("".join(f' SPEC_BOARD_LOCK_{L}: "Opens with {an(hall.NAMES[L - 1])} #v {hall.NAMES[L - 1]}#!"\n'
                     for L in range(2, hall.TOP + 1))
             + f' SPEC_BOARD_RISING: "Its doors open in #v [{build}.GetValue|0]#! '
                f"[SelectLocalization(GreaterThan_CFixedPoint({build}.GetValue, '(CFixedPoint)1'), 'SPEC_HALL_MONTHS', 'SPEC_HALL_MONTH')]\"\n") if hall.ON else ""
    concept = (' concept_spec_quoted_good: "Quoted Good"\n concept_spec_quoted_goods: "Quoted Goods"\n'
               ' concept_spec_quoted_good_desc: "A [concept_good] whose price a [concept_country]\'s [concept_spec_exchange] calls on its [concept_spec_board], '
               "with the house's good name standing behind it."
               + (f" Each [concept_spec_hall] grander than a #v {hall.NAMES[0]}#! gives the Board room for one more." if hall.ON else "")
               + f" A good can be quoted once it makes up #v {QUOTE_SHARE:.0%}#! of the market's trade, and only while "
               "[concept_spec_investor_interest] in it is #v Keen#! or cooler.\\n\\n"
               f"When a boom in a $concept_spec_quoted_good$ ends, the [concept_spec_trust] the Exchange wins or loses counts #v x{QUOTE_TRUST:g}#!"
               + (", and a [concept_spec_correction] or [concept_spec_collapse] wins or costs it [concept_spec_renown]" if renown.ON else "")
               + ". Dropping one while [concept_spec_investor_interest] in it runs #v Eager#! or hotter costs [concept_spec_trust]."
               + (" Only a $concept_spec_quoted_good$ can carry a [concept_spec_great_issue], and it stays on the Board while the Issue runs." if levers.ISSUE_ON else "")
               + '"\n'
               ' concept_spec_board: "Board"\n'
               f' concept_spec_board_desc: "The board on the wall of a [concept_country]\'s [concept_spec_exchange] where its brokers call the prices of its {QGS}. '
               + ((f"It has one place for each [concept_spec_hall] grander than a #v {hall.NAMES[0]}#!"
                   + (f", and a #v {centres.CHARTERS[1][0]}#! has {'one' if hall.MERCHANT == 1 else f'#v {hall.MERCHANT:g}#!'} more"
                      if hall.MERCHANT and centres.NAMES_ON else "") + ".")
                  if hall.ON else "It has one place for each Standing above #v Provincial#!.")
               + '"\n')
    return (concept + f' SPEC_BOARD_QUOTE_TT: "#header Quote [Goods.GetName] on Our Board#!\\n$TOOLTIP_DELIMITER$\\n'
            f'Our name stands behind every good our brokers quote. {stakes}{issue}\\n\\n{drop}\\n\\n{valid}"\n'
            f' SPEC_BOARD_DROP_TT: "#header Drop [Goods.GetName] from Our Board#!\\n$TOOLTIP_DELIMITER$\\n'
            f'Its place stands open for another good. {drop}\\n\\n{valid}"\n'
            f' SPEC_QUOTE_X: "x{QUOTE_TRUST:g}"\n'
            f' SPEC_QUOTE_X_MERCHANT: "x{centres.CHARTER_QUOTE:g}"\n'
            ' spec_quote_slot_tt: "Our Board has an open place"\n'
            f' spec_quote_traded_tt: "It makes up at least #v {QUOTE_SHARE:.0%}#! of our market\'s trade"\n'
            f' spec_quote_traded_fp_tt: "It makes up at least #v {QUOTE_SHARE * FREEPORT_SHARE * 100:g}%#! of our market\'s trade"\n'
            ' spec_quote_cool_tt: "[concept_spec_investor_interest] in it is #v Keen#! or cooler"\n'
            ' spec_quote_no_issue_tt: "No Great Issue runs in it"\n'
            ' SPEC_H_BOARD: "Our Board"\n'
            f' SPEC_H_BOARD_TT: "#header Our Board#!\\n$TOOLTIP_DELIMITER$\\nOur {QGS}, each with our name behind it. When a boom in one of '
            f'them ends, the [concept_spec_trust] our [concept_spec_exchange] wins or loses counts #v {times}#!.{roof}{levers.ISSUE_CONCEPT}"\n'
            f' SPEC_BOARD_RIGHT: "#v [{val("spec_quote_n")}|0]#! of #v [{val(hall.SLOTS)}|0]#! quoted"\n'
            ' SPEC_BOARD_OPEN: "Quote a Good"\n'
            f' SPEC_BOARD_OPEN_TT: "An open place on our {BOARD}. Our brokers will quote the good we choose."\n'
            ' SPEC_BOARD_PICK_HEAD: "Choose a good for our Board"\n'
            ' SPEC_BOARD_PICK_NONE: "#weak No other good makes up enough of our trade to be quoted.#!"\n'
            f" SPEC_BOARD_STATUS: \"[SelectLocalization({_issue_on()}, 'SPEC_BOARD_ISSUE', 'SPEC_BOARD_SHARE')]\"\n"
            f' SPEC_BOARD_ISSUE: "Our #v Great Issue#! runs #v {months}#! months more"\n'
            f' SPEC_BOARD_SHARE: "#v [{share}|%1]#! of our trade"\n'
            f' SPEC_MARK_QUOTED_TT: "#header [Goods.GetName] Is Quoted on Our Board#!\\n$TOOLTIP_DELIMITER$\\nIt is a {QG} of our [concept_spec_exchange]. {stakes}\\n\\n'
            f'#weak Our {BOARD} is kept on the Trading Floor.#!"\n'
            f' SPEC_BOARD_NONE: "#weak Our {BOARD} quotes its first good once our [concept_spec_exchange] reaches #v National#! Standing.#!"\n' + locks)


def board_marks(rd, pos=None):
    """For a good's row or panel (rd its reader, interest_list.var): a small badge while our Board quotes it, the Great
    Issue's in its place while one runs in it. Marks only: both are done from the Board (board), where they moved from
    the Intervention strip (owner 2026-12-05). pos: where in its parent, else it takes its place in a layout."""
    import icons
    from market_tab import gt
    issue, quoted = gt(rd("spec_issue")), gt(rd("spec_quote"))
    at = f"\tposition = {{ {pos[0]} {pos[1]} }}\n" if pos else ""
    badge = lambda vis, tex, tt: f"""widget = {{
	visible = "[{vis}]"
{at}	size = {{ 24 24 }}
	tooltip = "{tt}"
	icon = {{
		size = {{ 100% 100% }}
		texture = "gfx/interface/backgrounds/round_button_bg.dds"
	}}
	icon = {{
		size = {{ 70% 70% }}
		parentanchor = center
		texture = "{tex}"
	}}
}}
"""
    return (badge(issue, icons.path("lever_issue"), "SPEC_LEVER_ISSUE_TT")
            + badge(f"And({quoted}, Not({issue}))", icons.path("lever_quote"), "SPEC_MARK_QUOTED_TT"))


def _emblem_textures():
    """[(index, texture, tooltip)] in EMBLEMS order: houses, regions, symbols, nations."""
    import icons
    return ([(N[k], icon(k), f"SPEC_HOUSE_{k}") for k in KEYS]
            + [(H + r, icons.path(f"house_generic_{r}"), "") for r in range(1, G + 1)]
            + [(H + G + e, icons.path(f"house_extra_{e}"), "") for e in range(1, E + 1)]
            + [(H + G + E + j, icons.path(f"house_nation_{t.lower()}"), t) for j, (t, _) in enumerate(NATIONS, 1)])


FRAME_IN = 0.76  # round_frame_dec's dark opening across, as a share of the ring's size (measured 2026-12-05)


def in_ring(ring):
    """An emblem's size inside a round_frame_dec ring of size ring: its round reach (icons.EMBLEM_R) spans 0.85 of the
    opening (owner 2026-12-05: "they should basically take up most of that space in the circle")."""
    import icons
    return round(ring * FRAME_IN * 0.85 / (2 * icons.EMBLEM_R))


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


DESIGN = "spec_exch_design"  # GetVariableSystem: the "Our Exchange" popup is open
GRID = "spec_exch_grid"  # GetVariableSystem: the popup's emblem grid open
BGRID = "spec_exch_bgrid"  # GetVariableSystem: the popup's building grid open
NGRID = "spec_exch_ngrid"  # GetVariableSystem: the popup's list of names open (_ngrid)
OPEN_DESIGN = f"[GetVariableSystem.Set('{DESIGN}', '1')]\"\n\t\tonclick = \"[GetVariableSystem.Clear('{GRID}')]\"\n\t\tonclick = \"[GetVariableSystem.Clear('{BGRID}')]\"\n\t\tonclick = \"[GetVariableSystem.Clear('{NGRID}')]\"\n\t\tonclick = \"[GetVariableSystem.Clear('spec_exch_closing')]"  # an onclick's value


def _sg(name):
    return f"[GetScriptedGui('{name}').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"


def _ind(text, n):
    return "".join("\t" * n + line + "\n" if line else "\n" for line in text.splitlines())


def _fin_head():
    """D-013: the Finance window's two-line header names our Exchange, as vanilla's power bloc panel names the bloc
    (power_bloc_panel.gui:37); without an Exchange, "Finance" over our country's name."""
    import founding
    on = founding.FOUNDED.replace("Country", "GetPlayer") if founding.ON else ""
    pick = lambda a, b: f"[SelectLocalization({on}, '{a}', '{b}')]" if on else f"${a}$"
    # owner 2026-12-05: under the Exchange's name, the Exchange concept with its icon in place of "Finance"
    return (f' SPEC_FIN_HEAD: "{pick("SPEC_EXCH_NAME_ME", "SPEC_FINANCE")}"\n'
            f' SPEC_FIN_HEAD2: "{pick("SPEC_FIN_HEAD2_EXCH", "SPEC_FIN_HEAD2_NONE")}"\n'
            ' SPEC_FIN_HEAD2_EXCH: "[concept_spec_exchange]"\n'  # icons.PANEL_ICONS: its icon is set before it
            ' SPEC_FIN_HEAD2_NONE: "[GetPlayer.GetNameNoFlag]"\n')


def _gold_line(mask, w=70):
    """A gold rule that fades away from the words it stands beside (mask: left, right) or from its middle (center)."""
    return f"""icon = {{
	parentanchor = vcenter
	size = {{ {w} 3 }}
	texture = "gfx/interface/backgrounds/divider_gold.dds"
	modify_texture = {{
		texture = "gfx/interface/masks/fade_horizontal_{mask}.dds"
		spriteType = Corneredstretched
		spriteborder = {{ 0 0 }}
		blend_mode = alphamultiply
	}}
}}
"""


def hero(w, edit=True, stats=True, full=False, ring=None):
    """Overview, top: the banner, as vanilla's power bloc overview (power_bloc_panel.gui:966): the trading floor
    painting edge to edge under its fade and frame, our emblem standing where the bloc's rulers stand, the world rank
    badge in the corner, the pencil to the designer, the name plate under it (lore in the name's tooltip), the seat line
    naming our Hall, and the five Halls down the painting's left edge (hall.track). edit=False: no pencil and no button that raises the
    Hall (the designer's own preview, another's Exchange). stats=False: without the score, Trust and the Hall.
    full: the Overview's, across the whole panel without plate or frame, and no name (owner 2026-12-05: the window's
    header names it). ring: Market Confidence's ring at the right edge (_conf_ring), the Overview's by default and
    another Exchange's view (owner 2026-12-06)."""
    import icons
    ring = full if ring is None else ring
    # the painting cropped to the banner (icons.py <name>_banner): the charter's building from its square, else (no
    # charter, or its painting not made) the trading floor
    import centres as exch
    known = "GetPlayer.MakeScope.Var('spec_exch_known').GetValueWithDefault('(CFixedPoint)0')"
    built = [n for n, _ in exch.CARDS if icons.has(f"picture_charter_{n}")] if exch.NAMES_ON else []
    pic = lambda name, vis: ("\tbackground = {\n" + (f"\t\tvisible = \"[{vis}]\"\n" if vis else "")
                             + f"\t\ttexture = \"{icons.DIR}/{name}_banner.dds\"\n\t\tusing = fade_top_illus\n\t}}\n")
    held = lambda n: f"EqualTo_CFixedPoint({known}, '(CFixedPoint){n}')"
    anyof = lambda xs: xs[0] if len(xs) == 1 else f"Or({xs[0]}, {anyof(xs[1:])})"
    back = ("".join(pic(f"picture_charter_{n}", held(n)) for n in built)
            + (pic("picture_rival", f"Not({anyof([held(n) for n in built])})" if built else "")
               if icons.has("picture_rival") else ""))
    # the building we chose (BUILDINGS), else Its Own: our house's hall; no house (or a save from before) keeps the
    # charter's painting
    blt = [i for i in range(1, len(BUILDINGS) + 1) if icons.has(f"backdrop_{i}")]
    if blt:
        own = _own_hall()
        back = (f"widget = {{\n\tvisible = \"[And(Not({BUILDING}.IsSet), Not({own}))]\"\n\tsize = {{ 100% 100% }}\n"
                f"{_ind(back, 1)}}}\n"
                + "".join(pic(f"backdrop_{i}", f"EqualTo_CFixedPoint({BUILDING}.GetValueWithDefault('(CFixedPoint)0'), "
                                                f"'(CFixedPoint){i}')") for i in blt)
                + "".join(pic(f"hall_{k}", _hall_vis(k)) for k in _halls()))
    rank = "GetPlayer.MakeScope.Var('spec_centre_rank')"
    is_n = lambda n: f"EqualTo_CFixedPoint({rank}.GetValueWithDefault('(CFixedPoint)0'), '(CFixedPoint){n}')"
    # vanilla's badges: rank 1 draws powerbloc_rank_04, 2 _03, 3 _02, lower _01 (shared/flags.gui:165)
    badges = "".join(f"""		icon = {{
			visible = "[{vis}]"
			size = {{ 100% 100% }}
			texture = "gfx/interface/flag/powerbloc_rank_0{tex}.dds"
		}}
""" for vis, tex in ((is_n(1), 4), (is_n(2), 3), (is_n(3), 2),
                     (f"GreaterThan_CFixedPoint({rank}.GetValueWithDefault('(CFixedPoint)0'), '(CFixedPoint)3')", 1)))
    pencil = f"""	button_icon_edit = {{
		position = {{ -8 8 }}
		size = {{ 30 30 }}
		parentanchor = right
		onclick = "[GetVariableSystem.Clear('{TAB}')]"
		onclick = "{OPEN_DESIGN}"
		tooltip = "SPEC_DESIGN_OPEN_TT"
	}}
"""
    # owner 2026-12-03: the seat's map finder after its name, "so players can click it and it will zoom the map to where
    # their market capital is"; before its first month an Exchange has no seat stored and its capital stands for it
    seat = "GetPlayer.MakeScope.Var('spec_exch_seat')"
    zoom = "".join(f"""button_icon_zoom = {{
	visible = "[{vis}]"
	datacontext = "[{ctx}]"
	size = {{ 24 24 }}
	parentanchor = vcenter
	onclick = "[State.ZoomToCapital]"
	tooltip = "SPEC_HERO_SEAT_ZOOM_TT"
}}
""" for vis, ctx in ((f"{seat}.IsSet", f"{seat}.GetState"), (f"Not({seat}.IsSet)", "GetPlayer.GetCapital")))
    # the painting at its own shape (icons.BANNER), whole (owner 2026-12-03: "so you can see the whole picture")
    pic_h = round(w * icons.BANNER[1] / icons.BANNER[0])
    top = pic_h - RING_UP  # the ring's top
    name_y = pic_h + (SIDE_H + BAR_H + 4 if stats else RING - RING_UP + 2)
    line = _gold_line
    # the Halls down the left edge under the rank badge (owner 2026-12-05: option C, "more polished and well padded")
    trk = _ind(hall.track(70, pic_h - 8, edit), 1) if stats and hall.ON else ""
    name = "" if full else f"""		textbox = {{
			parentanchor = hcenter
			autoresize = yes
			max_width = {w - 40}
			elide = right
			align = center|nobaseline
			default_format = "#header"
			using = header_font
			using = fontsize_xxl
			fontsize_min = 16
			text = "SPEC_FOUND_NAME_NOW"
			tooltip = "SPEC_HOUSE_LORE"
		}}
"""
    plate = "\tbackground = {\n\t\tusing = default_header_bg\n\t}\n"  # owner 2026-12-05: the plate back on the Overview, the frame not
    frame = "" if full else ("\twidget = {\n\t\tsize = { 100% 100% }\n\t\talwaystransparent = yes\n"
                             "\t\tbackground = {\n\t\t\tusing = simple_frame\n\t\t}\n\t}\n")
    return f"""widget = {{
	size = {{ {w} {name_y + (36 if full else NAME_H)} }}
	parentanchor = hcenter
	### one plaque, laid out as a coat of arms (owner 2026-12-05: "combine the icon, name, location, background, and
	### anything else into more of one component"): the plate runs behind the painting, whose foot fades into it, so
	### nothing meets at a seam; the crest stands at the centre, the score and Trust at its sides, the name under them
{plate}	widget = {{
		size = {{ {w} {pic_h} }}
{_ind(back, 1)}	}}
{trk}	widget = {{
		visible = "[{rank}.IsSet]"
		position = {{ 5 5 }}
		size = {{ 57 57 }}
		tooltip = "SPEC_CENTRE_PLACE_TT"
{badges}		textbox = {{
			parentanchor = center
			align = hcenter|nobaseline
			autoresize = yes
			text = "SPEC_HERO_RANK_N"
		}}
	}}
{pencil if edit else ""}{_ind(_conf_ring(), 1) if ring else ""}{_ind(_stats(w, pic_h), 1) if stats else ""}	### our emblem in vanilla's gold ring (round_frame_dec, as the charter's under it), standing into the painting
	widget = {{
		size = {{ {RING} {RING} }}
		position = {{ 0 {top} }}
		parentanchor = top|hcenter
		icon = {{
			size = {{ {RING + 44} {RING + 44} }}
			parentanchor = center
			texture = "{icons.DIR}/{icons.SHADOW}.dds"
		}}
		icon = {{
			size = {{ 100% 100% }}
			texture = "gfx/interface/backgrounds/round_frame_dec.dds"
		}}
{_ind(emblem("GetPlayer", in_ring(RING), 0, "SPEC_HERO_EMBLEM_TT", "center"), 2)}	}}
	### the name in the header font (lore in its tooltip), and under it the seat with its map finder between two
	### gold lines (owner 2026-12-03: "put the location under the name")
	flowcontainer = {{
		position = {{ 0 {name_y} }}
		parentanchor = top|hcenter
		direction = vertical
		spacing = 2
{name}		flowcontainer = {{
			parentanchor = hcenter
			spacing = 8
			ignoreinvisible = yes
{_ind(line("left"), 3)}			textbox = {{
				parentanchor = vcenter
				autoresize = yes
				max_width = {w - 240}
				elide = right
				align = nobaseline
				text = "SPEC_HERO_SEAT"
{'				tooltip = "SPEC_H_HALL_TT"' + chr(10) if edit and hall.ON else ""}			}}
{_ind(zoom, 3)}{_ind(line("right"), 3)}		}}
	}}
{frame}}}
"""


RING, RING_UP = 132, 56  # the emblem's gold ring, and how far it stands into the painting
SIDE_H, BAR_H = 80, 52  # beside the ring: a figure with its medal; under it its levels bar in the ornate frame
NAME_H = 76  # the name, the seat under it, and the plaque's foot
HERO_W = 560  # the Overview's banner across the panel, as vanilla's power bloc banner (power_bloc_panel.gui:971)


def _stat_side(right, w, y, medal, label, level, num, move, bar, tt):
    """One of the crest's two supporters: a medal at the plaque's edge, beside it the figure's name, its number with
    the month's change and the level held, and under them its levels bar in vanilla's ornate cohesion frame
    (power_bloc_panel.gui:1440). right: mirrored, for the plaque's right half. bar: a width -> the bar."""
    sw = (w - RING) // 2 - 14  # the room beside the ring
    bw = w // 2 - 50
    a = "right" if right else "left"
    sign = -1 if right else 1
    figures = [f"""textbox = {{
	parentanchor = vcenter
	autoresize = yes
	align = nobaseline
	using = fontsize_xxl
	text = "{num}"
}}
""", f"""textbox = {{
	parentanchor = vcenter
	autoresize = yes
	align = nobaseline
	text = "{move}"
}}
"""]
    return f"""widget = {{
	position = {{ {sign * 10} {y + 2} }}
	parentanchor = top|{a}
	size = {{ {sw} {SIDE_H - 4} }}
{_ind(medal(a), 1)}	widget = {{
		position = {{ {sign * 64} 0 }}
		parentanchor = top|{a}
		size = {{ {sw - 64} 100% }}
		tooltip = "{tt}"
		textbox = {{
			parentanchor = top|{a}
			autoresize = yes
			max_width = {sw - 64}
			fontsize_min = 12
			elide = right
			align = nobaseline
			using = fontsize_large
			text = "{label}"
		}}
		flowcontainer = {{
			position = {{ 0 21 }}
			parentanchor = top|{a}
			spacing = 6
			ignoreinvisible = yes
{_ind("".join(figures[::sign]), 3)}		}}
		flowcontainer = {{
			position = {{ 0 53 }}
			parentanchor = top|{a}
{_ind(level, 3)}		}}
	}}
}}
widget = {{
	position = {{ {sign * 6} {y + SIDE_H} }}
	parentanchor = top|{a}
	size = {{ {bw + 30} {BAR_H} }}
	flowcontainer = {{
		position = {{ 0 -5 }}
		parentanchor = center
		direction = vertical
{_ind(bar(bw), 2)}	}}
	icon = {{
		size = {{ 100% 100% }}
		texture = "gfx/interface/progressbar/cohesion_bar.dds"
	}}
}}
"""


def _stats(w, y):
    """The score with our Standing (owner 2026-12-02: "probably the most important stat") at the crest's left and Trust
    with its level at its right, from y down. Read for the datacontext's Country, so the view popup can show another's."""
    import centres as exch
    import icons
    from market_tab import v, fx
    stand = v("spec_exch_stand")
    held = lambda t: f"EqualTo_CFixedPoint({stand}, {fx(t)})"
    # a Standing below ours shows full, ours full and lit, those above empty
    segs = [(f"Subtract_CFixedPoint({stand}, {fx(t - 1)})", held(t), f"SPEC_EXCH_TIER_TT_{t}") for t in range(4)]
    medal = lambda vis, tex, tt: lambda a: ("icon = {\n" + (f'\tvisible = "[{vis}]"\n' if vis else "")
                                            + f'\tsize = {{ 58 58 }}\n\tparentanchor = vcenter|{a}\n\ttexture = "{tex}"\n\ttooltip = "{tt}"\n}}\n')
    tiers = lambda a: "".join(medal(held(t), icons.path(f"exch_tier_{t}"), f"SPEC_EXCH_TIER_TT_{t}")(a) for t in range(4))
    names = "".join(f"""textbox = {{
	visible = "[{held(t)}]"
	autoresize = yes
	parentanchor = vcenter
	align = nobaseline
	using = fontsize_large
	text = "SPEC_EXCH_STAND_LV_{t}"
	tooltip = "SPEC_EXCH_TIER_TT_{t}"
}}
""" for t in range(4))
    return (_stat_side(False, w, y, tiers, "SPEC_EXCH_SCORE_LBL", names, "SPEC_EXCH_SCORE_NUM", "SPEC_EXCH_SCORE_MOVE",
                       lambda bw: exch.levels_bar(segs, bw), "SPEC_EXCH_CALC_TT")
            + _stat_side(True, w, y, medal("", icons.path("concept_trust"), "SPEC_EXCH_G_TRUST_TT"), "SPEC_EXCH_TRUST_LBL",
                         exch.trust_level_now(), "SPEC_EXCH_TRUST_NUM", "SPEC_EXCH_TRUST_MOVE", exch.trust_bar,
                         "SPEC_EXCH_G_TRUST_TT"))


def _conf_ring():
    """The Overview banner's right edge under the pencil, across from the Halls: Market Confidence's ring and state
    icon as on Speculation (market_tab.conf_gauge), the figure and its month's change under it (owner 2026-12-05: "to
    help give a view into market confidence in the exchange")."""
    import icons
    from market_tab import conf_gauge
    # owner 2026-12-05 ("hard to see it against the background image"): the emblem's soft shadow under the gauge's dark
    # disc. No gold ring: round_frame_dec's solid centre covered the gauge once its texture loaded ("for a split second
    # as the panel loads but then it just is a blank circle"; interest_list.py hit the same), and "those circle frames
    # spammed everywhere"
    return f"""flowcontainer = {{
	position = {{ -10 44 }}
	parentanchor = top|right
	direction = vertical
	spacing = 4
	widget = {{
		parentanchor = hcenter
		size = {{ 112 112 }}
		icon = {{
			size = {{ 156 156 }}
			parentanchor = center
			texture = "{icons.DIR}/{icons.SHADOW}.dds"
		}}
{_ind(conf_gauge(104, chr(9) + "parentanchor = center" + chr(10)), 2)}	}}
	textbox = {{
		parentanchor = hcenter
		autoresize = yes
		align = nobaseline
		text = "SPEC_HERO_CONF"
		tooltip = "SPEC_CARD_CHANGE_TT"
		background = {{
			using = blurry_dark_background
			margin = {{ 6 3 }}
		}}
	}}
}}
"""


PICK = "spec_board_pick"  # GetVariableSystem: the Board's grid of goods open


def board(w):
    """Trading Floor tab, the Board: every place our floor could hold (owner 2026-12-05: "show all good quoting slots
    but just show they are locked if they are not unlocked yet and show requirement to unlock the additional level").
    A row for each quoted good: its share of our trade, its Investor Interest bar as in the goods panel, the Great Issue
    floated from it (levers.issue_item) and a cross that drops it. An open place opens a grid of the goods we could
    quote, as the emblems' and the buildings' grids. Then a locked row for each Hall not yet raised: its name, what it
    calls for, and on the next one the arrow that raises it. Quoting and the Great Issue are done here alone: they left
    the Speculation tab's Intervention strip, which holds the government's two levers (owner 2026-12-05)."""
    import icons
    import interest_list
    import levers
    from market_tab import good_var, v, fx, gt, block, vhead
    bar, (bw, bh) = interest_list.sized(good_var, seg=26, bar_h=16, name_h=20, crash=30)
    rh = max(bh, 52) + 12
    P, run, issue_on = "Country.MakeScope", _quote_run(), _issue_on()
    sw = 42 if levers.ISSUE_ON else 0  # the Great Issue's button in its frame
    nw = w - 70 - bw - sw - 44
    float_ = (f"""	flowcontainer = {{
		position = {{ -26 0 }}
		parentanchor = right|vcenter
		using = set_level_bar_background
{_ind(levers.issue_item(), 2)}	}}
""" if levers.ISSUE_ON else "")
    row = f"""widget = {{
	datacontext = "[Scope.GetGoods]"
	size = {{ {w} {rh} }}
	background = {{
		using = entry_bg_simple
	}}
	icon = {{
		size = {{ 48 48 }}
		position = {{ 12 0 }}
		parentanchor = vcenter
		texture = "gfx/interface/market_view/trade_good_icon_bg.dds"
	}}
	icon = {{
		size = {{ 40 40 }}
		position = {{ 16 0 }}
		parentanchor = vcenter
		texture = "[Goods.GetTexture]"
		tooltip = "[Goods.GetName]"
	}}
	flowcontainer = {{
		position = {{ 70 0 }}
		parentanchor = vcenter
		direction = vertical
		textbox = {{
			autoresize = yes
			max_width = {nw}
			elide = right
			fontsize_min = 13
			align = left|nobaseline
			using = fontsize_large
			text = "[Goods.GetNameNoIcon]"
		}}
		textbox = {{  # wraps: the Great Issue's line was cut short in its {nw} (owner 2026-12-05)
			autoresize = yes
			multiline = yes
			max_width = {nw}
			align = left|nobaseline
			using = fontsize_small
			text = "SPEC_BOARD_STATUS"
		}}
	}}
	widget = {{
		size = {{ {bw} {bh} }}
		position = {{ -{sw + 34} 0 }}
		parentanchor = right|vcenter
{_ind(bar, 2)}	}}
{float_}	close_button = {{
		position = {{ -3 3 }}
		parentanchor = right
		size = {{ 20 20 }}
		enabled = "[And(Country.IsLocalPlayer, Not({issue_on}))]"
		onclick = "[{run}]"
		onclick = "[GetVariableSystem.Clear('{PICK}')]"
		tooltip = "SPEC_BOARD_DROP_TT"
	}}
}}
"""
    free = lambda i: gt(f"Subtract_CFixedPoint({v(hall.SLOTS)}, {v('spec_quote_n')})", i - 0.5)
    listed = f"GetScriptedGui('spec_sgui_board_pick').Execute(GuiScope.SetRoot({P}).End)"
    empty = "".join(f"""button = {{
	visible = "[{free(i)}]"
	size = {{ {w} 52 }}
	using = default_button
	enabled = "[Country.IsLocalPlayer]"
	tooltip = "SPEC_BOARD_OPEN_TT"
	onclick = "[{listed}]"
	onclick = "[GetVariableSystem.Toggle('{PICK}')]"
	flowcontainer = {{
		parentanchor = center
		spacing = 8
		icon = {{
			size = {{ 30 30 }}
			parentanchor = vcenter
			texture = "gfx/interface/buttons/button_icons/plus.dds"
		}}
		textbox = {{
			autoresize = yes
			parentanchor = vcenter
			align = nobaseline
			using = fontsize_large
			text = "SPEC_BOARD_OPEN"
		}}
	}}
}}
""" for i in range(1, hall.TOP + hall.MERCHANT))
    # the grid: each good that makes up enough of our trade and is not on the Board (spec_sgui_board_pick lists them as
    # it opens), five a row; one running hot is dimmed, and its tooltip says why it cannot be quoted yet
    can = f"And(Country.IsLocalPlayer, LessThan_CFixedPoint({good_var('spec_word')}, {fx(EAGER - 0.5)}))"
    cell = f"""widget = {{
	datacontext = "[Scope.GetGoods]"
	size = {{ 104 92 }}
	tooltip = "SPEC_BOARD_QUOTE_TT"
	button = {{
		size = {{ 100 88 }}
		parentanchor = center
		using = default_button
		using = select_button_sound
		enabled = "[{can}]"
		onclick = "[{run}]"
		onclick = "[GetVariableSystem.Clear('{PICK}')]"
	}}
	widget = {{
		size = {{ 100% 100% }}
		alpha = "[TransparentIfFalse({can})]"
		icon = {{
			size = {{ 48 48 }}
			position = {{ 0 8 }}
			parentanchor = top|hcenter
			texture = "gfx/interface/market_view/trade_good_icon_bg.dds"
		}}
		icon = {{
			size = {{ 40 40 }}
			position = {{ 0 12 }}
			parentanchor = top|hcenter
			texture = "[Goods.GetTexture]"
		}}
		textbox = {{
			position = {{ 0 -7 }}
			size = {{ 92 28 }}
			parentanchor = bottom|hcenter
			multiline = yes
			fontsize = 13
			fontsize_min = 11
			elide = right
			align = center|nobaseline
			text = "[Goods.GetNameNoIcon]"
		}}
	}}
}}
"""
    could = "GetPlayer.MakeScope.GetList('spec_quotable')"
    grid = f"""flowcontainer = {{
	visible = "[And(GetVariableSystem.Exists('{PICK}'), {free(1)})]"
	direction = vertical
	parentanchor = hcenter
	margin = {{ 0 8 }}
	spacing = 6
	background = {{
		using = dark_area
	}}
	textbox = {{
		parentanchor = hcenter
		autoresize = yes
		align = nobaseline
		text = "SPEC_BOARD_PICK_HEAD"
	}}
	dynamicgridbox = {{
		parentanchor = hcenter
		datamodel_wrap = 5
		flipdirection = yes
		datamodel = "[{could}]"
		item = {{
{_ind(cell, 3)}		}}
	}}
	textbox = {{
		visible = "[IsDataModelEmpty({could})]"
		size = {{ {w} 30 }}
		align = center|nobaseline
		text = "SPEC_BOARD_PICK_NONE"
	}}
}}
"""
    lv = f"{P}.ScriptValue('spec_hall_lv')"
    raise_ = lambda call: f"[GetScriptedGui('spec_sgui_hall_raise').{call}(GuiScope.SetRoot({P}).End)]"
    # owner 2026-12-05 ("way too long when locked"): each locked place shows the Hall that opens it as the Hall track
    # does (hall.track), dark with the padlock, the plus on the next once it can be raised and the ring while it rises;
    # one short line under its name, the rest in the tooltip
    build = f"{P}.Var('spec_hall_build')"
    can = f"And(Country.IsLocalPlayer, {raise_('IsValid')[1:-1]})"
    lock = lambda L: (lambda nxt: f"""widget = {{
	visible = "[LessThan_CFixedPoint({lv}, {fx(L - 0.5)})]"
	size = {{ {w} 52 }}
	tooltip = "SPEC_HALL_SEG_TT_{L}"
	background = {{
		using = entry_bg_simple
	}}
	widget = {{
		size = {{ 48 48 }}
		position = {{ 12 0 }}
		parentanchor = vcenter
		icon = {{
			size = {{ 100% 100% }}
			texture = "gfx/interface/backgrounds/round_button_bg.dds"
		}}
		icon = {{
			size = {{ 100% 100% }}
			using = circle_bg_simple_dark
		}}
		icon = {{
			size = {{ 44 44 }}
			parentanchor = center
			alpha = 0.4
			color = {{ 0.35 0.35 0.35 1 }}
			texture = "{icons.path(f'hallicon_{L}')}"
		}}
		icon = {{
			visible = "[Or(Not({nxt}), And(Not({build}.IsSet), Not({can})))]"
			size = {{ 22 22 }}
			parentanchor = center
			texture = "gfx/interface/buttons/button_icons/lock.dds"
		}}
		button_icon_plus_action = {{
			visible = "[And({nxt}, And(Not({build}.IsSet), {can}))]"
			size = {{ 28 28 }}
			parentanchor = center
			onclick = "{raise_('Execute')}"
			tooltip = "SPEC_HALL_RAISE_TT"
		}}
		round_progress_default = {{
			visible = "[And({nxt}, {build}.IsSet)]"
			size = {{ 54 54 }}
			parentanchor = center
			value = "[FixedPointToFloat(Divide_CFixedPoint(Subtract_CFixedPoint('(CFixedPoint){hall.MONTHS}', {build}.GetValue), '(CFixedPoint){hall.MONTHS}'))]"
		}}
	}}
	flowcontainer = {{
		position = {{ 70 0 }}
		parentanchor = vcenter
		direction = vertical
		textbox = {{
			autoresize = yes
			align = left|nobaseline
			using = fontsize_large
			text = "SPEC_BOARD_LOCK_{L}"
		}}
		textbox = {{
			visible = "[And({nxt}, {build}.IsSet)]"  # what it calls for is in the row's tooltip as requirement lines (owner 2026-12-05)
			autoresize = yes
			max_width = {w - 90}
			elide = right
			align = left|nobaseline
			using = fontsize_small
			default_format = "#weak"
			text = "SPEC_BOARD_RISING"
		}}
	}}
}}
""")(gt(lv, L - 1.5))
    # without the Hall the places come from Standing: a Provincial Exchange is told when its first opens
    none = f"Not(Or({gt(v(hall.SLOTS), 0.5)}, {gt(v('spec_quote_n'), 0.5)}))"
    locked = ("".join(lock(L) for L in range(2, hall.TOP + 1)) if hall.ON else
              f'textbox = {{\n\tvisible = "[{none}]"\n\tsize = {{ {w} 40 }}\n\talign = center|nobaseline\n\ttext = "SPEC_BOARD_NONE"\n}}\n')
    body = f"""flowcontainer = {{
	direction = vertical
	spacing = 4
	ignoreinvisible = yes
	flowcontainer = {{
		datamodel = "[GetPlayer.MakeScope.GetList('spec_quoted')]"
		direction = vertical
		spacing = 4
		item = {{
{_ind(row, 3)}		}}
	}}
{_ind(empty + grid + locked, 1)}}}
"""
    return block(vhead("SPEC_H_BOARD"), body)


def _name_row(w):
    """The designer's name: our name in a field that opens the list of names (_ngrid) on a click, and the die beside
    it that draws one that suits us. Owner 2026-12-06 "a name picker": the engine cannot keep typed text (the field's
    text never reached the variable system, and a flag made from it came back ERROR_FLAG_INDEX)."""
    fw = w - 100
    return f"""textbox = {{
	parentanchor = hcenter
	autoresize = yes
	align = nobaseline
	default_format = "#title"
	text = "SPEC_DESIGN_NAME_H"
}}
widget = {{
	size = {{ {w} 52 }}
	button = {{
		position = {{ 20 0 }}
		size = {{ {fw} 44 }}
		parentanchor = vcenter
		tooltip = "SPEC_DESIGN_NAME_TT"
		using = select_button_sound
		onclick = "[GetVariableSystem.Toggle('{NGRID}')]"
		onclick = "[GetVariableSystem.Clear('{GRID}')]"
		onclick = "[GetVariableSystem.Clear('{BGRID}')]"
		background = {{
			using = text_edit_bg
		}}
		textbox = {{
			position = {{ 10 0 }}
			size = {{ {fw - 54} 44 }}
			parentanchor = vcenter
			align = nobaseline
			elide = right
			default_format = "#title"
			text = "SPEC_FOUND_NAME_NOW"
		}}
		icon = {{
			position = {{ -12 0 }}
			size = {{ 24 24 }}
			parentanchor = right|vcenter
			texture = "gfx/interface/buttons/expand_arrow.dds"
			framesize = {{ 100 100 }}
		}}
	}}
	button_icon_round_action = {{
		position = {{ -24 0 }}
		size = {{ 44 44 }}
		parentanchor = right|vcenter
		onclick = "[GetVariableSystem.Clear('{NGRID}')]"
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
textbox = {{
	parentanchor = hcenter
	autoresize = yes
	align = nobaseline
	using = fontsize_small
	text = "SPEC_DESIGN_NAME_HINT"
}}
"""


def _ngrid(w):
    """The list of names, shown in place of the preview: our own, our house's landmark, then each style (STYLES) that
    suits us, as the die draws them (spec_sgui_exch_name_<n> is valid only then); a click takes one and closes it."""
    style = "GetPlayer.MakeScope.Var('spec_exch_style')"
    on = lambda n: (f"Not({style}.IsSet)" if not n else
                    f"EqualTo_CFixedPoint({style}.GetValueWithDefault('(CFixedPoint)0'), '(CFixedPoint){n}')")
    row = lambda n: f"""button = {{
	visible = "[GetScriptedGui('spec_sgui_exch_name_{n}').IsValid(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
	size = {{ {w - 40} 34 }}
	using = select_button_sound
	onclick = "{_sg(f'spec_sgui_exch_name_{n}')}"
	onclick = "[GetVariableSystem.Clear('{NGRID}')]"
	background = {{
		using = entry_bg_simple
	}}
	icon = {{
		visible = "[{on(n)}]"
		size = {{ 100% 100% }}
		using = highlighted_square_selection
	}}
	textbox = {{
		position = {{ 14 0 }}
		size = {{ {w - 68} 34 }}
		parentanchor = vcenter
		align = left|nobaseline
		elide = right
		text = "SPEC_NAME_OPT_{n}"
	}}
}}
"""
    return f"""scrollarea = {{
	visible = "[GetVariableSystem.Exists('{NGRID}')]"
	size = {{ {w} 410 }}
	parentanchor = hcenter
	scrollbarpolicy_horizontal = always_off
	scrollbar_vertical = {{
		using = vertical_scrollbar
	}}
	scrollwidget = {{
		flowcontainer = {{
			direction = vertical
			ignoreinvisible = yes
			margin_left = 20
			spacing = 4
{_ind("".join(row(n) for n in range(len(STYLES) + 2)), 3)}		}}
	}}
}}
"""


def _ngrid_loc():
    """Each name in the list (_ngrid) as it would read for us: SPEC_NAME_OPT_<n>, 0 our own, 1 our landmark."""
    seat = "GetPlayer.MakeScope.Var('spec_exch_seat').GetState"
    place = {"city": "$SPEC_EXCH_CITY_ME$", "state": "[SelectLocalization(" + seat + ".IsValid, 'SPEC_NAME_PL_SEAT', 'SPEC_NAME_PL_CAP')]",
             "adj": "[GetPlayer.GetAdjectiveNoFormatting]", "country": "[GetPlayer.GetNameNoFormatting]", "": ""}
    return (' SPEC_NAME_OPT_0: "$SPEC_EXCH_OWN_ME$"\n'
            " SPEC_NAME_OPT_1: \"[GetPlayer.GetCustom('spec_exch_landmark')]\"\n"
            + "".join(f' SPEC_NAME_OPT_{s}: "{pre}{place[kind]}{post}"\n' for s, (pre, kind, post, _) in enumerate(STYLES, 2))
            + f' SPEC_NAME_PL_SEAT: "[{seat}.GetName]"\n SPEC_NAME_PL_CAP: "[GetPlayer.GetCapital.GetName]"\n')


def _grid(w):
    """The emblem grid, shown in place of the preview and its options: its own first, then the Exchanges of history, the nations, the regions and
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


TAB = "spec_exch_ptab"  # GetVariableSystem: 'seat' shows the popup's Seat tab, else Identity
SEAT_TAB = f"GetVariableSystem.HasValue('{TAB}', 'seat')"
OPEN_SEAT = f"[GetVariableSystem.Set('{TAB}', 'seat')]\"\n\tonclick = \"{OPEN_DESIGN}"  # an onclick's value: the popup at Seat
PW = 600  # the popup's content width, as vanilla's power bloc customization
ICON = "gfx/interface/icons/"


def _tabs():
    """The popup's two tabs: vanilla's tab_buttons, as power_bloc_customization_popup_type uses them."""
    one = lambda n, key, on, click: f"""	blockoverride "{n}_button" {{
		text = "{key}"
	}}
	blockoverride "{n}_button_tooltip" {{
		tooltip = "{key}_TT"
	}}
	blockoverride "{n}_button_click" {{
		onclick = "{click}"
	}}
	blockoverride "{n}_button_visibility" {{
		visible = "[{on}]"
	}}
	blockoverride "{n}_button_visibility_checked" {{
		visible = "[Not({on})]"
	}}
	blockoverride "{n}_button_selected" {{
		text = "{key}"
	}}
"""
    return f"""widget = {{
	size = {{ {PW} 44 }}
	tab_buttons = {{
{_ind(one("first", "SPEC_DESIGN_TAB_ID", f"Not({SEAT_TAB})", f"[GetVariableSystem.Clear('{TAB}')]")
      + one("second", "SPEC_DESIGN_TAB_SEAT", SEAT_TAB, f"[GetVariableSystem.Set('{TAB}', 'seat')]"), 1)}	}}
}}
"""


def _building_now():
    from market_tab import fx
    out = "'SPEC_BUILDING_1'"
    for i in range(len(BUILDINGS), 1, -1):
        out = f"SelectLocalization(EqualTo_CFixedPoint({BUILDING}.GetValueWithDefault('(CFixedPoint)1'), {fx(i)}), 'SPEC_BUILDING_{i}', {out})"
    return f"[SelectLocalization({BUILDING}.IsSet, {out}, 'SPEC_BUILDING_OWN')]"


def _halls():
    """The houses whose own hall is painted (icons hall_<key>)."""
    import icons
    return [k for k in KEYS if icons.has(f"hall_{k}")]


def _hall_vis(k):
    """Its Own, and the house is k."""
    from market_tab import fx
    return f"And(Not({BUILDING}.IsSet), EqualTo_CFixedPoint({HOUSE}.GetValueWithDefault('(CFixedPoint)0'), {fx(N[k])}))"


def _own_hall():
    """Our house has a painted hall."""
    from market_tab import fx
    ks = _halls()
    if len(ks) == len(KEYS):
        return f"{HOUSE}.IsSet"
    out = "Never"  # ponytail: an Or chain only while some halls are unpainted
    for k in ks:
        out = f"Or(EqualTo_CFixedPoint({HOUSE}.GetValueWithDefault('(CFixedPoint)0'), {fx(N[k])}), {out})"
    return out if ks else "Never"


def _building_pics(var, w, h):
    """The chosen building's painting (its banner crop), one icon per building, the chosen one shown; unset shows
    our house's own hall."""
    import icons
    from market_tab import fx
    pic = lambda vis, tex: f"""icon = {{
	visible = "[{vis}]"
	size = {{ {w} {h} }}
	texture = "{icons.DIR}/{tex}_banner.dds"
}}
"""
    return ("".join(pic(f"EqualTo_CFixedPoint({var}.GetValueWithDefault('(CFixedPoint)0'), {fx(i)})", f"backdrop_{i}")
                    for i in range(1, len(BUILDINGS) + 1) if icons.has(f"backdrop_{i}"))
            + "".join(pic(_hall_vis(k), f"hall_{k}") for k in _halls()))


def _bgrid(w):
    """The building grid, open in place of the preview as the emblems' is (owner 2026-12-05: "a building selector as a
    grid kind of like emblem selector and make it look nice instead of just swapping between them"): each hall a small
    plaque as the Overview's, its painting fading into the plate over its name, three a row at the preview's own width;
    our house's own hall leads across the top under its real name (HALLS). A click takes one and closes the grid."""
    import icons
    from market_tab import fx
    gap, foot = 8, 20
    tw = (w - 2 * gap) // 3
    th = round(tw * icons.BANNER[1] / icons.BANNER[0])
    # ours stands a lore line taller, so the longest lore (New York's, three lines) shows whole; its painting keeps its shape
    oh = th + 18
    ow = round(oh * icons.BANNER[0] / icons.BANNER[1])
    # a cell's painting fades down into the plate; ours fades to the right, into its words
    side = ('modify_texture = {\n\t\ttexture = "gfx/interface/masks/fade_horizontal_less_right.dds"\n'
            "\t\tspriteType = Corneredstretched\n\t\tspriteborder = { 0 0 }\n\t\tblend_mode = alphamultiply\n\t}")
    back = lambda tex, vis="", fade="using = fade_top_illus": (
        "background = {\n" + (f'\tvisible = "[{vis}]"\n' if vis else "")
        + f'\ttexture = "{icons.DIR}/{tex}_banner.dds"\n\t{fade}\n}}\n')

    def card(i, cw, ch, backs, inner, sel, tt, pw=tw, ph=th):
        return f"""widget = {{
	size = {{ {cw} {ch} }}
	background = {{
		using = default_header_bg
	}}
	widget = {{
		size = {{ {pw} {ph} }}
{_ind(backs, 2)}	}}
{_ind(inner, 1)}	widget = {{
		size = {{ 100% 100% }}
		alwaystransparent = yes
		background = {{
			using = simple_frame
		}}
	}}
	icon = {{
		visible = "[{sel}]"
		size = {{ 100% 100% }}
		using = highlighted_square_selection
	}}
	button_normal = {{
		size = {{ 100% 100% }}
		onclick = "{_sg(f'spec_sgui_exch_building_{i}')}"
		onclick = "[GetVariableSystem.Clear('{BGRID}')]"
		tooltip = "{tt}"
	}}
}}
"""
    name = lambda key: f"""textbox = {{
	parentanchor = bottom|hcenter
	position = {{ 0 -4 }}
	autoresize = yes
	max_width = {tw - 12}
	elide = right
	align = center|nobaseline
	fontsize_min = 12
	text = "{key}"
}}
"""
    is_b = lambda i: f"EqualTo_CFixedPoint({BUILDING}.GetValueWithDefault('(CFixedPoint)0'), {fx(i)})"
    cells = [card(i, tw, th + foot, back(f"backdrop_{i}"), name(f"SPEC_BUILDING_{i}"), is_b(i), f"SPEC_BUILDING_{i}")
             for i in range(1, len(BUILDINGS) + 1) if icons.has(f"backdrop_{i}")]
    rows = "".join(f"flowcontainer = {{\n\tspacing = {gap}\n{_ind(''.join(cells[r:r + 3]), 1)}}}\n"
                   for r in range(0, len(cells), 3))
    # ours: the painting at the left, its name, whose home it is and the house's lore beside it
    house_is = lambda k: f"EqualTo_CFixedPoint({HOUSE}.GetValueWithDefault('(CFixedPoint)0'), {fx(N[k])})"
    tx = w - ow - 22
    words = f"""flowcontainer = {{
	position = {{ {ow + 6} 0 }}
	parentanchor = vcenter
	direction = vertical
	spacing = 3
	textbox = {{
		autoresize = yes
		max_width = {tx}
		elide = right
		align = left|nobaseline
		default_format = "#header"
		using = header_font
		using = fontsize_xl
		fontsize_min = 14
		text = "SPEC_BUILDING_OWN"
	}}
	textbox = {{
		autoresize = yes
		max_width = {tx}
		elide = right
		align = left|nobaseline
		text = "SPEC_BUILDING_OWN_OF"
	}}
	textbox = {{
		autoresize = yes
		max_width = {tx}
		multiline = yes
		align = left|nobaseline
		using = fontsize_small
		text = "SPEC_HOUSE_LORE"
	}}
}}
"""
    ours = card(0, w, oh, "".join(back(f"hall_{k}", house_is(k), side) for k in _halls()), words,
                f"Not({BUILDING}.IsSet)", "SPEC_BUILDING_OWN", ow, oh)
    return f"""flowcontainer = {{
	visible = "[GetVariableSystem.Exists('{BGRID}')]"
	direction = vertical
	parentanchor = hcenter
	spacing = {gap}
	flowcontainer = {{
		visible = "[{_own_hall()}]"
{_ind(ours, 2)}	}}
{_ind(rows, 1)}}}
"""


def _preview():
    """The Identity tab's preview: the Overview's own banner (owner 2026-12-03: the old portrait card "looks weird"
    with the painting cut off halfway and the emblem across the seam), so what we pick is what the tab shows."""
    import centres as exch
    return hero(exch.W, edit=False, stats=False)


def _option(title, inner, tt=""):
    """A titled cell under the preview, as vanilla's customization_option, for what has no arrows."""
    tip = f'\ttooltip = "{tt}"\n' if tt else ""
    return f"""flowcontainer = {{
	direction = vertical
	spacing = 2
{tip}	textbox = {{
		parentanchor = hcenter
		autoresize = yes
		align = nobaseline
		default_format = "#title"
		text = "{title}"
	}}
{_ind(inner, 1)}}}
"""


def _options():
    """Under the preview, two by two: the emblem with arrows and the full grid, the seat (to the Seat tab), the charter held."""
    import centres as exch
    from market_tab import fx, v
    held = lambda n: f"EqualTo_CFixedPoint({v('spec_exch_known')}, {fx(n)})"
    none = f"LessThan_CFixedPoint({v('spec_exch_known')}, {fx(0.5)})"
    names = "".join(f'\ttextbox = {{\n\t\tvisible = "[{vis}]"\n\t\tparentanchor = center\n\t\tautoresize = yes\n\t\talign = nobaseline\n'
                    f'\t\ttext = "{key}"\n\t}}\n'
                    for vis, key in [(held(n), f"SPEC_EXCH_CARD_H_{n}") for n, _ in exch.CARDS] + [(none, "SPEC_CHARTER_NONE")])
    charter = (_option("SPEC_DESIGN_CHARTER", f"widget = {{\n\tparentanchor = hcenter\n\tsize = {{ 230 40 }}\n\tbackground = {{\n"
                                              f"\t\tusing = entry_bg\n\t}}\n{names}}}\n", "SPEC_DESIGN_CHARTER_TT")
               if exch.NAMES_ON else "")
    seat = _option("SPEC_DESIGN_SEAT_H", f"""button = {{
	parentanchor = hcenter
	size = {{ 230 40 }}
	using = default_button
	align = center|nobaseline
	text = "SPEC_DESIGN_SEAT_BTN"
	tooltip = "SPEC_SEAT_CHANGE_TT"
	onclick = "[GetVariableSystem.Set('{TAB}', 'seat')]"
}}
""") if exch.MOVE_ON else ""
    # under the preview, two by two (owner 2026-12-03): what the banner paints (emblem, building), then where it sits
    # and what it trades
    def arrows(name, prev, nxt, menu, menu_tt, now, tt=""):
        tip = f'\ttooltip = "{tt}"\n' if tt else ""
        return f"""customization_option = {{
	parentanchor = center
{tip}	blockoverride "option_name" {{
		text = "{name}"
	}}
	blockoverride "option_previous_item_onclick" {{
		onclick = "{prev}"
	}}
	blockoverride "option_next_item_onclick" {{
		onclick = "{nxt}"
	}}
	blockoverride "option_right_click_menu_onclick" {{
		onclick = "{menu}"
		tooltip = "{menu_tt}"
	}}
	blockoverride "option_selected_item_name" {{
		text = "{now}"
	}}
}}
"""
    emblem_opt = arrows("SPEC_DESIGN_EMBLEM", _sg('spec_sgui_exch_emblem_prev'), _sg('spec_sgui_exch_emblem_next'),
                        f"[GetVariableSystem.Toggle('{GRID}')]", "SPEC_DESIGN_EMBLEM_TT", "SPEC_DESIGN_EMBLEM_ALL")
    building_opt = arrows("SPEC_DESIGN_BUILDING", _sg('spec_sgui_exch_building_prev'),
                          _sg('spec_sgui_exch_building_next'), f"[GetVariableSystem.Toggle('{BGRID}')]",
                          "SPEC_DESIGN_BUILDING_ALL_TT", "SPEC_DESIGN_BUILDING_NOW", "SPEC_DESIGN_BUILDING_TT")
    cell = lambda inner: f"""widget = {{
	size = {{ {PW // 2} 84 }}
	flowcontainer = {{
		parentanchor = center
{_ind(inner, 2)}	}}
}}
""" if inner else ""
    row = lambda *xs: f"""flowcontainer = {{
	parentanchor = hcenter
{_ind("".join(cell(x) for x in xs), 1)}}}
"""
    return row(emblem_opt, building_opt) + (row(seat, charter) if seat or charter else "")


def _seat_card(current, ctx="[Scope.GetState]", vis=""):
    """A city the Exchange could sit in (owner 2026-12-03: the old layout's "padding / layout of everything ... is bad"):
    the market capital mark in a fixed left slot, the city over its state with the map zoom beside them (owner 2026-12-03: at the right it
    "is clipping over the gdp"), its figures under them, and the move at the right. Our seat stands out with the score strip's gold fade."""
    from market_tab import BTN_W, BTN_H
    call = lambda what: (f"GetScriptedGui('spec_sgui_exch_move').{what}(GuiScope.SetRoot(GetPlayer.MakeScope)"
                         f".AddScope('target', State.MakeScope).End)")
    stat = lambda tex, val, tt: f"""flowcontainer = {{
	spacing = 4
	tooltip = "{tt}"
	icon = {{
		size = {{ 24 24 }}
		parentanchor = vcenter
		texture = "{ICON}{tex}.dds"
	}}
	textbox = {{
		autoresize = yes
		parentanchor = vcenter
		align = nobaseline
		raw_text = "{val}"
	}}
}}
"""
    stats = (stat("building_icons/building_financial_district", "#v [State.MakeScope.ScriptValue('spec_seat_fd')|0]#!", "SPEC_SEAT_FD_TT")
             + stat("generic_icons/population", "#v [State.GetPopulationSize|K]#!", "SPEC_SEAT_POP_TT")
             + stat("state_status_icons/state_infrastructure", "#v [State.GetInfrastructure|0]#!", "SPEC_SEAT_INFRA_TT")
             + stat("generic_icons/gdp", "#v @money![State.GetGDPContribution|K]#!", "SPEC_SEAT_GDP_TT"))
    act = (f"""widget = {{
	size = {{ {BTN_W} {BTN_H} }}
	parentanchor = vcenter
	background = {{
		using = entry_bg
	}}
	textbox = {{
		size = {{ 100% 100% }}
		align = center|nobaseline
		text = "SPEC_SEAT_HERE"
	}}
}}
""" if current else f"""button = {{
	size = {{ {BTN_W} {BTN_H} }}
	parentanchor = vcenter
	using = default_button
	align = center|nobaseline
	enabled = "[{call('IsValid')}]"
	onclick = "[{call('Execute')}]"
	text = "SPEC_SEAT_MOVE"
	tooltip = "SPEC_SEAT_MOVE_TT"
}}
""")
    back = ("""	background = {
		using = fade_right_simple
	}
	background = {
		using = fade_right_colored
		color = { 0.80 0.62 0.28 0.45 }
	}
""" if current else """	background = {
		using = entry_bg_simple
	}
""")
    return f"""widget = {{
{chr(9) + 'visible = "[' + vis + ']"' + chr(10) if vis else ""}	size = {{ {SEAT_W} 76 }}
	parentanchor = hcenter
	datacontext = "{ctx}"
{back}	icon = {{
		visible = "[State.IsMarketCapital]"
		position = {{ 14 0 }}
		size = {{ 40 40 }}
		parentanchor = vcenter
		texture = "{ICON}state_status_icons/state_market_capital_icon.dds"
		tooltip = "SPEC_SEAT_MC_TT"
	}}
	flowcontainer = {{
		position = {{ 66 10 }}
		spacing = 8
		textbox = {{
			autoresize = yes
			align = nobaseline
			using = fontsize_large
			default_format = "#header"
			text = "[State.GetCityHubName]"
		}}
		textbox = {{
			parentanchor = bottom
			autoresize = yes
			align = nobaseline
			default_format = "#weak"
			text = "SPEC_SEAT_STATE"
		}}
		button_icon_zoom = {{
			size = {{ 24 24 }}
			parentanchor = vcenter
			onclick = "[State.ZoomToCapital]"
			tooltip = "SPEC_SEAT_ZOOM_TT"
		}}
	}}
	flowcontainer = {{
		position = {{ 66 -10 }}
		parentanchor = bottom|left
		spacing = 14
{_ind(stats, 2)}	}}
	flowcontainer = {{
		position = {{ -14 0 }}
		parentanchor = right|vcenter
		spacing = 8
{_ind(act, 2)}	}}
}}
"""


SEAT_W = PW - 24  # the Seat tab's cards, clear of the list's scrollbar


def _seat_tab():
    """The Seat tab: a short intro, our seat under its header, then every other state with a Financial District under
    its own, most levels first, in a list that grows to its cards and scrolls past five."""
    from market_tab import vhead
    cands = "GetPlayer.MakeScope.GetList('spec_exch_cands')"
    seat = "GetPlayer.MakeScope.Var('spec_exch_seat')"
    # before its first month an Exchange has no seat stored: its capital stands for it, as its name does
    here = (_seat_card(True, f"[{seat}.GetState]", f"{seat}.IsSet")
            + _seat_card(True, "[GetPlayer.GetCapital]", f"Not({seat}.IsSet)"))
    return f"""textbox = {{
	parentanchor = hcenter
	max_width = {SEAT_W - 20}
	autoresize = yes
	align = hcenter|nobaseline
	multiline = yes
	text = "SPEC_SEAT_INTRO"
}}
{vhead("SPEC_SEAT_H_NOW")}{here}{vhead("SPEC_SEAT_H_MOVE")}scrollarea = {{
	visible = "[Not(IsDataModelEmpty({cands}))]"
	parentanchor = hcenter
	minimumsize = {{ {PW} -1 }}
	maximumsize = {{ {PW} 412 }}
	autoresizescrollarea = yes
	scrollbarpolicy_horizontal = always_off
	scrollbar_vertical = {{
		using = vertical_scrollbar
	}}
	scrollwidget = {{
		flowcontainer = {{
			direction = vertical
			spacing = 6
			minimumsize = {{ {PW} -1 }}
			datamodel = "[{cands}]"
			item = {{
{_ind(_seat_card(False), 4)}			}}
		}}
	}}
}}
empty_state = {{
	blockoverride "visible" {{
		visible = "[IsDataModelEmpty({cands})]"
	}}
	blockoverride "text" {{
		text = "SPEC_SEAT_EMPTY"
	}}
}}
"""


def popup_type():
    """'Our Exchange', vanilla's power bloc customization popup for the Exchange (power_bloc_formation_panel.gui:823),
    over the screen while GetVariableSystem has DESIGN (the banner's pencil, the seat line): Identity (name, emblem,
    building, with a preview) and Seat (the market capital browser). Shown by generate.information_panel_bar."""
    import centres as exch
    close = (f"[GetVariableSystem.Clear('{NGRID}')]\"\n\t\t\tonclick = \"[GetVariableSystem.Clear('{DESIGN}')]\"\n\t\t\tonclick = \"[GetVariableSystem.Clear('{GRID}')]"
             f"\"\n\t\t\tonclick = \"[GetVariableSystem.Clear('{BGRID}')]")
    ident = (f"""flowcontainer = {{
	visible = "[Not({SEAT_TAB})]"
	direction = vertical
	parentanchor = hcenter
	spacing = 20
{_ind(_name_row(PW), 1)}	flowcontainer = {{
		visible = "[Not(Or(Or(GetVariableSystem.Exists('{GRID}'), GetVariableSystem.Exists('{BGRID}')), GetVariableSystem.Exists('{NGRID}')))]"
		parentanchor = hcenter
		direction = vertical
		spacing = 10
{_ind(_preview() + _options(), 2)}	}}
{_ind(_ngrid(PW), 1)}
	scrollarea = {{
		visible = "[GetVariableSystem.Exists('{GRID}')]"
		size = {{ {PW} 410 }}
		scrollbarpolicy_horizontal = always_off
		scrollbar_vertical = {{
			using = vertical_scrollbar
		}}
		scrollwidget = {{
{_ind(_grid(PW), 3)}		}}
	}}
{_ind(_bgrid(exch.W), 1)}}}
""")
    seat = (f"""flowcontainer = {{
	visible = "[{SEAT_TAB}]"
	direction = vertical
	parentanchor = hcenter
	spacing = 12
{_ind(_seat_tab(), 1)}}}
""") if exch.MOVE_ON else ""
    return f"""type spec_exch_popup = default_popup {{
	datacontext = "[GetPlayer]"
	blockoverride "window_header_name" {{
		text = "SPEC_DESIGN_TITLE"
	}}
	blockoverride "header_close_button_visibility" {{
		visible = yes
	}}
	blockoverride "header_close_button" {{
		visible = yes
		onclick = "{close}"
	}}
	blockoverride "content" {{
		flowcontainer = {{
			direction = vertical
			resizeparent = yes
			minimumsize = {{ {PW + 28} 300 }}
			margin_top = 90
			margin_bottom = 30
			margin_left = 14
			margin_right = 14
			spacing = 20
{_ind((_tabs() if exch.MOVE_ON else "") + ident + seat, 3)}		}}
	}}
}}
"""


VIEWING = "spec_exch_viewing"  # GetVariableSystem: another Exchange's view is open (view_popup_type)
VIEWED = "GetPlayer.MakeScope.Var('spec_exch_view').GetCountry"  # the Exchange viewed (centres.row's click)


def view_popup_type():
    """Another Exchange, read-only (owner 2026-12-03: "when you click on an exchange in the exchanges tab of another
    country it actually opens up their exchange to look at"): its banner, score and Trust, the Overview's own pieces
    read for the clicked Country, then a way to that country's panel."""
    import centres as exch
    swap = (("GetPlayer", "Country"), ('"SPEC_FOUND_NAME_NOW"', '"SPEC_EXCH_NAME"'),
            ('"SPEC_HERO_SEAT_ZOOM_TT"', '"SPEC_VIEW_ZOOM_TT"'), ('"SPEC_HERO_SEAT"', '"SPEC_VIEW_SEAT"'),
            ('"SPEC_HOUSE_LORE"', '"SPEC_VIEW_LORE"'), ('"SPEC_HERO_EMBLEM_TT"', '"SPEC_VIEW_EMBLEM_TT"'))
    body = hero(exch.W, edit=False, ring=True)  # owner 2026-12-06: its Market Confidence ring, as our Overview shows ours
    for a, b in swap:
        body = body.replace(a, b)
    assert "GetPlayer" not in body
    return f"""type spec_exch_view_popup = default_popup {{
	datacontext = "[{VIEWED}]"
	blockoverride "window_header_name" {{
		text = "SPEC_EXCH_NAME"
	}}
	blockoverride "header_close_button_visibility" {{
		visible = yes
	}}
	blockoverride "header_close_button" {{
		visible = yes
		onclick = "[GetVariableSystem.Clear('{VIEWING}')]"
	}}
	blockoverride "content" {{
		flowcontainer = {{
			direction = vertical
			resizeparent = yes
			minimumsize = {{ {PW + 28} 300 }}
			margin_top = 90
			margin_bottom = 30
			margin_left = 14
			margin_right = 14
			spacing = 10
{_ind(body, 3)}			button = {{
				parentanchor = hcenter
				size = {{ 260 34 }}
				using = default_button
				align = center|nobaseline
				text = "SPEC_VIEW_COUNTRY"
				onclick = "[InformationPanelBar.OpenCountryPanel(Country.Self)]"
			}}
		}}
	}}
}}
"""


def known(w):
    """Overview, under the Exchange's plaque: what the house is known for, as one plaque: its charter at the head, then
    our Renown and the paths we hold over the races below (centres.race_head; owner 2026-12-05 "Races + Campaigns", the
    slots as power bloc principles and the mandate ring gone)."""
    import centres as exch
    rule = f"""icon = {{
	parentanchor = hcenter
	size = {{ {w - 80} 3 }}
	texture = "gfx/interface/backgrounds/divider_gold.dds"
	modify_texture = {{
		texture = "gfx/interface/masks/fade_horizontal_center.dds"
		spriteType = Corneredstretched
		spriteborder = {{ 0 0 }}
		blend_mode = alphamultiply
	}}
}}
"""
    parts = exch.charter_card() + rule + exch.race_head()
    from market_tab import block, vhead
    # no frame of its own (owner 2026-12-05: "I dont want that container. its creating bad looking space")
    return block(vhead("SPEC_H_KNOWN"), parts, gap=8)


def overview(w):
    """Overview tab, as vanilla's power bloc overview (D-009): the Exchange's banner with the five Halls down the painting's left edge (hero),
    Market Confidence's ring on it, the plaque of what it is known for (known), then the Paths to Renown."""
    import centres as exch
    from market_tab import block, header, vhead
    out = hero(HERO_W, full=True)  # owner 2026-12-05: no header, the whole panel's width
    if exch.NAMES_ON:
        out += known(w)
    elif exch.EARN:  # without the charters, the three cards of what the Exchange is earning a name for
        out += block(header("SPEC_H_KNOWN", "SPEC_H_KNOWN_RIGHT"), exch.known_block())
    # the seat is set in the "Our Exchange" popup's Seat tab (owner, 2026-12-02); the banner names it
    import founding
    if founding.ON:  # without an Exchange, the card that founds one (D-012)
        out = (f'flowcontainer = {{\n\tvisible = "[{founding.FOUNDED}]"\n\tdirection = vertical\n\tparentanchor = hcenter\n'
               f'{_ind(out, 1)}}}\n' + founding.card(w))
    # owner 2026-12-05: the Paths to Renown under the specialities that enter them ("the tracability between selecting
    # them on the overview screen and tracking them down on the trading floor screen isnt a great experience"); then
    # hidden until we found one ("the player cant interact with that stuff yet"), the founding card previews them
    if exch.NAMES_ON:
        races = block(vhead("SPEC_H_CONTEST"), exch.contest_block())
        out += (f'flowcontainer = {{\n\tvisible = "[{founding.FOUNDED}]"\n\tdirection = vertical\n\tparentanchor = hcenter\n'
                f'{_ind(races, 1)}}}\n' if founding.ON else races)
    # closing it is the page's last word, as leaving a power bloc is at the foot of its panel (owner 2026-12-05: not
    # "in the customization panel")
    # owner 2026-12-05: the Confidence chart is gone, its ring stands on the banner (hero); then "Our Markets" went too
    # ("kind of useless"), the tab bar opens each tab
    return out  # closing it is in the window's foot (founding.footer), as the power bloc panel's Leave


def floor(w):
    """Trading Floor tab: the Board; the companies follow (company_section). The Paths to Renown moved to the Overview."""
    import founding
    out = board(w) if QUOTE_ON else ""
    if out and founding.ON:  # no Board without an Exchange
        out = f'flowcontainer = {{\n\tvisible = "[{founding.FOUNDED}]"\n\tdirection = vertical\n\tparentanchor = hcenter\n{_ind(out, 1)}}}\n'
    return out


def overview_loc():
    """The Overview tab's name (the banner's Market Confidence figure, SPEC_HERO_CONF, is market_tab's)."""
    return (' SPEC_FIN_TAB_OVERVIEW: "Overview"\n'
            ' SPEC_FIN_TAB_OVERVIEW_TT: "Our [concept_spec_exchange], its specialities and the Paths to Renown"\n')


def found_loc():
    out = "".join(f' SPEC_EXCH_PRE_{s}: "{pre}"\n SPEC_EXCH_POST_{s}: "{post}"\n' for s, (pre, _, post, _) in enumerate(STYLES, 2))
    E_ = "[concept_spec_exchange]"
    return out + (' SPEC_DESIGN_TITLE: "Our Exchange"\n'
                  ' SPEC_FOUND_NAME_NOW: "$SPEC_EXCH_NAME_ME$"\n'
                  # the seat line names the Hall the Exchange trades in (hall.track shows all five down the painting's left edge)
                  f' SPEC_HERO_SEAT: "{hall.seat_name("GetPlayer.MakeScope") if hall.ON else "Seated"} in #v $SPEC_EXCH_CITY_ME$#!"\n'
                  # view_popup_type: the same lines for the Exchange viewed
                  f' SPEC_VIEW_SEAT: "{hall.seat_name("Country.MakeScope") if hall.ON else "Seated"} in #v $SPEC_EXCH_CITY$#!"\n'
                  ' SPEC_VIEW_ZOOM_TT: "#header $SPEC_EXCH_CITY$#!\\n$TOOLTIP_DELIMITER$\\nThe seat of the $SPEC_EXCH_NAME$.\\n\\n'
                  '#weak Click to show it on the map#!"\n'
                  ' SPEC_VIEW_LORE: "#lore [Country.GetCustom(\'spec_exch_lore\')]#!"\n'
                  ' SPEC_VIEW_EMBLEM_TT: "The emblem of the $SPEC_EXCH_NAME$"\n'
                  ' SPEC_VIEW_COUNTRY: "Open [Country.GetNameNoFlag]"\n'
                  # no State in it: the tooltip is read before the button's state context is set (error.log 2026-12-03)
                  f' SPEC_HERO_SEAT_ZOOM_TT: "#header $SPEC_EXCH_CITY_ME$#!\\n$TOOLTIP_DELIMITER$\\nThe seat of our {E_}'
                  f"[AddLocalizationIf({__import__('centres').MC_GUI}, 'SPEC_HERO_SEAT_MC')].\\n\\n"
                  '#weak Click to show it on the map#!"\n'
                  ' SPEC_HERO_SEAT_MC: ". It is also our [concept_market_capital], and moving one moves the other with it"\n'
                  f' SPEC_HERO_EMBLEM_TT: "The emblem of the $SPEC_EXCH_NAME_ME$. Choose another when shaping our {E_}."\n'
                  ' SPEC_DESIGN_NAME_TT: "The name our [concept_spec_exchange] trades under\\n\\n#instruction Click to choose another#!"\n'
                  ' SPEC_DESIGN_NAME_H: "Name"\n'
                  ' SPEC_DESIGN_BUILDING: "Building"\n'
                  ' SPEC_DESIGN_BUILDING_TT: "The building painted on our Exchange\'s banner"\n'
                  f' SPEC_DESIGN_BUILDING_NOW: "{_building_now()}"\n'
                  + "".join(f' SPEC_BUILDING_{i}: "{n}"\n' for i, n in enumerate(BUILDINGS, 1))
                  + "".join(f' SPEC_HALL_{k}: "{n}"\n' for k, n in HALLS.items())
                  + ' SPEC_HALL_NONE: "Counting House"\n'
                  ' SPEC_BUILDING_OWN: "[GetPlayer.GetCustom(\'spec_exch_hall\')]"\n'
                  ' SPEC_BUILDING_OWN_OF: "The home of the $SPEC_EXCH_OWN_ME$"\n'
                  ' SPEC_DESIGN_BUILDING_ALL_TT: "Show every building we could paint on our banner"\n'
                  +
                  ' SPEC_DESIGN_NAME_HINT: "#weak Choose a name from the list, or roll the die for one that suits us#!"\n'
                  + _ngrid_loc() +
                  ' SPEC_DESIGN_RANDOM_TT: "Pick a name at random"\n'
                  ' SPEC_DESIGN_EMBLEM: "Emblem"\n'
                  ' SPEC_DESIGN_OWN_TT: "The emblem of the $SPEC_EXCH_OWN_ME$"\n'
                  ' SPEC_DESIGN_G_OWN: "$SPEC_EXCH_OWN_ME$"\n'
                  ' SPEC_DESIGN_G_HOUSES: "The Great Exchanges"\n'
                  ' SPEC_DESIGN_G_NATIONS: "Nations"\n'
                  ' SPEC_DESIGN_G_SYMBOLS: "Symbols of Trade"\n'
                  f'{_fin_head()}'
                  f' SPEC_DESIGN_OPEN_TT: "Choose our {E_}\'s name, emblem, building and seat."\n'
                  ' SPEC_DESIGN_TAB_ID: "Identity"\n'
                  f' SPEC_DESIGN_TAB_ID_TT: "The name, emblem and building of our {E_}"\n'
                  ' SPEC_DESIGN_TAB_SEAT: "Seat"\n'
                  f' SPEC_DESIGN_TAB_SEAT_TT: "The city our {E_} sits in"\n'
                  ' SPEC_DESIGN_EMBLEM_TT: "Show every emblem our Exchange could take"\n'
                  ' SPEC_DESIGN_EMBLEM_ALL: "All Emblems"\n'
                  ' SPEC_DESIGN_SEAT_H: "Seat"\n'
                  ' SPEC_DESIGN_SEAT_BTN: "$SPEC_EXCH_CITY_ME$"\n'
                  ' SPEC_DESIGN_CHARTER: "Charter"\n'
                  f' SPEC_DESIGN_CHARTER_TT: "Our {E_}\'s charter is granted or changed on the $SPEC_FIN_TAB_OVERVIEW$ tab."\n'
                  ' SPEC_MAP_EXCH_TT: "#header $SPEC_EXCH_NAME$#!\\n[Country.GetNameNoFlag] trades here, in [State.GetName]."\n')


def row_icon(x, size):
    """A ranked row's emblem (the row's Country)."""
    return emblem("Country", size, x, "SPEC_EXCH_NAME")


# D-011 (owner 2026-12-03, "Yes, copy it"): every Exchange's emblem and name over its seat on the speculation map (the
# journal entry map mode), as vanilla's power bloc leaders. The engine draws only markers named in gui/map_markers.gui
# and listed by a map mode, and neither file can be patched in part, so both ship as patched copies of vanilla's:
# recheck them after every game update. The seat state carries var:spec_exch_here (month) for the marker to read.
MAP_MODE = "mm_journal_entry_map_data"
ON_MAP = f"IsMapModeSelected('{MAP_MODE}')"
HERE = "State.MakeScope.Var('spec_exch_here')"


def map_modes(txt):
    """Vanilla's map_modes.txt, the journal entry mode drawing city_marker and country_diplomacy_marker (state_effect_marker drew
    nothing there, 2026-12-03: the engine makes those only for states with an effect) and the countries' names (owner
    2026-12-05, "we can add country names back to the map too"; vanilla's mode has none)."""
    i = txt.index(f"\n{MAP_MODE} = {{")
    end = txt.index("\n}", i)
    block = txt[i:end]
    assert block.count("map_markers = {}") == 1 and block.count("map_names = none") == 1, \
        "vanilla's journal entry map mode changed: recheck D-011"
    block = block.replace("map_markers = {}", "map_markers = { city_marker country_diplomacy_marker }").replace(
        "map_names = none", "map_names = countries")
    return txt[:i] + block + txt[end:]


MAP_RING = 80  # the marker's gold ring, a little over vanilla's near power bloc emblem (75)


def _map_click(own):
    """A marker's onclicks, as a power bloc's opens its panel (owner 2026-12-05: "when you click one it opens the
    exchange view of that exchange"): the Finance window, on the Overview for ours, else with that Exchange's view
    (centres.VIEW_CLICK) over whatever tab it shows. No panel is closed or opened, so the journal entry panel this map
    mode follows stays, and 'journal_map' keeps the window beside it (market_tab.navigation_guard)."""
    import centres
    import market_tab as mt
    steps = [f"GetVariableSystem.Clear('{v}')" for v in (mt.PICK, mt.DESIGN, mt.CHARTER, "spec_finance_next")]
    steps += ([f"GetVariableSystem.Clear('{mt.VIEWING}')", f"GetVariableSystem.Set('{mt.FIN_TAB}', 'overview')"] if own else [])
    steps.append(f"GetVariableSystem.Set('{mt.FIN}', 'journal_map')")
    return "".join(f'onclick = "[{s}]"\n' for s in steps) + ("" if own else f'onclick = "{centres.VIEW_CLICK}"\n')


def _map_exchange(ctx, vis, have=f"{HERE}.IsSet", owner=f"{HERE}.GetCountry"):
    """Our marker: the Exchange seated in the state ctx (have, owner: whether it holds one and whose; a country
    marker passes no owner, being its own: Country.Self errs every frame there), its emblem in the hero's gold ring
    (owner 2026-12-05: "we should add that circle behind those exchange icons"), a click opening it (_map_click), and
    its name unless zoomed far out."""
    # SPEC_MAP_EXCH_TT reads both Country and State. City markers supply the
    # state and look up its exchange owner. Country markers need the reverse.
    context = owner or "Country.MakeScope.Var('spec_exch_seat').GetState"
    click = "".join(f"""button = {{
	visible = "[{'Country.IsLocalPlayer' if own else 'Not(Country.IsLocalPlayer)'}]"
	size = {{ 100% 100% }}
	tooltip = "SPEC_MAP_EXCH_TT"
{_ind(_map_click(own), 1)}}}
""" for own in (True, False))
    return f"""
	widget = {{
		datacontext = "[{ctx}]"
		visible = "[And({ON_MAP}, And({vis}, {have}))]"
		size = {{ 240 {MAP_RING + 36} }}
		parentanchor = bottom|hcenter

		flowcontainer = {{
			datacontext = "[{context}]"
			direction = vertical
			parentanchor = hcenter
			ignoreinvisible = yes

			widget = {{
				size = {{ {MAP_RING} {MAP_RING} }}
				parentanchor = hcenter
				icon = {{
					size = {{ 100% 100% }}
					texture = "gfx/interface/backgrounds/round_frame_dec.dds"
				}}
{_ind(emblem("Country", in_ring(MAP_RING), 0, "", "center") + click, 4)}			}}

			textbox = {{
				visible = "[Not(IsZoomLevelFar)]"
				text = "SPEC_EXCH_NAME"
				tooltip = "SPEC_MAP_EXCH_TT"
				parentanchor = hcenter
				autoresize = yes
				max_width = 240
				elide = right
				align = nobaseline
				margin = {{ 8 2 }}
				using = fontsize_large
				background = {{
					using = dark_area
				}}
			}}
		}}
	}}"""


COUNTRY_EXCH = "Country.MakeScope.Var('spec_exch_seat').IsSet"


def map_markers(gui):
    """Vanilla's map_markers.gui carrying the Exchanges on our map; vanilla's own city names and diplomacy marks stay off
    it. The engine makes city markers only close in (owner 2026-12-03: "you just have to zoom in close.. we need to make
    it so they show when zoomed out"), so further out each country's diplomacy marker draws its Exchange (market_marker
    drew nothing there: the engine makes those for the goods map modes, seen 2026-12-05). Past the far zoom line (00_interfaces
    MAP_MARKER_ZOOM_THRESHHOLD_FAR, 900) the engine makes none of these, nor budget, goods or construction markers:
    only power bloc leaders' (probe 2026-12-05, another layer made no difference). ponytail: further out an Exchange
    shows where its country's marker stands, not over its seat; a marker on the seat would need a state marker the
    engine makes for every state."""
    import re
    for name, ctx, vis, have, owner in (
            # the engine makes a city marker for each of a state's hubs (city, port, farm, mine, wood), every one
            # reading the same state: only the city hub's carries the Exchange (owner 2026-12-06: four Frankfurt Börses)
            ("city_marker", "CityMarker.GetState",
             "And(IsZoomLevelNear, EqualTo_string(CityMarker.GetCityName, CityMarker.GetState.GetCityHubName))",
             f"{HERE}.IsSet", f"{HERE}.GetCountry"),
            ("country_diplomacy_marker", "CountryMarker.GetCountry", "Not(IsZoomLevelNear)", COUNTRY_EXCH, None)):
        a = f'\tname = "{name}"\n'
        assert gui.count(a) == 1, f"vanilla's {name} changed: recheck D-011"
        i = gui.index(a)
        end = gui.index("\n}\n", i)
        block = gui[i:end]
        # vanilla's own children off our map: their visible conditions (two tabs in), and any child without one
        block = re.sub(r'^\t\tvisible = "\[(.*)\]"$', lambda m: f'\t\tvisible = "[And(Not({ON_MAP}), {m.group(1)})]"',
                       block, flags=re.M)
        assert block.count(f"And(Not({ON_MAP})") == {"city_marker": 2, "country_diplomacy_marker": 1}[name], \
            f"vanilla's {name} changed: recheck D-011"
        gui = gui[:i] + block + _map_exchange(ctx, vis, have, owner) + gui[end:]
    return gui


if __name__ == "__main__":
    assert len(set(KEYS)) == len(KEYS) and len({h[1] for h in HOUSES}) == len(HOUSES)
    assert all(len(h[4]) == 2 for h in HOUSES)
    assert "state_region = s:STATE_HOME_COUNTIES" in month("\t") and "multiply = 1.15" in tail("shore")
    for s in (board(540), overview(540), hero(540, edit=False), known(540)):
        assert s.count("{") == s.count("}") and s.count('"') % 2 == 0, s[:200]
    assert overview(540).count("cohesion_bar.dds") == 2 and "spec_sgui_hall_raise" not in hero(540, edit=False)
    assert "powerbloc_progressbar_frame" not in known(540) and "SPEC_PATHS_HELD" in known(540) and hero(540).count("hallicon_") == 25
    m = _map_exchange("CountryMarker.GetCountry", "Not(IsZoomLevelNear)", COUNTRY_EXCH, None)
    assert m.count("{") == m.count("}") and m.count('"') % 2 == 0 and "Country.Self" not in m
    assert m.count("spec_sgui_exch_view") == 1 and m.count("'spec_finance', 'journal_map'") == 2 and "ClosePanel" not in m
    print(len(HOUSES), "houses ok")
