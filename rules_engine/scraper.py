# rules_engine/scraper.py
# Real-time product scraper — Amazon.in first, Flipkart fallback
# Fetches: product name, price, rating, image, direct link
#
# ⚠️  IMPORTANT NOTES:
#   1. Amazon/Flipkart actively block bots — this uses rotating
#      User-Agent headers + delays to reduce blocking risk.
#   2. If Amazon blocks, Flipkart is tried automatically.
#   3. Run this on your LOCAL machine (not a server/cloud VM)
#      for best results — residential IPs are less likely to be blocked.
#   4. If both fail, graceful fallback search links are shown.
#
# INSTALL REQUIREMENTS (run once):
#   pip install requests beautifulsoup4 fake-useragent lxml

import requests
import time
import random
import re
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

# ─────────────────────────────────────────────────────────────────
# USER AGENTS — rotate to avoid bot detection
# ─────────────────────────────────────────────────────────────────
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",

    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",

    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:124.0) "
    "Gecko/20100101 Firefox/124.0",

    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",

    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
]


def _get_headers() -> dict:
    """Returns randomised headers to mimic a real browser."""
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept-Language": "en-IN,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Connection": "keep-alive",
        "DNT": "1",
        "Upgrade-Insecure-Requests": "1",
    }


def _random_delay(min_sec: float = 1.5, max_sec: float = 3.5) -> None:
    """Polite delay between requests to avoid rate limiting."""
    time.sleep(random.uniform(min_sec, max_sec))


# ─────────────────────────────────────────────────────────────────
# AMAZON SCRAPER
# ─────────────────────────────────────────────────────────────────
def scrape_amazon(query: str, max_results: int = 3) -> list:
    """
    Scrapes Amazon.in search results for a product query.

    Returns list of dicts:
        { name, price, rating, image_url, link }
    """
    search_url = f"https://www.amazon.in/s?k={quote_plus(query)}&i=beauty"
    products = []

    try:
        session = requests.Session()
        # First visit Amazon homepage to get cookies (reduces blocking)
        session.get("https://www.amazon.in", headers=_get_headers(), timeout=10)
        _random_delay(1, 2)

        response = session.get(search_url, headers=_get_headers(), timeout=15)

        if response.status_code != 200:
            return []

        soup = BeautifulSoup(response.content, "lxml")

        # Amazon search result cards
        result_cards = soup.select(
            'div[data-component-type="s-search-result"]'
        )

        for card in result_cards[:max_results * 2]:  # fetch extra, filter below
            try:
                # ── Name ──────────────────────────────────────────
                name_tag = card.select_one("h2 a span")
                name = name_tag.get_text(strip=True) if name_tag else None
                if not name:
                    continue

                # ── Link ──────────────────────────────────────────
                link_tag = card.select_one("h2 a")
                href = link_tag.get("href", "") if link_tag else ""
                link = f"https://www.amazon.in{href}" if href.startswith("/") else href
                if not link:
                    continue

                # ── Price ─────────────────────────────────────────
                price_tag = (
                    card.select_one("span.a-price-whole") or
                    card.select_one("span.a-offscreen")
                )
                price = price_tag.get_text(strip=True) if price_tag else "N/A"
                if price and not price.startswith("₹"):
                    price = f"₹{price.replace(',', '').strip()}"

                # ── Rating ────────────────────────────────────────
                rating_tag = card.select_one("span.a-icon-alt")
                rating_text = rating_tag.get_text(strip=True) if rating_tag else ""
                rating_match = re.search(r"(\d+\.?\d*)\s*out of", rating_text)
                rating = f"{rating_match.group(1)} / 5" if rating_match else "No rating"

                # ── Image ─────────────────────────────────────────
                img_tag = card.select_one("img.s-image")
                image_url = img_tag.get("src", "") if img_tag else ""

                products.append({
                    "name": name,
                    "price": price,
                    "rating": rating,
                    "image_url": image_url,
                    "link": link,
                    "source": "Amazon.in",
                })

                if len(products) >= max_results:
                    break

            except Exception:
                continue

    except requests.exceptions.RequestException as e:
        print(f"    [Amazon] Connection error: {e}")

    return products


