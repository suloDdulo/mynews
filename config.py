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
# ---------------------------------------------------------------

SITE_TITLE = "My News"

# Nothing older than this is ever shown in the feed (saved items are kept forever).
MAX_AGE_HOURS = 72   # 3 days

# Shown first. Stories covered by many different outlets rise to the top.
BIG_STORIES = {
    "id": "big",
    "name": "Big stories",
    "color": "#7A869A",
    "hours": 36,          # only look at the last 36 hours
    "min_sources": 3,     # a story needs at least 3 different outlets to count as "big"
    "max_items": 20,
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
    ],
}

# Each topic can also have "max_items" (default 30).
TOPICS = [
    {
        "id": "fener",
        "name": "Fenerbahçe",
        "color": "#E0A800",
        "sources": [
            {"type": "gnews", "q": "Fenerbahçe", "lang": "tr"},
            {"type": "gnews", "q": "Fenerbahçe", "lang": "en"},
            {"type": "youtube", "channel_id": "UCgqlho3-8a6FmDqQm7Q6gJw", "name": "Fenerbahçe SK (YouTube)"},
            # News ABOUT Yağız Sabuncuoğlu (his own posts are on X, which can't be read for free).
            {"type": "gnews", "q": "\"Yağız Sabuncuoğlu\" Fenerbahçe", "lang": "tr"},
            # Sports sections of big Turkish sites (these have pictures). Only Fenerbahçe items are kept.
            {"type": "rss", "name": "Hürriyet", "url": "https://www.hurriyet.com.tr/rss/spor",
             "keywords": ["fenerbahçe", "fenerbahce"]},
            {"type": "rss", "name": "Sabah", "url": "https://www.sabah.com.tr/rss/spor.xml",
             "keywords": ["fenerbahçe", "fenerbahce"]},
            {"type": "rss", "name": "NTV", "url": "https://www.ntv.com.tr/spor.rss",
             "keywords": ["fenerbahçe", "fenerbahce"]},
        ],
    },
    {
        "id": "socialism",
        "name": "Socialism",
        "color": "#D6362F",
        "sources": [
            {"type": "youtube", "handle": "@SecondThought"},
            {"type": "rss", "name": "Jacobin", "url": "https://jacobin.com/feed"},
            {"type": "rss", "name": "Peoples Dispatch", "url": "https://peoplesdispatch.org/feed/"},
            {"type": "gnews", "q": "socialism OR socialist", "lang": "en"},
            {"type": "gnews", "q": "sosyalizm OR sosyalist", "lang": "tr"},
        ],
    },
    {
        "id": "kktc",
        "name": "Kuzey Kıbrıs",
        "color": "#0F8A7C",
        "sources": [
            {"type": "gnews", "q": "KKTC OR \"Kuzey Kıbrıs\"", "lang": "tr"},
            {"type": "gnews", "q": "site:kibrispostasi.com", "lang": "tr"},
            {"type": "gnews", "q": "site:yeniduzen.com", "lang": "tr"},
        ],
    },
    {
        "id": "ncyprus",
        "name": "Northern Cyprus",
        "color": "#2F6FD0",
        "sources": [
            {"type": "gnews", "q": "\"Northern Cyprus\" OR TRNC OR \"Turkish Cypriot\"", "lang": "en"},
            {"type": "rss", "name": "Cyprus Mail", "url": "https://cyprus-mail.com/feed/",
             "keywords": ["turkish cypriot", "trnc", "north cyprus", "northern cyprus", "erhürman",
                          "erhurman", "occupied north", "green line", "north of the island"]},
        ],
    },
    {
        "id": "food",
        "name": "Chemical-free food",
        "color": "#5B9A2E",
        "sources": [
            {"type": "gnews", "q": "\"chemical-free\" OR \"pesticide-free\" OR \"organic food\"", "lang": "en"},
            {"type": "gnews", "q": "\"food additives\" OR \"ultra-processed\" OR \"pesticide residue\"", "lang": "en"},
            {"type": "gnews", "q": "katkısız gıda OR \"gıda katkı maddesi\" OR \"organik tarım\" OR \"pestisit\"", "lang": "tr"},
            {"type": "rss", "name": "Civil Eats", "url": "https://civileats.com/feed/"},
        ],
    },
]
