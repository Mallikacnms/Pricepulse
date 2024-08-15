import logging
import re
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

DEMO_SHOP_URL = "https://books.toscrape.com/"
HEADERS = {"User-Agent": "PricePulseBot/1.0 (learning project)"}


def scrape_deals(max_price: float = 20.0, timeout: int = 10) -> list[dict]:
    """Scrape book titles and prices from a demo storefront and return items <= max_price."""
    try:
        response = requests.get(DEMO_SHOP_URL, headers=HEADERS, timeout=timeout)
        response.raise_for_status()
        response.encoding = "utf-8"  # Prevents garbled currency symbols like 'Â£'
    except requests.exceptions.RequestException as err:
        logger.error("Failed to fetch webpage %s: %s", DEMO_SHOP_URL, err)
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    deals: list[dict] = []

    # Each product card on the page is an <article class="product_pod">
    for card in soup.select("article.product_pod"):
        title_tag = card.select_one("h3 a")
        price_tag = card.select_one("p.price_color")

        if not title_tag or not price_tag:
            continue

        title = title_tag.get("title", "Unknown").strip()
        raw_price = price_tag.get_text(strip=True)

        # Strip currency symbols (e.g., "£17.93" -> "17.93")
        numeric_text = re.sub(r"[^0-9.]", "", raw_price)
        if not numeric_text:
            continue

        price = float(numeric_text)
        if price <= max_price:
            deals.append({"title": title, "price": price})

    logger.info("Scraped %d deal(s) at or below %.2f from %s", len(deals), max_price, DEMO_SHOP_URL)
    return deals