# rules_engine/products.py
# Product recommendation engine — real-time scraping via scraper.py
#
# Flow:
#   hair_type + damage_level + porosity
#       → curated search queries (per combo)
#           → scraper.fetch_products(query)
#               → live Amazon.in / Flipkart results

from rules_engine.scraper import fetch_products, display_scraped_products, _random_delay

# ─────────────────────────────────────────────────────────────────
# CURATED SEARCH QUERIES per (hair_type, damage_level, porosity)
# ─────────────────────────────────────────────────────────────────
PRODUCT_QUERIES = {

    # ── CURLY ────────────────────────────────────────────────────
    ("curly", "high", "high"): [
        "SheaMoisture Manuka Honey Intensive Hydration Shampoo damaged hair",
        "deep conditioner high porosity damaged curly hair repair",
        "argan oil hair serum frizz curly damaged",
    ],
    ("curly", "high", "medium"): [
        "OGX Repairing Argan Oil shampoo curly hair",
        "protein conditioner repair medium porosity curly hair",
        "leave in conditioner damaged curly hair moisture",
    ],
    ("curly", "high", "low"): [
        "sulfate free shampoo low porosity damaged curly hair",
        "As I Am coconut cowash low porosity",
        "lightweight leave in conditioner low porosity curly hair",
    ],
    ("curly", "low", "high"): [
        "Cantu Shea Butter sulfate free shampoo curly hair",
        "castor oil hair serum curly high porosity",
        "Giovanni leave in conditioner curly hair lightweight",
    ],
    ("curly", "low", "medium"): [
        "SheaMoisture Coconut Hibiscus curl enhancing smoothie",
        "Dove curl amplified shampoo medium porosity",
        "curl defining cream medium porosity healthy curly hair",
    ],
    ("curly", "low", "low"): [
        "TRESemme Botanique nourish replenish shampoo low porosity",
        "water based leave in conditioner low porosity curly hair",
        "lightweight hair milk low porosity curly",
    ],

    # ── COILY ────────────────────────────────────────────────────
    ("coily", "high", "high"): [
        "SheaMoisture African Black Soap bamboo charcoal shampoo coily hair",
        "Briogeo Don't Despair Repair deep conditioning mask",
        "Eco Styler olive oil styling gel high porosity coily hair",
    ],
    ("coily", "high", "medium"): [
        "Carol's Daughter Black Vanilla sulfate free shampoo coily",
        "Aussie 3 Minute Miracle deep conditioner coily hair",
        "protein treatment medium porosity damaged coily hair",
    ],
    ("coily", "high", "low"): [
        "Kinky Curly Come Clean shampoo low porosity coily",
        "ApHogee protein treatment damaged coily hair",
        "clarifying shampoo low porosity 4c hair",
    ],
    ("coily", "low", "high"): [
        "As I Am Long Luxe strengthening shampoo coily",
        "Jamaican Black Castor Oil hair growth coily",
        "moisture sealing cream high porosity 4c coily hair",
    ],
    ("coily", "low", "medium"): [
        "Mielle Organics Pomegranate Honey leave in conditioner coily",
        "OGX Coconut Milk shampoo coily natural hair",
        "defining butter medium porosity coily hair",
    ],
    ("coily", "low", "low"): [
        "Mizani True Textures moisture replenish shampoo low porosity coily",
        "Cantu avocado hydrating hair mask low porosity",
        "steam treatment low porosity 4c coily hair",
    ],

    # ── STRAIGHT ─────────────────────────────────────────────────
    ("straight", "high", "high"): [
        "Dove Intensive Repair shampoo straight damaged hair",
        "Schwarzkopf Gliss Ultimate Repair conditioner",
        "TRESemme Keratin smooth heat protection spray",
    ],
    ("straight", "high", "medium"): [
        "WOW Apple Cider Vinegar shampoo damaged straight hair",
        "keratin repair conditioner medium porosity straight hair",
        "hair mask damaged straight hair protein",
    ],
    ("straight", "high", "low"): [
        "LOreal Elvive Extraordinary Oil shampoo straight damaged",
        "Pantene Milky Damage Repair conditioner low porosity",
        "lightweight serum low porosity damaged straight hair",
    ],
    ("straight", "low", "high"): [
        "Head Shoulders Smooth Silky shampoo straight hair",
        "Biotique Bio Kelp protein shampoo high porosity",
        "lightweight conditioner ends only straight hair",
    ],
    ("straight", "low", "medium"): [
        "LOreal Paris 6 Oil Nourish shampoo straight hair",
        "Sunsilk Lusciously Thick Long shampoo straight hair",
        "volumizing conditioner medium porosity straight hair",
    ],
    ("straight", "low", "low"): [
        "Mamaearth Onion shampoo hair fall control straight",
        "Dove Daily Shine conditioner lightweight low porosity",
        "clarifying shampoo buildup low porosity straight hair",
    ],

    # ── WAVY ─────────────────────────────────────────────────────
    ("wavy", "high", "high"): [
        "Not Your Mother's Curl Talk frizz control shampoo wavy",
        "Moroccanoil Treatment Light damaged wavy hair",
        "Garnier Fructis Damage Eraser conditioner wavy hair",
    ],
    ("wavy", "high", "medium"): [
        "TRESemme Moisture Rich shampoo wavy damaged hair",
        "Vatika Naturals Fenugreek shampoo damaged wavy hair",
        "repair conditioner medium porosity wavy hair",
    ],
    ("wavy", "high", "low"): [
        "Herbal Essences BioRenew Argan Oil shampoo wavy damaged",
        "Redken All Soft Mega Curls conditioner low porosity wavy",
        "lightweight repair serum low porosity wavy hair",
    ],
    ("wavy", "low", "high"): [
        "Aussie Miracle Moist shampoo wavy hair",
        "curl jelly wave defining gel high porosity",
        "moisture sealing leave in wavy hair high porosity",
    ],
    ("wavy", "low", "medium"): [
        "Biotique Ocean Kelp anti hair fall shampoo wavy",
        "OGX Coconut Milk conditioner wavy hair",
        "wave enhancing cream medium porosity healthy wavy hair",
    ],
    ("wavy", "low", "low"): [
        "Plum Olive Macadamia healthy ends shampoo wavy",
        "Himalaya Gentle Daily Care protein shampoo wavy low porosity",
        "water based conditioner low porosity wavy hair",
    ],
}

