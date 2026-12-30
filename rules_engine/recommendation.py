# rules_engine/recommendation.py
# Full pipeline output: avoid + maintain + damage + porosity tips
# then triggers live product scraping via products.py

from rules_engine.products import get_and_display_live_products

def damage_to_level(result: str) -> str:
    """Turn analyze_damage()'s label into the key used by the advice and product tables."""
    return "high" if result in ("Moderate Damage", "Severe Damage") else "low"


def porosity_to_level(result: str) -> str:
    """Turn analyze_porosity()'s label ("High Porosity") into a table key ("high")."""
    return result.split()[0].lower()


AVOID_RULES = {
    "curly": [
        "Sulfate-heavy shampoos (strip natural oils)",
        "Silicones without clarifying washes",
        "Heat styling without heat protectant",
        "Rough towel drying (causes frizz & breakage)",
        "Alcohol-based styling products",
    ],
    "coily": [
        "Sulfates and harsh detergents",
        "Skipping deep conditioning sessions",
        "Tight hairstyles that cause tension alopecia",
        "Petroleum/mineral oil heavy products (buildup)",
        "Infrequent moisturising routines",
    ],
    "straight": [
        "Overwashing (strips natural oils)",
        "Heavy oils/butters (weigh hair down)",
        "Skipping heat protectant before styling",
        "Sleeping on rough cotton pillowcases",
        "Excessive dry shampoo use",
    ],
    "wavy": [
        "Sulfate shampoos (disrupt wave pattern)",
        "Heavy creams and butters",
        "Brushing when dry (causes frizz)",
        "High heat styling without protection",
        "Skipping gel or mousse for wave definition",
    ],
}

MAINTAIN_RULES = {
    "curly": [
        "Follow the Curly Girl Method (CGM)",
        "Deep condition every 1–2 weeks",
        "Use the LOC method (Liquid → Oil → Cream) for moisture",
        "Detangle only when wet with conditioner",
        "Plop or diffuse to dry — avoid heat",
        "Sleep on a satin/silk pillowcase or use a bonnet",
    ],
    "coily": [
        "Keep hair moisturised daily with water-based products",
        "Protective styles (braids, twists) to retain length",
        "Deep condition weekly",
        "Stretch hair before detangling to reduce breakage",
        "Seal moisture with a heavy butter or oil",
        "Use wide-tooth combs or fingers only",
    ],
    "straight": [
        "Wash every 2–3 days to avoid oil buildup",
        "Use a lightweight conditioner on ends only",
        "Protect from heat with a spray before styling",
        "Trim every 8–12 weeks to prevent split ends",
        "Use a boar bristle brush to distribute scalp oils",
    ],
    "wavy": [
        "Scrunch in products while hair is soaking wet",
        "Use a diffuser on low heat for wave definition",
        "Clarify scalp monthly to remove buildup",
        "Try the Squish to Condish technique",
        "Refresh waves with a water + conditioner spray mix",
        "Avoid combing when dry",
    ],
}

DAMAGE_TIPS = {
    "high": [
        "Do a protein treatment every 2–4 weeks",
        "Trim damaged ends as soon as possible",
        "Avoid ALL heat until hair recovers",
        "Use bond-repairing treatments (e.g., olaplex-type)",
        "Increase deep conditioning to weekly",
    ],
    "low": [
        "Maintain your current routine — hair is in good shape!",
        "Focus on preventive care (trims, gentle handling)",
    ],
}

POROSITY_TIPS = {
    "high": [
        "Use protein treatments to fill cuticle gaps",
        "Cold water rinses to seal the cuticle after washing",
        "Layer moisture: water → leave-in → sealant oil",
        "Avoid prolonged soaking in water (hygral fatigue)",
    ],
    "medium": [
        "Your hair absorbs and retains moisture well",
        "Alternate between protein and moisture treatments monthly",
    ],
    "low": [
        "Use heat (steamer / warm towel) to open cuticles during conditioning",
        "Choose lighter, water-based products — avoid heavy butters",
        "Apply products to soaking wet hair for better absorption",
        "Clarify regularly to avoid product buildup",
    ],
}


def display_full_recommendation(hair_type: str, damage_level: str, porosity: str) -> None:
    """
    Prints the complete hair care report + triggers live product scraping.
    """
    ht = hair_type.lower()
    dl = damage_level.lower()
    po = porosity.lower()

    print("\n" + "█" * 65)
    print("  💇  HAIR CARE RECOMMENDATION REPORT")
    print("█" * 65)
    print(f"\n  Hair Type    : {ht.capitalize()}")
    print(f"  Damage Level : {dl.capitalize()}")
    print(f"  Porosity     : {po.capitalize()}")

    print("\n" + "-" * 65)
    print("  ❌  WHAT TO AVOID")
    print("-" * 65)
    for item in AVOID_RULES.get(ht, []):
        print(f"    • {item}")

    print("\n" + "-" * 65)
    print("  ✅  HOW TO MAINTAIN YOUR HAIR HEALTH")
    print("-" * 65)
    for item in MAINTAIN_RULES.get(ht, []):
        print(f"    • {item}")

    print("\n" + "-" * 65)
    print(f"  🔬  DAMAGE-SPECIFIC ADVICE  ({dl.capitalize()} Damage)")
    print("-" * 65)
    for item in DAMAGE_TIPS.get(dl, []):
        print(f"    • {item}")

    print("\n" + "-" * 65)
    print(f"  💧  POROSITY-SPECIFIC ADVICE  ({po.capitalize()} Porosity)")
    print("-" * 65)
    for item in POROSITY_TIPS.get(po, []):
        print(f"    • {item}")

    # ── LIVE PRODUCT SCRAPING ─────────────────────────────────────
    print("\n  ⏳ Fetching live product recommendations...")
    print("     (Scraping Amazon.in → Flipkart fallback)\n")
    get_and_display_live_products(ht, dl, po)


if __name__ == "__main__":
    display_full_recommendation("curly", "high", "high")