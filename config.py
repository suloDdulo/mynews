# ---------------------------------------------------------------
#  YOUR NEWS SETTINGS  -  this is the only file you need to edit.
# ---------------------------------------------------------------
# Source types:
#   {"type": "gnews",   "q": "search words", "lang": "tr" or "en"}   Google News search
#   {"type": "youtube", "handle": "@SomeChannel"}                    YouTube channel
#   {"type": "youtube", "channel_id": "UC...", "name": "Label"}      (if the handle doesn't work)
#   {"type": "rss",     "url": "https://.../feed", "name": "Label"} any website / blog / Substack
#                       optional: "keywords": ["word1", "word2"]     keep only items containing one
# In gnews searches you can use:  OR   "exact phrase"   site:example.com
#
# Each topic can have:
#   "subcategories": tabs inside the topic. A story goes into the tab whose keywords it matches most
#                    (matched against the headline and summary). A keyword matches the START of a word,
#                    so "polit" catches politics/political. Put = in front for a whole word only: "=ai".
#                    Anything that matches nothing goes into "Other".
#   "exclude":       stories whose headline or summary contains any of these words are dropped.
#   "require":       if given, a story must contain at least one of these words (headline or summary) or it is dropped.
#   "max_items":     most stories shown per tab (default 30).
#   "fallback":      tab name for stories that match no keywords (default "Other").
#   "photo":         real background photos from Wikimedia Commons, tried in order: [("File name.jpg", "credit")].
#                    The site downloads the first one that works each time it builds.
#   "background":    your OWN picture for this topic, e.g. "backgrounds/cyprus.jpg" (upload it to the
#                    backgrounds folder). It wins over "photo". If nothing works, a drawn
#                    illustration (backgrounds/<id>.svg) is used.
# ---------------------------------------------------------------

SITE_TITLE = "My News"

# Trending words: words used by at least this many different outlets in the last N hours.
TRENDING_FROM = ["big"]   # which topics feed the trending words (ids), e.g. ["big", "cyprus"]. [] = all topics
TRENDING_HOURS = 24
TRENDING_MIN_OUTLETS = 3

# Search: when you search a word on the left, stories with these RELATED words are shown too (marked "related").
# This is a simple word list, not AI. Add your own lines. Matching ignores capitals and accents.
RELATED = {
    "wildfire": ["wildfires", "bushfire", "forest fire", "orman yangını", "blaze"],
    "organic": ["organik", "pesticide-free", "chemical-free", "natural farming", "agroecology"],
    "pesticide": ["pestisit", "glyphosate", "herbicide", "chemical-free"],
    "climate": ["iklim", "global warming", "emissions", "carbon", "heatwave"],
    "coal": ["kömür", "power plant", "fossil fuel", "termik santral"],
    "solar": ["güneş enerjisi", "renewable", "photovoltaic"],
    "plastic": ["microplastic", "plastic-free", "polyester", "synthetic fibre"],
    "fenerbahce": ["fener", "kanarya", "sarı lacivert", "kadıköy"],
    "cyprus": ["kıbrıs", "kktc", "trnc", "girne", "kyrenia", "lefkoşa", "nicosia", "gazimağusa", "famagusta"],
    "kibris": ["cyprus", "kktc", "girne", "lefkoşa"],
    "socialism": ["sosyalizm", "marxism", "social democracy", "labour movement", "workers"],
    "film": ["movie", "sinema", "cinema", "trailer"],
    "game": ["oyun", "gaming", "playstation", "xbox", "nintendo"],
    "acton": ["ealing", "park royal", "old oak", "white city", "west london"],
    "inflation": ["enflasyon", "prices", "cost of living"],
}

# Background for the Saved page (same format as "photo" above).
SAVED_PHOTO = [("Long Room Interior, Trinity College Dublin, Ireland - Diliff.jpg", "Diliff, CC BY-SA 3.0")]

# Nothing older than this is ever shown in the feed (saved items are kept forever).
MAX_AGE_HOURS = 72   # 3 days

