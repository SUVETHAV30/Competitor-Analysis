import json
from typing import List, Dict, Optional, Any
from bs4 import BeautifulSoup


class JsonLdExtractor:
    """Extract and parse JSON-LD structured data"""
    
    @staticmethod
    def extract_json_ld(html: str) -> List[Dict[str, Any]]:
        """Extract all JSON-LD scripts from HTML"""
        soup = BeautifulSoup(html, 'html.parser')
        jsonld_data = []
        
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                text = script.string
                if not text:
                    continue
                
                # Clean up the JSON string
                text = text.strip()
                if not text:
                    continue
                
                data = json.loads(text)
                jsonld_data.append(data)
            except json.JSONDecodeError:
                continue
            except Exception:
                continue
        
        return jsonld_data
    
    @staticmethod
    def find_products(jsonld_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Find all Product entities in JSON-LD data"""
        products = []
        
        for entry in jsonld_list:
            if isinstance(entry, list):
                for item in entry:
                    if JsonLdExtractor._is_product(item):
                        products.append(item)
            elif isinstance(entry, dict):
                if JsonLdExtractor._is_product(entry):
                    products.append(entry)
                elif '@graph' in entry and isinstance(entry['@graph'], list):
                    for item in entry['@graph']:
                        if JsonLdExtractor._is_product(item):
                            products.append(item)
        
        return products
    
    @staticmethod
    def _is_product(item: Dict[str, Any]) -> bool:
        """Check if an item is a Product type"""
        if not isinstance(item, dict):
            return False
        
        item_type = item.get('@type', '')
        if isinstance(item_type, list):
            return 'Product' in item_type
        return item_type == 'Product'
    
    @staticmethod
    def extract_product_fields(product: Dict[str, Any]) -> Dict[str, Any]:
        """Extract standard fields from a Product JSON-LD object"""
        result = {}
        
        # Basic fields
        result['name'] = product.get('name')
        result['description'] = product.get('description')
        result['sku'] = product.get('sku')
        result['gtin'] = product.get('gtin') or product.get('gtin13') or product.get('gtin12')
        
        # Brand
        brand = product.get('brand')
        if isinstance(brand, dict):
            result['brand'] = brand.get('name')
        elif isinstance(brand, str):
            result['brand'] = brand
        
        # Images
        images = product.get('image', [])
        if isinstance(images, str):
            images = [images]
        result['images'] = images
        
        # Offers/Price
        offers = product.get('offers', {})
        if isinstance(offers, list):
            offers = offers[0] if offers else {}
        
        if offers:
            result['price'] = offers.get('price')
            result['currency'] = offers.get('priceCurrency')
            result['availability'] = offers.get('availability')
        
        # Categories
        category = product.get('category')
        if category:
            result['category'] = category
        
        return result
