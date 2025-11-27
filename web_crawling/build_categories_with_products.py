import json
from pathlib import Path
from typing import Any, Dict, List


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    source_path = repo_root / 'web_crawling' / 'discovered_brand_tree.json'
    output_dir = repo_root / 'web_crawling' / 'data'
    output_dir.mkdir(parents=True, exist_ok=True)
    

    with open(source_path, 'r', encoding='utf-8') as f:
        tree: Dict[str, Any] = json.load(f)

    categories: Dict[str, Dict[str, Any]] = tree.get('categories', {}) or {}
    products: List[Dict[str, Any]] = tree.get('products', []) or []

    # Build mapping of category name -> list of product names
    category_to_products: Dict[str, List[str]] = {cat_name: [] for cat_name in categories.keys()}

    for p in products:
        # Try several potential fields that might indicate category
        cat_name = p.get('category') or p.get('Category')
        name = p.get('name') or p.get('Product Name') or p.get('title')
        
        if not name:
            continue
        if isinstance(cat_name, list):
            for c in cat_name:
                if isinstance(c, str):
                    category_to_products.setdefault(c, []).append(name)
        elif isinstance(cat_name, str):
            category_to_products.setdefault(cat_name, []).append(name)

    # Remove duplicates while preserving order
    for cat, names in list(category_to_products.items()):
        seen = set()
        deduped: List[str] = []
        for n in names:
            if n not in seen:
                seen.add(n)
                deduped.append(n)
        category_to_products[cat] = deduped

    # Create compact output of categories with product names
    categories_with_products: Dict[str, Dict[str, Any]] = {}
    for cat_name, cat_data in categories.items():
        categories_with_products[cat_name] = {
            'url': cat_data.get('url'),
            'product_names': category_to_products.get(cat_name, []),
        }

    # Save compact mapping
    compact_path = output_dir / 'categories_with_products.json'
    with open(compact_path, 'w', encoding='utf-8') as f:
        json.dump(categories_with_products, f, indent=2, ensure_ascii=False)

    # Also embed product_names into the original category objects
    embedded_tree = dict(tree)
    embedded_categories: Dict[str, Dict[str, Any]] = {}
    for cat_name, cat_data in categories.items():
        new_cat = dict(cat_data)
        new_cat['product_names'] = category_to_products.get(cat_name, [])
        embedded_categories[cat_name] = new_cat
    embedded_tree['categories'] = embedded_categories

    embedded_path = output_dir / 'discovered_tree_with_category_products.json'
    with open(embedded_path, 'w', encoding='utf-8') as f:
        json.dump(embedded_tree, f, indent=2, ensure_ascii=False)

    print(f"Saved: {compact_path}")
    print(f"Saved: {embedded_path}")


if __name__ == '__main__':
    main()