BIG_STORIES = {
    "id": "big",
    "name": "Big stories",
    "color": "#7A869A",
    "hours": 48,          # only look at the last 48 hours
    "min_sources": 2,     # a story needs at least 2 different outlets to count as "big"
    "max_items": 30,
    "photo": [("Earthlights dmsp.jpg", "NASA, public domain"),
              ("The Earth seen from Apollo 17.jpg", "NASA, public domain")],
    "sources": [
        {"type": "rss", "name": "BBC", "url": "https://feeds.bbci.co.uk/news/world/rss.xml"},
        {"type": "rss", "name": "Al Jazeera", "url": "https://www.aljazeera.com/xml/rss/all.xml"},
        {"type": "rss", "name": "DW", "url": "https://rss.dw.com/rdf/rss-en-all"},
        {"type": "rss", "name": "The Guardian", "url": "https://www.theguardian.com/world/rss"},
        {"type": "rss", "name": "NPR", "url": "https://feeds.npr.org/1004/rss.xml"},
        {"type": "rss", "name": "France 24", "url": "https://www.france24.com/en/rss"},
        {"type": "rss", "name": "Sky News", "url": "https://feeds.skynews.com/feeds/rss/world.xml"},
        {"type": "rss", "name": "CBS News", "url": "https://www.cbsnews.com/latest/rss/world"},
        {"type": "rss", "name": "ABC News", "url": "https://abcnews.go.com/abcnews/internationalheadlines"},
        {"type": "rss", "name": "Middle East Eye", "url": "https://www.middleeasteye.net/rss"},
        {"type": "rss", "name": "CNN", "url": "http://rss.cnn.com/rss/edition_world.rss"},
        {"type": "rss", "name": "New York Times", "url": "https://rss.nytimes.com/services/xml/rss/nyt/World.xml"},
        {"type": "rss", "name": "Washington Post", "url": "https://feeds.washingtonpost.com/rss/world"},
        {"type": "rss", "name": "The Independent", "url": "https://www.independent.co.uk/news/world/rss"},
        # UK, England and London (these feed the "UK & England" and "London" tabs)
        {"type": "rss", "name": "BBC UK", "url": "https://feeds.bbci.co.uk/news/uk/rss.xml"},
        {"type": "rss", "name": "BBC England", "url": "https://feeds.bbci.co.uk/news/england/rss.xml"},
        {"type": "rss", "name": "BBC London", "url": "https://feeds.bbci.co.uk/news/england/london/rss.xml"},
        {"type": "rss", "name": "Guardian UK", "url": "https://www.theguardian.com/uk-news/rss"},
        {"type": "rss", "name": "Sky News UK", "url": "https://feeds.skynews.com/feeds/rss/uk.xml"},
        {"type": "rss", "name": "Independent UK", "url": "https://www.independent.co.uk/news/uk/rss"},
        {"type": "rss", "name": "Evening Standard", "url": "https://www.standard.co.uk/rss"},
        {"type": "rss", "name": "MyLondon", "url": "https://www.mylondon.news/?service=rss"},
    ],
    "subcategories": [
        {"name": "Middle East", "keywords": [
            "iran", "israel", "gaza", "palestin", "hamas", "hezbollah", "lebanon", "syria", "yemen", "houthi",
            "iraq", "saudi", "qatar", "west bank", "tehran", "red sea", "gulf", "egypt", "jordan", "kurd",
            "turkey", "turkiye", "erdogan", "ankara", "istanbul", "emirat", "oman", "kuwait", "bahrain",
            "=idf", "netanyahu", "beirut", "damascus"]},
        {"name": "Ukraine & Russia", "keywords": [
            "ukrain", "russia", "putin", "kyiv", "kiev", "moscow", "zelensky", "kremlin", "donbas", "crimea"]},
        {"name": "US & Americas", "keywords": [
            "trump", "white house", "congress", "senate", "u.s.", "washington", "pentagon", "republican",
            "democrat", "supreme court", "federal reserve", "vance", "canada", "mexico", "brazil", "venezuela",
            "argentina", "cuba", "colombia", "latin america", "biden", "=ice", "fbi", "america", "new york",
            "california", "texas", "florida"]},
        {"name": "Europe", "keywords": [
            "europe", "european union", "=eu", "brussels", "macron", "france", "germany", "berlin", "italy",
            "spain", "poland", "nato", "paris", "greece", "hungary", "orban"]},
        {"name": "UK & England", "keywords": [
            "britain", "british", "=uk", "england", "scotland", "scottish", "wales", "welsh", "northern ireland",
            "starmer", "downing street", "westminster", "labour", "tory", "tories", "conservative party",
            "reform uk", "farage", "=nhs", "ofcom", "bank of england", "home office", "chancellor", "reeves",
            "king charles", "royal family", "buckingham palace", "manchester", "birmingham", "liverpool", "leeds",
            "glasgow", "edinburgh", "cardiff", "belfast", "bristol"]},
        {"name": "London", "keywords": [
            "london", "sadiq khan", "tfl", "=tube", "met police", "metropolitan police", "thames", "heathrow",
            "wembley", "canary wharf", "camden", "hackney", "brixton", "croydon", "ealing", "acton", "southwark",
            "lambeth", "hammersmith", "islington", "tower hamlets", "newham", "lewisham", "greenwich",
            "kensington", "elizabeth line", "central line", "oyster"]},
        {"name": "Asia & Africa", "keywords": [
            "china", "beijing", "taiwan", "india", "pakistan", "japan", "korea", "myanmar", "afghan", "taliban",
            "indonesia", "philippines", "australia", "vietnam", "thailand", "bangladesh", "hong kong", "modi",
            "=xi", "sudan", "ethiopia", "nigeria", "congo", "somalia", "kenya", "south africa", "sahel", "mali",
            "libya", "africa", "asia", "uganda", "ghana", "morocco", "algeria", "tunisia"]},
        {"name": "Economy", "keywords": [
            "economy", "economic", "inflation", "market", "stock", "oil price", "tariff", "trade", "bank",
            "interest rate", "recession", "gdp", "crypto", "bitcoin", "wall street", "dollar", "=euro", "jobs",
            "unemployment", "budget", "debt", "currency", "business", "earnings", "merger"]},
        {"name": "Science & tech", "keywords": [
            "=ai", "artificial intelligence", "nasa", "space", "rocket", "satellite", "tech", "cyber", "hack",
            "science", "scientist", "research", "vaccine", "outbreak", "virus", "disease", "medical", "spacex",
            "openai", "google", "apple", "microsoft", "=meta", "amazon", "chip", "robot", "quantum", "climate"]},
    ],
}