CATEGORY_LABELS = ["Shampoo / Cleanser", "Conditioner / Treatment", "Serum / Styling"]


def get_and_display_live_products(hair_type: str, damage_level: str, porosity: str) -> None:
    """
    Looks up curated search queries for the given combo,
    scrapes Amazon.in (with Flipkart fallback) in real time,
    and prints results to the terminal.
    """
    key = (hair_type.lower(), damage_level.lower(), porosity.lower())
    queries = PRODUCT_QUERIES.get(key)

    print("\n" + "=" * 65)
    print("  🛍️   LIVE PRODUCT RECOMMENDATIONS")
    print("=" * 65)
    print(f"  Hair Type    : {hair_type.capitalize()}")
    print(f"  Damage Level : {damage_level.capitalize()}")
    print(f"  Porosity     : {porosity.capitalize()}")
    print("=" * 65)

    if not queries:
        print(f"\n  ⚠️  No query mapping found — using generic search.\n")
        queries = [
            f"{hair_type} hair shampoo {damage_level} damage",
            f"{hair_type} hair conditioner {porosity} porosity",
        ]

    for idx, query in enumerate(queries):
        category = CATEGORY_LABELS[idx] if idx < len(CATEGORY_LABELS) else "Product"
        print(f"\n  ── {category} ──────────────────────────────────────")
        products = fetch_products(query, max_results=2)
        display_scraped_products(products)
        if idx < len(queries) - 1:
            _random_delay(2, 3)

    print("\n" + "=" * 65)
    print("  Tip: Ctrl+Click any link above to open in your browser.")
    print("=" * 65 + "\n")


if __name__ == "__main__":
    get_and_display_live_products("curly", "high", "high")