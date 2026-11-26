"""Mipangilio ya bot (settings). Badilisha hapa bila kugusa code nyingine."""

# Idadi ya leads kwa siku
LEADS_PER_DAY = 5

# Siku ngapi nyuma post inaweza kuwa (Reddit). Leads za zamani hazina thamani.
MAX_AGE_DAYS = 14

# --- Maswali ya kutafuta ---
# Watalii wanaopanga safari Tanzania
TOURIST_QUERIES = [
    "Tanzania safari recommend tour operator",
    "planning trip Tanzania safari itinerary advice",
    "Kilimanjaro climb which operator",
    "Zanzibar and Serengeti trip planning",
    "Tanzania honeymoon safari advice",
    "Ngorongoro Serengeti safari budget quote",
    "Tanzania layover 24 hours Dar es Salaam",
    "Tanzania transit day tour Kilimanjaro airport",
]

# Mawakala wa utalii (travel agents/DMC) wanaotafuta mshirika wa ardhini Tanzania
AGENT_QUERIES = [
    "travel agency looking for ground handler Tanzania",
    "seeking DMC partner Tanzania safari B2B",
    "looking for local tour operator partner Tanzania",
    "tour operator wanted Tanzania meet and greet airport assistance",
    "travel agent need Tanzania safari supplier",
    "inbound tour operator Tanzania partnership request",
]

# Subreddits za kutafuta watalii (public JSON)
SUBREDDITS = [
    "travel", "solotravel", "Africa", "tanzania", "safari",
    "honeymoon", "travelagents", "Kilimanjaro", "TravelHacks",
]

# --- Maneno ya kupima (scoring) ---
INTENT_WORDS = {
    "looking for": 3, "recommend": 3, "recommendation": 3, "any advice": 2,
    "advice": 2, "planning": 3, "plan to": 2, "itinerary": 2, "quote": 3,
    "budget": 1, "which operator": 4, "which company": 3, "tour operator": 2,
    "ground handler": 4, "dmc": 3, "partner": 2, "supplier": 3, "b2b": 3,
    "meet and greet": 3, "airport assistance": 3, "layover": 2, "transit": 1,
    "honeymoon": 2, "first time": 1, "help": 1, "booking": 2, "we are going": 2,
    "next month": 2, "next year": 1, "in january": 1, "in february": 1,
    "in march": 1, "in june": 1, "in july": 2, "in august": 2,
    "in september": 1, "in december": 1,
}

PLACE_WORDS = [
    "tanzania", "serengeti", "ngorongoro", "kilimanjaro", "zanzibar",
    "arusha", "tarangire", "manyara", "dar es salaam", "moshi", "selous",
    "nyerere", "ruaha", "mafia island", "pemba",
]

# Maneno yanayoonyesha ni tangazo la kampuni nyingine (sio lead)
NEGATIVE_WORDS = [
    "we offer", "our company", "book with us", "discount code", "promo",
    "whatsapp us", "contact us for", "best price guaranteed", "hiring",
    "job vacancy", "we are a tour", "our tours", "our safaris",
]

AGENT_WORDS = [
    "travel agent", "travel agency", "agency", "dmc", "ground handler",
    "b2b", "wholesale", "partner", "supplier", "inbound", "tour operator wanted",
    "our clients", "my clients", "group of clients",
]
