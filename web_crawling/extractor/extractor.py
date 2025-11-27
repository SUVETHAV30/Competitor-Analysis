import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from typing import Dict, List, Optional, Any
from .jsonld_utils import JsonLdExtractor


class ProductExtractor:
    """Extract product information from HTML pages"""
    
    # Price patterns for different currencies
    PRICE_PATTERNS = [
        r'\$\s*[\d,]+(?:\.\d{2})?',  # USD
        r'€\s*[\d,]+(?:\.\d{2})?',  # EUR
        r'£\s*[\d,]+(?:\.\d{2})?',  # GBP
        r'₹\s*[\d,]+(?:\.\d{2})?',  # INR
        r'Rs\.?\s*[\d,]+(?:\.\d{2})?',  # INR alternative
    ]
    
    # Indicators that a page is a product page
    PRODUCT_INDICATORS = {
        'add_to_cart': r'add.to.cart|addtocart|add-to-cart',
        'buy_now': r'buy.now|buynow|purchase',
        'price_class': r'price|cost|amount',
        'product_class': r'product|item|pdp',
        'sku_pattern': r'sku|item.?number|product.?id',
    }
    
    def __init__(self):
        self.jsonld_extractor = JsonLdExtractor()
    
    def is_product_page(self, html: str, url: str) -> tuple[bool, float]:
        """Determine if a page is a product page and return confidence score"""
        soup = BeautifulSoup(html, 'html.parser')
        score = 0.0
        max_score = 10.0
        
        # Check for JSON-LD Product
        jsonld_data = self.jsonld_extractor.extract_json_ld(html)
        products = self.jsonld_extractor.find_products(jsonld_data)
        if products:
            score += 4.0
        
        # Check for add to cart buttons
        text_content = soup.get_text(' ', strip=True).lower()
        html_content = str(soup).lower()
        
        if re.search(self.PRODUCT_INDICATORS['add_to_cart'], html_content):
            score += 2.0
        
        # Check for price patterns
        for pattern in self.PRICE_PATTERNS:
            if re.search(pattern, text_content):
                score += 1.5
                break
        
        # Check for product-related classes/IDs
        for element in soup.find_all(['div', 'section', 'main']):
            classes = ' '.join(element.get('class', []))
            element_id = element.get('id', '')
            combined = (classes + ' ' + element_id).lower()
            
            if re.search(self.PRODUCT_INDICATORS['product_class'], combined):
                score += 1.0
                break
        
        # Check URL pattern
        if re.search(r'/product/|/p/|/item/', url.lower()):
            score += 1.5
        
        is_product = score >= 3.0
        confidence = min(score / max_score, 1.0)
        
        return is_product, confidence
    
    def extract_product_data(self, html: str, url: str) -> Dict[str, Any]:
        """Extract product data from HTML"""
        soup = BeautifulSoup(html, 'html.parser')
        
        # Try JSON-LD first
        jsonld_data = self.jsonld_extractor.extract_json_ld(html)
        products = self.jsonld_extractor.find_products(jsonld_data)
        
        if products:
            # Use the first product found
            product_data = self.jsonld_extractor.extract_product_fields(products[0])
            product_data['source'] = 'jsonld'
        else:
            # Fall back to heuristic extraction
            product_data = self._extract_heuristic(soup, url)
            product_data['source'] = 'heuristic'
        
        # Always add source URL
        product_data['source_url'] = url
        
        # Normalize and resolve relative URLs in images
        if product_data.get('images'):
            normalized_images = []
            for img in product_data['images']:
                if isinstance(img, str):
                    normalized_images.append({
                        'url': urljoin(url, img),
                        'alt': None,
                        'is_primary': False
                    })
                elif isinstance(img, dict):
                    normalized_images.append({
                        'url': urljoin(url, img.get('url', img.get('src', ''))),
                        'alt': img.get('alt'),
                        'is_primary': img.get('is_primary', False)
                    })
            product_data['images'] = normalized_images
        
        return product_data
    
    def _extract_heuristic(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Heuristic extraction when JSON-LD is not available"""
        data = {}
        
        # Title - try h1 first, then title tag
        title_elem = soup.find('h1')
        if not title_elem:
            title_elem = soup.find('title')
        data['name'] = title_elem.get_text(strip=True) if title_elem else None
        
        # Description - try meta description
        desc_meta = soup.find('meta', attrs={'name': 'description'}) or \
                   soup.find('meta', attrs={'property': 'og:description'})
        data['description'] = desc_meta.get('content') if desc_meta else None
        
        # Price - search for price patterns
        text_content = soup.get_text(' ', strip=True)
        for pattern in self.PRICE_PATTERNS:
            match = re.search(pattern, text_content)
            if match:
                data['price'] = match.group(0).strip()
                break
        
        # Brand - try meta tags and common patterns
        brand = None
        brand_meta = soup.find('meta', attrs={'property': 'og:site_name'}) or \
                    soup.find('meta', attrs={'name': 'brand'}) or \
                    soup.find('meta', attrs={'name': 'author'})
        
        if brand_meta:
            brand = brand_meta.get('content')
        
        # Try to find brand in breadcrumbs or title
        if not brand:
            breadcrumbs = soup.find(['nav', 'ol', 'ul'], class_=re.compile(r'breadcrumb', re.I))
            if breadcrumbs:
                links = breadcrumbs.find_all('a')
                if links:
                    brand = links[0].get_text(strip=True)  # Often the first breadcrumb is brand
        
        data['brand'] = brand
        
        # Images - look for product images
        images = []
        
        # Try og:image first
        og_image = soup.find('meta', attrs={'property': 'og:image'})
        if og_image and og_image.get('content'):
            images.append({
                'url': og_image['content'],
                'alt': None,
                'is_primary': True
            })
        
        # Find other images
        for img in soup.find_all('img'):
            src = img.get('src') or img.get('data-src')
            if not src:
                continue
            
            alt = img.get('alt', '')
            
            # Skip obviously non-product images
            if any(skip in src.lower() for skip in ['logo', 'icon', 'banner', 'header']):
                continue
            
            images.append({
                'url': src,
                'alt': alt,
                'is_primary': False
            })
        
        data['images'] = images[:10]  # Limit to first 10 images
        
        return data
