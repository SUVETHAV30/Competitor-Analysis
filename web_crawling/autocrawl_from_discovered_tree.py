import asyncio
import json
from pathlib import Path
from typing import Any, Dict, List

import aiohttp

from extractor.extractor import ProductExtractor


async def fetch_html(session: aiohttp.ClientSession, url: str) -> str:
    try:
        async with session.get(url, timeout=30) as resp:
            if resp.status != 200:
                return ""
            return await resp.text()
    except Exception:
        return ""


async def crawl_category_for_products(session: aiohttp.ClientSession, extractor: ProductExtractor, category_url: str) -> List[Dict[str, Any]]:
    html = await fetch_html(session, category_url)
    if not html:
        return []

    # Heuristic: find product links in the category page using extractor signals
    # We'll parse for anchor tags and test likely product pages quickly with is_product_page
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, 'html.parser')
    candidate_links: List[str] = []

    for a in soup.find_all('a', href=True):
        href = a['href']
        if href.startswith('http://') or href.startswith('https://'):
            candidate_links.append(href)
        elif href.startswith('/'):
            # resolve relative
            from urllib.parse import urljoin
            candidate_links.append(urljoin(category_url, href))

    # De-duplicate while preserving order
    seen = set()
    unique_links = []
    for link in candidate_links:
        if link not in seen:
            seen.add(link)
            unique_links.append(link)

    products: List[Dict[str, Any]] = []

    # Limit to a reasonable number of checks per category to avoid heavy crawling
    to_check = unique_links[:200]

    for link in to_check:
        page_html = await fetch_html(session, link)
        if not page_html:
            continue
        is_product, confidence = extractor.is_product_page(page_html, link)
        if not is_product or confidence <= 0.5:
            continue
        product = extractor.extract_product_data(page_html, link)
        product['confidence'] = confidence
        products.append(product)

    return products


async def main():
    repo_root = Path(__file__).resolve().parents[1]
    discovered_path = r'K:\comp_research\web_crawling\discovered_brand_tree.json'
    output_dir = repo_root / 'web_crawling' / 'data'
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load discovered brand tree
    with open(discovered_path, 'r', encoding='utf-8') as f:
        discovered = json.load(f)

    categories: Dict[str, Dict[str, Any]] = discovered.get('categories', {})

    extractor = ProductExtractor()

    all_products: Dict[str, List[Dict[str, Any]]] = {}

    async with aiohttp.ClientSession(headers={
        'User-Agent': 'Mozilla/5.0 (compatible; BrandTreeAutoCrawler/1.0)'
    }) as session:
        for cat_name, cat in categories.items():
            cat_url = cat.get('url')
            if not cat_url:
                continue
            products = await crawl_category_for_products(session, extractor, cat_url)
            all_products[cat_name] = products

    # Save raw products by category
    products_path = output_dir / 'autocrawled_products.json'
    with open(products_path, 'w', encoding='utf-8') as f:
        json.dump(all_products, f, indent=2, ensure_ascii=False)

    # Optionally merge into discovered tree under a new key
    merged = dict(discovered)
    merged['autocrawled'] = {
        'fetched_at': __import__('datetime').datetime.utcnow().isoformat() + 'Z',
        'products_by_category': all_products,
    }

    updated_path = output_dir / 'updated_discovered_brand_tree.json'
    with open(updated_path, 'w', encoding='utf-8') as f:
        json.dump(merged, f, indent=2, ensure_ascii=False)

    print(f"Saved: {products_path}")
    print(f"Saved: {updated_path}")


if __name__ == '__main__':
    asyncio.run(main())


