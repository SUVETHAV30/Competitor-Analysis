import json
import requests
from bs4 import BeautifulSoup
import time

# Load your JSON file
with open("discovered_brand_tree.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Function to scrape products from a category page
def scrape_products_from_category(url):
    print(f"Scraping: {url}")
    products = []

    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            print(f"Failed to load {url}")
            return products

        soup = BeautifulSoup(response.text, "html.parser")

        # --- CUSTOMIZE THIS SELECTOR BASED ON PAGE STRUCTURE ---
        # This selector works for Shopify-like grids (adjust if needed)
        product_cards = soup.select("a.grid-product__link")  # Example selector

        for card in product_cards:
            name = card.get_text(strip=True)
            link = "https://mykaoshop.com/collections/biore" + card.get("href", "")
            products.append({"name": name, "url": link})

    except Exception as e:
        print(f"Error while scraping {url}: {e}")

    return products

# Loop through category URLs and scrape products
scraped_data = {}

for category_name, category_data in data.get("categories", {}).items():
    url = category_data.get("url")
    if not url:
        continue

    products = scrape_products_from_category(url)
    scraped_data[category_name] = products

    time.sleep(1)  # Avoid hammering the server

# Save results
with open("scraped_tree.json", "w", encoding="utf-8") as f:
    json.dump(scraped_data, f, indent=2, ensure_ascii=False)

print("Scraping completed! Saved to scraped_products.json")