TOPICS = [
    {
        "id": "local",
        "name": "Local news",
        "color": "#E2693A",
        "fallback": "London",
        "photo": [("London Eye Twilight April 2006.jpg", "Diliff, CC BY 2.5")],
        "sources": [
            {"type": "gnews", "q": "\"North Acton\" OR \"Park Royal\" OR \"Old Oak Common\" OR \"East Acton\" OR \"Acton London\"", "lang": "en"},
            {"type": "gnews", "q": "Ealing OR \"West London\" OR Hammersmith OR \"White City\"", "lang": "en"},
            {"type": "gnews", "q": "TfL OR \"Central line\" OR \"Elizabeth line\"", "lang": "en"},
            {"type": "rss", "name": "BBC London", "url": "https://feeds.bbci.co.uk/news/england/london/rss.xml"},
            {"type": "rss", "name": "Evening Standard", "url": "https://www.standard.co.uk/rss"},
            {"type": "rss", "name": "MyLondon", "url": "https://www.mylondon.news/?service=rss"},
            {"type": "rss", "name": "Guardian London", "url": "https://www.theguardian.com/uk/london/rss"},
        ],
        "subcategories": [
            {"name": "North Acton & Ealing", "keywords": [
                "north acton", "acton", "ealing", "park royal", "old oak", "white city", "hanger lane",
                "west acton", "perivale", "greenford", "hammersmith", "shepherd's bush", "west london"]},
            {"name": "Transport", "keywords": [
                "tfl", "=tube", "central line", "elizabeth line", "northern line", "piccadilly line", "=bus",
                "railway", "train", "station", "strike", "road closure", "roadworks", "traffic", "ulez",
                "congestion", "heathrow", "cycle"]},
            {"name": "Crime & safety", "keywords": [
                "police", "crime", "stabbing", "arrest", "murder", "knife", "burglary", "robbery", "court",
                "charged", "jailed", "fire brigade", "safety"]},
            {"name": "Housing & council", "keywords": [
                "housing", "rent", "council", "planning", "development", "affordable homes", "regeneration",
                "residents", "landlord", "tenants", "sadiq khan", "mayor"]},
            {"name": "London", "keywords": ["london", "capital", "greater london", "borough"]},
        ],
    },
    {
        "id": "fener",
        "name": "Fenerbahçe",
        "color": "#E0A800",
        "photo": [("Sukrusaracoglu.jpg", "Wikimedia Commons")],
        "sources": [
            # Football and club-politics searches only. The "-word" parts tell Google News to leave those out.
            {"type": "gnews", "lang": "tr", "q": "Fenerbahçe (futbol OR \"Süper Lig\" OR transfer OR \"teknik direktör\" OR TFF OR başkan OR seçim OR derbi OR \"genel kurul\" OR kadro) -basketbol -voleybol -Beko -Euroleague -Sultanlar -Opet -kadın"},
            {"type": "gnews", "lang": "en", "q": "Fenerbahçe (football OR \"Super Lig\" OR transfer OR manager OR coach OR president OR election OR derby) -basketball -volleyball -Beko -Euroleague -women"},
            {"type": "youtube", "channel_id": "UCgqlho3-8a6FmDqQm7Q6gJw", "name": "Fenerbahçe SK (YouTube)"},
            # News ABOUT Yağız Sabuncuoğlu (his own posts are on X, which can't be read for free).
            {"type": "gnews", "lang": "tr", "q": "\"Yağız Sabuncuoğlu\" Fenerbahçe (transfer OR futbol OR başkan OR kadro OR \"teknik direktör\") -basketbol"},
            {"type": "rss", "name": "Hürriyet", "url": "https://www.hurriyet.com.tr/rss/spor", "keywords": ["fenerbahçe"]},
            {"type": "rss", "name": "Sabah", "url": "https://www.sabah.com.tr/rss/futbol.xml", "keywords": ["fenerbahçe"]},
            {"type": "rss", "name": "Sabah Spor", "url": "https://www.sabah.com.tr/rss/spor.xml", "keywords": ["fenerbahçe"]},
            {"type": "rss", "name": "NTV", "url": "https://www.ntv.com.tr/spor.rss", "keywords": ["fenerbahçe"]},
        ],
        # Football and club politics ONLY. Other branches and the women's teams are dropped.
        "exclude": [
            "basket", "euroleague", "euro league", "eurocup", "=bsl", "=nba", "=fiba", "pota", "voleybol", "volleyball",
            "voley", "sultanlar", "efeler", "hentbol", "handball", "espor", "e-spor", "esports", "yüzme", "yüzücü",
            "atletizm", "cimnastik", "jimnastik", "okçu", "buz hokeyi", "su topu", "tenis", "judo", "boks", "güreş",
            "satranç", "rugby", "badminton", "eskrim", "yelken", "kürek", "halter", "tekvando", "karate", "futsal",
            "branş", "olimpiyat", "paralimpik", "fenerbahçe beko", "fenerbahçe opet", "alagöz", "medicana",
            "ülker sports arena", "ülker spor", "sinan erdem", "tofaş", "anadolu efes", "panathinaikos",
            "kadın futbol", "kadın takım", "kadın voleybol", "kadın basket", "kadınlar", "kadın takımı", "bayan",
            "women", "womens", "lady", "ladies",
        ],
        # A story must also mention football or club business to stay.
        "require": [
            "futbol", "süper lig", "şampiyonlar ligi", "konferans ligi", "avrupa ligi", "uefa", "tff", "pfdk",
            "tahkim", "federasyon", "türkiye kupası", "derbi", "transfer", "bonservis", "kiralık", "gol",
            "kaleci", "stoper", "forvet", "santrfor", "orta saha", "=bek", "kanat", "penaltı", "ofsayt", "hakem",
            "kırmızı kart", "sarı kart", "kadro", "ilk 11", "sakat", "kaptan", "teknik direktör", "antrenör",
            "antrenman", "hoca", "kadıköy", "saracoğlu", "taraftar", "tribün", "başkan", "seçim", "genel kurul",
            "divan", "yönetim", "kulüp", "kulüb", "galibiyet", "mağlubiyet", "beraberlik", "puan durumu", "sponsor", "borç", "mali", "ceza", "disiplin", "ali koç", "aziz yıldırım",
            "sadettin saran", "galatasaray", "beşiktaş", "trabzonspor", "başakşehir", "rizespor", "samsunspor",
            "konyaspor", "antalyaspor", "kasımpaşa", "sivasspor", "eyüpspor", "göztepe", "kayserispor",
            "alanyaspor", "gaziantep", "hatayspor", "kocaelispor", "karagümrük", "ankaragücü", "bodrum",
            "football", "super lig", "manager", "coach", "striker", "goalkeeper", "midfielder", "defender",
            "derby", "president", "election", "board", "club", "league", "match", "goal", "signing",
        ],
        "subcategories": [
            {"name": "Transfers", "keywords": [
                "transfer", "bonservis", "imza", "sözleşme", "kiralık", "anlaşma", "ayrıl", "teklif",
                "signing", "signs", "loan", "contract", "=deal", "=bid", "linked"]},
            {"name": "Matches", "keywords": [
                "maç", "derbi", "gol", "skor", "süper lig", "şampiyonlar ligi", "avrupa ligi", "konferans ligi",
                "uefa", "kupa", "galibiyet", "mağlubiyet", "beraberlik", "puan durumu", "ilk 11", "hakem",
                "match", "goal", "=win", "defeat", "draw", "derby", "league", "cup", "lineup", "referee"]},
            {"name": "Squad & coach", "keywords": [
                "teknik direktör", "antrenör", "antrenman", "kadro", "sakat", "futbolcu", "oyuncu", "kaptan",
                "hoca", "coach", "manager", "training", "injur", "squad", "captain", "player"]},
            {"name": "Club & politics", "keywords": [
                "başkan", "seçim", "yönetim", "kongre", "genel kurul", "divan", "tff", "pfdk", "federasyon",
                "ceza", "disiplin", "kulüp", "mali", "borç", "ali koç", "aziz yıldırım", "sadettin saran",
                "stat", "taraftar", "president", "election", "board", "federation", "=fine", "=ban",
                "disciplinary", "financial", "debt", "fans", "stadium", "chairman"]},
        ],
    },
    {
        "id": "socialism",
        "name": "Socialism",
        "color": "#D6362F",
        "photo": [("Traditional Workers May Day Rally and March Chicago Illinois 5-1-18 1225 (41859191911).jpg", "Wikimedia Commons, CC BY-SA")],
        "sources": [
            {"type": "youtube", "handle": "@SecondThought"},
            {"type": "rss", "name": "Jacobin", "url": "https://jacobin.com/feed"},
            {"type": "rss", "name": "Peoples Dispatch", "url": "https://peoplesdispatch.org/feed/"},
            {"type": "gnews", "q": "socialism OR socialist", "lang": "en"},
            {"type": "gnews", "q": "sosyalizm OR sosyalist", "lang": "tr"},
        ],
    },
    {
        "id": "cyprus",
        "name": "Northern Cyprus",
        "color": "#0F8A7C",
        "photo": [("Kyrenia 01-2017 img07 Castle bastion.jpg", "A.Savin, Free Art License"),
                  ("Kyrenia Harbour Panorama, North Cyprus.jpg", "Zeki Murad, Wikimedia Commons")],
        "sources": [
            {"type": "gnews", "q": "KKTC OR \"Kuzey Kıbrıs\"", "lang": "tr"},
            {"type": "gnews", "q": "site:kibrispostasi.com", "lang": "tr"},
            {"type": "gnews", "q": "site:yeniduzen.com", "lang": "tr"},
            {"type": "gnews", "q": "\"Northern Cyprus\" OR TRNC OR \"Turkish Cypriot\"", "lang": "en"},
            {"type": "rss", "name": "Cyprus Mail", "url": "https://cyprus-mail.com/feed/",
             "keywords": ["turkish cypriot", "trnc", "north cyprus", "northern cyprus", "erhürman",
                          "occupied north", "green line", "north of the island"]},
        ],
        "subcategories": [
            {"name": "Politics", "keywords": [
                "cumhurbaşkan", "erhürman", "tatar", "hükümet", "meclis", "seçim", "parti", "ubp", "ctp",
                "başbakan", "müzakere", "çözüm", "federasyon", "iki devlet", "bakan", "guterres",
                "president", "government", "parliament", "election", "party", "talks", "negotiat", "peace",
                "settlement", "federation", "two-state", "buffer zone", "green line", "crossing", "minister"]},
            {"name": "Economy", "keywords": [
                "ekonom", "dolar", "enflasyon", "zam", "fiyat", "turizm", "yatırım", "ihracat", "maaş",
                "asgari", "banka", "vergi", "emlak", "ticaret", "economy", "tourism", "investment", "prices",
                "inflation", "property", "real estate", "trade", "business", "casino"]},
            {"name": "Society & crime", "keywords": [
                "polis", "kaza", "mahkeme", "tutuklan", "üniversite", "öğrenci", "sağlık", "hastane",
                "eğitim", "göç", "uyuşturucu", "trafik", "cinayet", "police", "court", "arrest", "university",
                "hospital", "student", "crime", "accident", "migrant", "drug", "murder"]},
            {"name": "Environment & energy", "keywords": [
                "elektrik", "kıb-tek", "su kesinti", "kuraklık", "orman", "yangın", "çevre", "deniz", "doğal gaz",
                "electricity", "water", "drought", "wildfire", "fire", "environment", "power cut", "energy"]},
            {"name": "Culture & sport", "keywords": [
                "kültür", "festival", "konser", "futbol", "spor", "sergi", "sanat", "culture", "festival",
                "concert", "football", "sport", "exhibition", "art"]},
        ],
    },
    {
        "id": "natural",
        "name": "Natural living",
        "color": "#5B9A2E",
        "photo": [("Dülmen, Umland, Sonnenaufgang -- 2012 -- 8069.jpg", "Dietmar Rabich, CC BY-SA 4.0")],
        "sources": [
            {"type": "gnews", "q": "\"chemical-free\" OR \"pesticide-free\" OR \"organic food\"", "lang": "en"},
            {"type": "gnews", "q": "\"food additives\" OR \"ultra-processed\" OR \"pesticide residue\"", "lang": "en"},
            {"type": "gnews", "q": "\"coal mine\" OR \"power plant\" OR \"solar farm\" OR \"renewable energy\"", "lang": "en"},
            {"type": "gnews", "q": "\"climate change\" OR heatwave OR wildfire OR drought", "lang": "en"},
            {"type": "gnews", "q": "pollution OR biodiversity OR \"plastic waste\" OR deforestation", "lang": "en"},
            {"type": "gnews", "q": "katkısız gıda OR \"gıda katkı maddesi\" OR \"organik tarım\" OR pestisit", "lang": "tr"},
            {"type": "gnews", "q": "\"iklim değişikliği\" OR kuraklık OR \"termik santral\" OR maden", "lang": "tr"},
            {"type": "gnews", "q": "\"organic cotton\" OR \"sustainable fashion\" OR \"natural fibres\" OR microfibres OR \"plastic-free\"", "lang": "en"},
            {"type": "gnews", "q": "PFAS clothing OR \"toxic textiles\" OR \"chemical-free\" clothing OR \"plastic-free\" products", "lang": "en"},
            {"type": "rss", "name": "Civil Eats", "url": "https://civileats.com/feed/"},
            {"type": "rss", "name": "Guardian Environment", "url": "https://www.theguardian.com/environment/rss"},
            {"type": "rss", "name": "Mongabay", "url": "https://news.mongabay.com/feed/"},
            {"type": "rss", "name": "Grist", "url": "https://grist.org/feed/"},
            {"type": "rss", "name": "Carbon Brief", "url": "https://www.carbonbrief.org/feed/"},
        ],
        "subcategories": [
            {"name": "Food", "keywords": [
                "food", "organic", "additive", "pesticide", "ultra-processed", "diet", "nutrition", "farm",
                "harvest", "glyphosate", "recall", "grocery", "gıda", "organik", "katkı", "pestisit", "tarım",
                "beslenme", "çiftçi"]},
            {"name": "Environment", "keywords": [
                "environment", "pollution", "plastic", "waste", "recycl", "biodiversity", "wildlife", "forest",
                "ocean", "species", "toxic", "chemical", "conservation", "çevre", "kirlilik", "atık", "orman",
                "deniz", "doğa"]},
            {"name": "Climate", "keywords": [
                "climate", "warming", "emission", "carbon", "heatwave", "drought", "flood", "wildfire", 
                "iklim", "sera gaz", "karbon", "kuraklık", "sel"]},
            {"name": "Energy", "keywords": [
                "coal", "power plant", "power station", "solar", "wind farm", "renewable", "nuclear", "fossil",
                "oil spill", "pipeline", "electricity", "energy", "kömür", "santral", "termik", "enerji",
                "güneş", "rüzgar", "nükleer", "elektrik"]},
            {"name": "Health & lifestyle", "keywords": [
                "health", "wellness", "sustainab", "zero waste", "vegan", "herbal", "sleep", "mental",
                "sağlık", "doğal yaşam", "sürdürülebilir"]},
            {"name": "Natural clothing", "keywords": [
                "clothing", "clothes", "fashion", "textile", "fabric", "organic cotton", "linen", "hemp", "wool",
                "plastic-free", "microfibre", "microfiber", "polyester", "synthetic", "dye", "pfas", "apparel",
                "garment", "natural fibre", "natural fiber", "giyim", "kumaş", "tekstil", "pamuk", "moda"]},
        ],
    },
    {
        "id": "entertainment",
        "name": "Entertainment",
        "color": "#E0457B",
        "photo": [("Columbia City Cinema main hall.jpg", "Joe Mabel, CC BY-SA 3.0")],
        "sources": [
            {"type": "rss", "name": "Variety", "url": "https://variety.com/feed/"},
            {"type": "rss", "name": "The Hollywood Reporter", "url": "https://www.hollywoodreporter.com/feed/"},
            {"type": "rss", "name": "Deadline", "url": "https://deadline.com/feed/"},
            {"type": "rss", "name": "Screen Rant", "url": "https://screenrant.com/feed/"},
            {"type": "rss", "name": "IGN", "url": "https://feeds.feedburner.com/ign/all"},
            {"type": "rss", "name": "Eurogamer", "url": "https://www.eurogamer.net/feed"},
            {"type": "rss", "name": "PC Gamer", "url": "https://www.pcgamer.com/rss/"},
            {"type": "rss", "name": "Rock Paper Shotgun", "url": "https://www.rockpapershotgun.com/feed"},
            {"type": "rss", "name": "Polygon", "url": "https://www.polygon.com/rss/index.xml"},
            {"type": "rss", "name": "Pitchfork", "url": "https://pitchfork.com/feed/feed-news/rss"},
            {"type": "rss", "name": "NME", "url": "https://www.nme.com/feed"},
            {"type": "gnews", "q": "movie OR \"box office\" OR trailer OR \"new film\"", "lang": "en"},
            {"type": "gnews", "q": "\"video game\" OR PS5 OR Xbox OR Nintendo OR Steam", "lang": "en"},
            {"type": "gnews", "q": "film OR dizi OR fragman OR Netflix OR \"video oyun\"", "lang": "tr"},
        ],
        "subcategories": [
            {"name": "Movies", "keywords": [
                "movie", "film", "box office", "trailer", "cinema", "oscar", "hollywood", "sequel", "franchise",
                "marvel", "pixar", "cannes", "sundance", "screenplay", "vizyon", "sinema", "fragman", "yönetmen"]},
            {"name": "TV & streaming", "keywords": [
                "series", "tv show", "netflix", "hbo", "disney+", "prime video", "streaming", "season", "episode",
                "showrunner", "sitcom", "emmy", "renewed", "apple tv", "dizi", "bölüm", "sezon"]},
            {"name": "Games", "keywords": [
                "=game", "=games", "gaming", "video game", "playstation", "=ps5", "xbox", "nintendo", "steam",
                "=gta", "=dlc", "patch", "rpg", "indie", "esports", "konsol", "oyun", "ubisoft", "bethesda",
                "epic games", "valve"]},
            {"name": "Music", "keywords": [
                "album", "song", "singer", "concert", "tour", "grammy", "billboard", "rapper", "band", "spotify",
                "müzik", "şarkı", "konser", "albüm", "festival"]},
        ],
    },
]