# ─────────────────────────────────────────────────────────────────
# FLIPKART SCRAPER
# ─────────────────────────────────────────────────────────────────
def scrape_flipkart(query: str, max_results: int = 3) -> list:
    """
    Scrapes Flipkart search results for a product query.

    Returns list of dicts:
        { name, price, rating, image_url, link }
    """
    search_url = (
        f"https://www.flipkart.com/search?q={quote_plus(query)}"
        f"&otracker=search&marketplace=FLIPKART"
    )
    products = []

    try:
        response = requests.get(
            search_url,
            headers=_get_headers(),
            timeout=15
        )

        if response.status_code != 200:
            print(f"    [Flipkart] HTTP {response.status_code}")
            return []

        soup = BeautifulSoup(response.content, "lxml")

        # Flipkart uses multiple layouts — try both card types
        result_cards = (
            soup.select("div._1AtVbE div._13oc-S") or   # grid layout
            soup.select("div._2kHMtA") or               # list layout
            soup.select("div.tUxRFH") or                # newer layout
            soup.select("div._4ddWXP")                  # another variant
        )

        for card in result_cards[:max_results * 2]:
            try:
                # ── Name ──────────────────────────────────────────
                name_tag = (
                    card.select_one("div._4rR01T") or
                    card.select_one("a.s1Q9rs") or
                    card.select_one("div.KzDlHZ") or
                    card.select_one("a.IRpwTa")
                )
                name = name_tag.get_text(strip=True) if name_tag else None
                if not name:
                    continue

                # ── Link ──────────────────────────────────────────
                link_tag = (
                    card.select_one("a._1fQZEK") or
                    card.select_one("a.s1Q9rs") or
                    card.select_one("a.CGtC98") or
                    card.select_one("a")
                )
                href = link_tag.get("href", "") if link_tag else ""
                link = (
                    f"https://www.flipkart.com{href}"
                    if href.startswith("/") else href
                )
                if not link:
                    continue

                # ── Price ─────────────────────────────────────────
                price_tag = (
                    card.select_one("div._30jeq3") or
                    card.select_one("div.Nx9bqj") or
                    card.select_one("div._25b18c ._30jeq3")
                )
                price = price_tag.get_text(strip=True) if price_tag else "N/A"

                # ── Rating ────────────────────────────────────────
                rating_tag = (
                    card.select_one("div._3LWZlK") or
                    card.select_one("div.XQDdHH")
                )
                rating = (
                    f"{rating_tag.get_text(strip=True)} / 5"
                    if rating_tag else "No rating"
                )

                # ── Image ─────────────────────────────────────────
                img_tag = card.select_one("img._396cs4") or card.select_one("img")
                image_url = img_tag.get("src", "") if img_tag else ""

                products.append({
                    "name": name,
                    "price": price,
                    "rating": rating,
                    "image_url": image_url,
                    "link": link,
                    "source": "Flipkart",
                })

                if len(products) >= max_results:
                    break

            except Exception:
                continue

    except requests.exceptions.RequestException as e:
        print(f"    [Flipkart] Connection error: {e}")

    return products


# ─────────────────────────────────────────────────────────────────
# MAIN SCRAPER — Amazon first, Flipkart fallback
# ─────────────────────────────────────────────────────────────────
def fetch_products(query: str, max_results: int = 3) -> list:
    """
    Tries Amazon.in first. Falls back to Flipkart if Amazon
    returns no results or is blocked.

    Parameters:
        query       : product search string (e.g. "SheaMoisture curl shampoo")
        max_results : how many products to return (default 3)

    Returns:
        List of product dicts with keys:
            name, price, rating, image_url, link, source
    """
    results = scrape_amazon(query, max_results)

    if not results:
        _random_delay(1, 2)
        results = scrape_flipkart(query, max_results)

    if not results:
        # Hard fallback — return a search link so user can click manually
        results = [
            {
                "name": f"Search '{query}' on Amazon.in",
                "price": "Visit site",
                "rating": "—",
                "image_url": "",
                "link": f"https://www.amazon.in/s?k={quote_plus(query)}",
                "source": "Amazon.in (search)",
            },
            {
                "name": f"Search '{query}' on Flipkart",
                "price": "Visit site",
                "rating": "—",
                "image_url": "",
                "link": f"https://www.flipkart.com/search?q={quote_plus(query)}",
                "source": "Flipkart (search)",
            },
        ]

    return results


# ─────────────────────────────────────────────────────────────────
# DISPLAY HELPER
# ─────────────────────────────────────────────────────────────────
def display_scraped_products(products: list) -> None:
    """Prints scraped products in a clean CLI format."""
    if not products:
        print("    No products found.")
        return

    for i, p in enumerate(products, 1):
        print(f"\n    [{i}] {p['name']}")
        print(f"        Source : {p['source']}")
        if p.get("image_url"):
            print(f"        Image  : {p['image_url']}")
        print(f"        🔗 Link : {p['link']}")


# ─────────────────────────────────────────────────────────────────
# STANDALONE TEST
# ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_queries = [
        "SheaMoisture Manuka Honey Intensive Hydration Shampoo",
        "Cantu Shea Butter Sulfate Free Shampoo curly hair",
        "Argan oil hair serum frizz control",
    ]

    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"  Query: {query}")
        print("=" * 60)
        results = fetch_products(query, max_results=2)
        display_scraped_products(results)
        _random_delay(2, 4)  # be polite between test queries