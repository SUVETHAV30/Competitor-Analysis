#!/usr/bin/env python3
"""
Dynamic Brand Tree Web Crawler
Automatically discovers and builds brand tree from any website URL
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urljoin, urlparse, parse_qs
from dataclasses import dataclass, field
from typing import List, Dict, Set, Optional, Any
import matplotlib.pyplot as plt
import networkx as nx
from collections import defaultdict, Counter
import pandas as pd
from datetime import datetime
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class Product:
    """Dynamic product data structure"""
    name: str
    price: str = ""
    url: str = ""
    description: str = ""
    category: str = ""
    subcategory: str = ""
    brand: str = ""
    availability: str = ""
    rating: str = ""
    reviews_count: str = ""
    images: List[str] = field(default_factory=list)
    attributes: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class Category:
    """Dynamic category structure"""
    name: str
    level: int
    url: str = ""
    parent: Optional[str] = None
    children: Set[str] = field(default_factory=set)
    products: List[Product] = field(default_factory=list)
    description: str = ""
    product_count: int = 0
    subcategories: Set[str] = field(default_factory=set)
    keywords: Set[str] = field(default_factory=set)
    metadata: Dict[str, Any] = field(default_factory=dict)

class DynamicBrandTreeCrawler:
    """Advanced web crawler that automatically discovers brand tree structure"""
    
    def __init__(self, base_url: str, delay: float = 1.0, max_depth: int = 4, max_pages: int = 100):
        self.base_url = base_url.rstrip('/')
        self.domain = urlparse(base_url).netloc
        self.delay = delay
        self.max_depth = max_depth
        self.max_pages = max_pages
        
        # Initialize session with headers
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Data structures
        self.visited_urls: Set[str] = set()
        self.discovered_urls: Set[str] = set()
        self.categories: Dict[str, Category] = {}
        self.products: List[Product] = []
        self.navigation_patterns: Dict[str, int] = defaultdict(int)
        self.brand_info: Dict[str, Any] = {}
        
        # Pattern recognition
        self.category_indicators = {
            'url_patterns': [
                r'/categor(y|ies)', r'/collection', r'/shop', r'/browse', r'/department',
                r'/section', r'/line', r'/range', r'/series', r'/type'
            ],
            'class_patterns': [
                r'categor', r'collection', r'navigation', r'menu', r'nav',
                r'product-grid', r'listing', r'browse', r'shop'
            ],
            'text_patterns': [
                'category', 'collection', 'shop', 'browse', 'all', 'view all',
                'products', 'items', 'range', 'line', 'series'
            ]
        }
        
        self.product_indicators = {
            'url_patterns': [
                r'/product', r'/item', r'/p/', r'/detail', r'/-p-', r'/dp/'
            ],
            'class_patterns': [
                r'product', r'item', r'listing', r'card', r'tile'
            ]
        }
    
    def crawl_website(self, start_url: str = None) -> Dict[str, Category]:
        """Main crawling method that discovers the complete brand tree"""
        if start_url is None:
            start_url = self.base_url
        
        logger.info(f"🚀 Starting brand tree discovery for: {self.domain}")
        
        # Phase 1: Discover site structure and navigation
        self._discover_site_structure(start_url)
        
        # Phase 2: Extract brand information
        self._extract_brand_info(start_url)
        
        # Phase 3: Discover and categorize URLs
        self._discover_category_urls()
        
        # Phase 4: Crawl category pages
        self._crawl_categories()
        
        # Phase 5: Crawl product pages
        self._crawl_products()
        
        # Phase 6: Build hierarchical structure
        self._build_hierarchy()
        
        # Phase 7: Analyze and organize
        self._analyze_and_organize()
        
        logger.info(f"✅ Crawling complete! Found {len(self.categories)} categories and {len(self.products)} products")
        return self.categories
    
    def _discover_site_structure(self, start_url: str):
        """Discover the overall site structure and navigation patterns"""
        logger.info("🔍 Discovering site structure...")
        
        soup = self._get_soup(start_url)
        if not soup:
            return
        
        # Find navigation elements
        nav_elements = soup.find_all(['nav', 'ul', 'div'], class_=re.compile(r'nav|menu|header|main', re.I))
        
        for nav in nav_elements:
            links = nav.find_all('a', href=True)
            for link in links:
                href = link.get('href')
                text = link.get_text(strip=True)
                
                if self._is_valid_url(href):
                    full_url = urljoin(self.base_url, href)
                    self.discovered_urls.add(full_url)
                    
                    # Analyze navigation patterns
                    if any(pattern in href.lower() for pattern in ['category', 'collection', 'shop', 'product']):
                        self.navigation_patterns[text.lower()] += 1
    
    def _extract_brand_info(self, start_url: str):
        """Extract brand information from the main page"""
        logger.info("🏷️ Extracting brand information...")
        
        soup = self._get_soup(start_url)
        if not soup:
            return
        
        # Extract brand name
        brand_name = ""
        title_tag = soup.find('title')
        if title_tag:
            title_text = title_tag.get_text()
            brand_name = title_text.split('-')[0].strip() if '-' in title_text else title_text.split('|')[0].strip()
        
        # Extract meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        description = meta_desc.get('content', '') if meta_desc else ''
        
        # Extract logo and brand elements
        logo_elements = soup.find_all(['img', 'div'], class_=re.compile(r'logo|brand', re.I))
        
        self.brand_info = {
            'name': brand_name,
            'domain': self.domain,
            'description': description,
            'url': start_url,
            'discovered_at': datetime.now().isoformat()
        }
    
    def _discover_category_urls(self):
        """Discover URLs that likely contain categories"""
        logger.info("📂 Discovering category URLs...")
        
        category_urls = set()
        
        # Analyze discovered URLs for category patterns
        for url in list(self.discovered_urls)[:50]:  # Limit initial discovery
            if self._is_category_url(url):
                category_urls.add(url)
        
        # Crawl a few key pages to find more categories
        key_pages = [
            f"{self.base_url}/",
            f"{self.base_url}/categories",
            f"{self.base_url}/collections", 
            f"{self.base_url}/shop",
            f"{self.base_url}/products",
            f"{self.base_url}/browse"
        ]
        
        for page_url in key_pages:
            if len(category_urls) >= 20:  # Reasonable limit
                break
                
            soup = self._get_soup(page_url)
            if soup:
                # Look for category links
                links = soup.find_all('a', href=True)
                for link in links:
                    href = link.get('href')
                    if href and self._is_category_url(href):
                        full_url = urljoin(self.base_url, href)
                        category_urls.add(full_url)
                        
                        if len(category_urls) >= 30:
                            break
        
        self.discovered_urls.update(category_urls)
        logger.info(f"Found {len(category_urls)} potential category URLs")
    
    def _crawl_categories(self):
        """Crawl discovered category pages"""
        logger.info("🗂️ Crawling category pages...")
        
        category_urls = [url for url in self.discovered_urls if self._is_category_url(url)]
        
        for url in category_urls[:self.max_pages//2]:  # Limit category crawling
            if url in self.visited_urls:
                continue
                
            soup = self._get_soup(url)
            if not soup:
                continue
            
            category = self._extract_category_info(url, soup)
            if category:
                self.categories[category.name] = category
                
                # Extract products from category page
                products = self._extract_products_from_page(soup, url)
                category.products.extend(products)
                self.products.extend(products)
    
    def _crawl_products(self):
        """Crawl individual product pages for detailed information"""
        logger.info("🛍️ Crawling product pages...")
        
        product_urls = [url for url in self.discovered_urls if self._is_product_url(url)]
        
        # Limit product page crawling
        for url in product_urls[:self.max_pages//3]:
            if url in self.visited_urls:
                continue
                
            soup = self._get_soup(url)
            if not soup:
                continue
            
            product = self._extract_detailed_product_info(url, soup)
            if product:
                self.products.append(product)
    
    def _extract_category_info(self, url: str, soup: BeautifulSoup) -> Optional[Category]:
        """Extract category information from a page"""
        try:
            # Extract category name
            name = self._extract_category_name(soup, url)
            if not name:
                return None
            
            # Extract description
            description = self._extract_category_description(soup)
            
            # Count products on page
            product_elements = soup.find_all(['div', 'article', 'li'], class_=re.compile(r'product|item', re.I))
            product_count = len(product_elements)
            
            # Extract keywords from content
            keywords = self._extract_keywords(soup)
            
            category = Category(
                name=name,
                level=self._determine_category_level(url, name),
                url=url,
                description=description,
                product_count=product_count,
                keywords=keywords
            )
            
            return category
            
        except Exception as e:
            logger.error(f"Error extracting category from {url}: {e}")
            return None
    
    def _extract_products_from_page(self, soup: BeautifulSoup, page_url: str) -> List[Product]:
        """Extract product information from any page"""
        products = []
        
        # Find product containers
        product_selectors = [
            {'class': re.compile(r'product', re.I)},
            {'class': re.compile(r'item', re.I)},
            {'class': re.compile(r'card', re.I)},
            {'data-product': True},
            {'itemtype': re.compile(r'Product', re.I)}
        ]
        
        product_elements = []
        for selector in product_selectors:
            elements = soup.find_all(['div', 'article', 'li'], selector)
            product_elements.extend(elements)
        
        # Remove duplicates
        seen_elements = set()
        unique_elements = []
        for elem in product_elements:
            elem_hash = hashlib.md5(str(elem)[:200].encode()).hexdigest()
            if elem_hash not in seen_elements:
                seen_elements.add(elem_hash)
                unique_elements.append(elem)
        
        for element in unique_elements[:20]:  # Limit per page
            product = self._extract_product_from_element(element, page_url)
            if product and product.name:
                products.append(product)
        
        return products
    
    def _extract_product_from_element(self, element: BeautifulSoup, page_url: str) -> Optional[Product]:
        """Extract product information from a single element"""
        try:
            # Extract product name
            name_selectors = [
                {'class': re.compile(r'title|name|product.*name', re.I)},
                {'itemprop': 'name'},
                'h1', 'h2', 'h3', 'h4'
            ]
            
            name = ""
            for selector in name_selectors:
                if isinstance(selector, dict):
                    name_elem = element.find(['h1', 'h2', 'h3', 'h4', 'span', 'div', 'a'], selector)
                else:
                    name_elem = element.find(selector)
                
                if name_elem:
                    name = name_elem.get_text(strip=True)
                    break
            
            if not name:
                # Try finding any link with text
                link = element.find('a')
                if link:
                    name = link.get_text(strip=True)
            
            if not name or len(name) < 3:
                return None
            
            # Extract price
            price_selectors = [
                {'class': re.compile(r'price|cost|amount', re.I)},
                {'itemprop': 'price'}
            ]
            
            price = ""
            for selector in price_selectors:
                price_elem = element.find(['span', 'div', 'p'], selector)
                if price_elem:
                    price = price_elem.get_text(strip=True)
                    break
            
            # Extract URL
            product_url = ""
            link_elem = element.find('a', href=True)
            if link_elem:
                product_url = urljoin(self.base_url, link_elem.get('href'))
                self.discovered_urls.add(product_url)
            
            # Extract description
            desc_elem = element.find(['p', 'div'], class_=re.compile(r'desc|summary', re.I))
            description = desc_elem.get_text(strip=True)[:200] if desc_elem else ""
            
            # Extract images
            img_elements = element.find_all('img')
            images = []
            for img in img_elements[:3]:  # Limit images
                src = img.get('src') or img.get('data-src') or img.get('data-lazy-src')
                if src:
                    images.append(urljoin(self.base_url, src))
            
            # Extract additional attributes
            attributes = {}
            
            # Look for rating
            rating_elem = element.find(['span', 'div'], class_=re.compile(r'rating|star', re.I))
            if rating_elem:
                attributes['rating'] = rating_elem.get_text(strip=True)
            
            # Look for availability
            avail_elem = element.find(['span', 'div'], class_=re.compile(r'stock|availab', re.I))
            if avail_elem:
                attributes['availability'] = avail_elem.get_text(strip=True)
            
            product = Product(
                name=name,
                price=price,
                url=product_url,
                description=description,
                images=images,
                attributes=attributes,
                metadata={'found_on': page_url, 'extracted_at': datetime.now().isoformat()}
            )
            
            return product
            
        except Exception as e:
            logger.error(f"Error extracting product: {e}")
            return None
    
    def _extract_detailed_product_info(self, url: str, soup: BeautifulSoup) -> Optional[Product]:
        """Extract detailed product information from product page"""
        try:
            # Extract comprehensive product details
            name = self._extract_text_by_selectors(soup, [
                {'class': re.compile(r'product.*title|title|name', re.I)},
                {'itemprop': 'name'},
                'h1'
            ])
            
            if not name:
                return None
            
            price = self._extract_text_by_selectors(soup, [
                {'class': re.compile(r'price|cost', re.I)},
                {'itemprop': 'price'}
            ])
            
            description = self._extract_text_by_selectors(soup, [
                {'class': re.compile(r'description|summary|detail', re.I)},
                {'itemprop': 'description'}
            ])
            
            # Extract brand
            brand = self._extract_text_by_selectors(soup, [
                {'class': re.compile(r'brand', re.I)},
                {'itemprop': 'brand'}
            ])
            
            # Extract images
            img_elements = soup.find_all('img')
            images = []
            for img in img_elements:
                src = img.get('src') or img.get('data-src')
                if src and any(keyword in src.lower() for keyword in ['product', 'item', 'image']):
                    images.append(urljoin(self.base_url, src))
            
            product = Product(
                name=name,
                price=price,
                url=url,
                description=description[:300] if description else "",
                brand=brand or self.brand_info.get('name', ''),
                images=images[:5],
                metadata={'detailed': True, 'extracted_at': datetime.now().isoformat()}
            )
            
            return product
            
        except Exception as e:
            logger.error(f"Error extracting detailed product from {url}: {e}")
            return None
    
    def _build_hierarchy(self):
        """Build hierarchical category structure"""
        logger.info("🌳 Building category hierarchy...")
        
        # Analyze URLs to determine hierarchy
        for category in self.categories.values():
            url_parts = category.url.split('/')
            
            # Try to find parent categories
            for other_category in self.categories.values():
                if other_category == category:
                    continue
                
                # Check if this category is a parent
                if (category.url.startswith(other_category.url) and 
                    category.url != other_category.url):
                    category.parent = other_category.name
                    other_category.children.add(category.name)
                    category.level = other_category.level + 1
        
        # Assign products to appropriate categories
        for product in self.products:
            best_category = self._find_best_category_for_product(product)
            if best_category:
                product.category = best_category.name
                if best_category.name not in [p.category for p in best_category.products]:
                    best_category.products.append(product)
    
    def _analyze_and_organize(self):
        """Final analysis and organization of the brand tree"""
        logger.info("📊 Analyzing and organizing brand tree...")
        
        # Categorize products using ML-like approach
        self._auto_categorize_products()
        
        # Clean up categories
        self._clean_categories()
        
        # Generate insights
        self._generate_insights()
    
    def _auto_categorize_products(self):
        """Automatically categorize products based on names and descriptions"""
        # Common category keywords
        category_keywords = {
            'Electronics': ['phone', 'laptop', 'tablet', 'computer', 'electronic', 'tech'],
            'Clothing': ['shirt', 'dress', 'pants', 'jacket', 'apparel', 'clothing', 'wear'],
            'Beauty': ['skincare', 'makeup', 'cosmetic', 'beauty', 'cream', 'serum', 'cleanser'],
            'Home': ['furniture', 'decor', 'home', 'kitchen', 'bedroom', 'living'],
            'Sports': ['fitness', 'gym', 'sport', 'athletic', 'exercise', 'outdoor'],
            'Books': ['book', 'novel', 'guide', 'manual', 'literature'],
            'Toys': ['toy', 'game', 'puzzle', 'doll', 'action figure'],
            'Food': ['food', 'snack', 'beverage', 'drink', 'organic', 'nutrition']
        }
        
        for product in self.products:
            if not product.category:
                text_to_analyze = (product.name + ' ' + product.description).lower()
                
                best_category = None
                max_matches = 0
                
                for category, keywords in category_keywords.items():
                    matches = sum(1 for keyword in keywords if keyword in text_to_analyze)
                    if matches > max_matches:
                        max_matches = matches
                        best_category = category
                
                if best_category and max_matches > 0:
                    product.category = best_category
    
    # Utility methods
    def _get_soup(self, url: str) -> Optional[BeautifulSoup]:
        """Get BeautifulSoup object for URL with error handling"""
        try:
            if url in self.visited_urls or len(self.visited_urls) >= self.max_pages:
                return None
            
            logger.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            self.visited_urls.add(url)
            time.sleep(self.delay)
            
            return BeautifulSoup(response.content, 'html.parser')
            
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None
    
    def _is_valid_url(self, href: str) -> bool:
        """Check if URL is valid for crawling"""
        if not href:
            return False
        
        # Skip certain file types and external links
        skip_patterns = [
            r'\.(css|js|jpg|jpeg|png|gif|pdf|zip|doc|docx)$',
            r'mailto:', r'tel:', r'#', r'javascript:'
        ]
        
        if any(re.search(pattern, href, re.I) for pattern in skip_patterns):
            return False
        
        # Check if it's from the same domain
        if href.startswith('http'):
            return urlparse(href).netloc == self.domain
        
        return True
    
    def _is_category_url(self, url: str) -> bool:
        """Determine if URL is likely a category page"""
        url_lower = url.lower()
        return any(re.search(pattern, url_lower) for pattern in self.category_indicators['url_patterns'])
    
    def _is_product_url(self, url: str) -> bool:
        """Determine if URL is likely a product page"""
        url_lower = url.lower()
        return any(re.search(pattern, url_lower) for pattern in self.product_indicators['url_patterns'])
    
    def _extract_category_name(self, soup: BeautifulSoup, url: str) -> str:
        """Extract category name from page"""
        # Try various methods to get category name
        selectors = [
            'h1', 
            {'class': re.compile(r'title|heading|category', re.I)},
            {'class': re.compile(r'page.*title', re.I)}
        ]
        
        for selector in selectors:
            if isinstance(selector, dict):
                elem = soup.find(['h1', 'h2', 'div', 'span'], selector)
            else:
                elem = soup.find(selector)
            
            if elem:
                text = elem.get_text(strip=True)
                if text and len(text) < 100:  # Reasonable length
                    return text
        
        # Fallback to URL analysis
        url_parts = url.split('/')
        for part in reversed(url_parts):
            if part and part not in ['www', 'com', 'html', 'index']:
                return part.replace('-', ' ').replace('_', ' ').title()
        
        return "Unknown Category"
    
    def _extract_category_description(self, soup: BeautifulSoup) -> str:
        """Extract category description"""
        desc_selectors = [
            {'class': re.compile(r'description|summary|intro', re.I)},
            {'class': re.compile(r'category.*desc', re.I)}
        ]
        
        for selector in desc_selectors:
            elem = soup.find(['p', 'div'], selector)
            if elem:
                return elem.get_text(strip=True)[:300]
        
        return ""
    
    def _determine_category_level(self, url: str, name: str) -> int:
        """Determine the hierarchical level of a category"""
        url_depth = len([part for part in url.split('/') if part and part not in ['http:', 'https:', '']])
        
        # Adjust level based on URL structure
        if url_depth <= 3:
            return 1
        elif url_depth <= 4:
            return 2
        else:
            return 3
    
    def _extract_keywords(self, soup: BeautifulSoup) -> Set[str]:
        """Extract relevant keywords from page content"""
        keywords = set()
        
        # Get text content
        text_content = soup.get_text().lower()
        
        # Extract common e-commerce keywords
        common_keywords = [
            'sale', 'discount', 'offer', 'deal', 'price', 'buy', 'shop',
            'new', 'popular', 'trending', 'bestseller', 'featured'
        ]
        
        for keyword in common_keywords:
            if keyword in text_content:
                keywords.add(keyword)
        
        return keywords
    
    def _extract_text_by_selectors(self, soup: BeautifulSoup, selectors: List) -> str:
        """Extract text using multiple selectors"""
        for selector in selectors:
            if isinstance(selector, dict):
                elem = soup.find(['h1', 'h2', 'h3', 'span', 'div', 'p'], selector)
            else:
                elem = soup.find(selector)
            
            if elem:
                text = elem.get_text(strip=True)
                if text:
                    return text
        
        return ""
    
    def _find_best_category_for_product(self, product: Product) -> Optional[Category]:
        """Find the most appropriate category for a product"""
        if not self.categories:
            return None
        
        # Try to match by URL first
        for category in self.categories.values():
            if product.url and category.url in product.url:
                return category
        
        # Try to match by keywords
        product_text = (product.name + ' ' + product.description).lower()
        
        best_category = None
        max_keyword_matches = 0
        
        for category in self.categories.values():
            matches = sum(1 for keyword in category.keywords if keyword in product_text)
            if matches > max_keyword_matches:
                max_keyword_matches = matches
                best_category = category
        
        return best_category
    
    def _clean_categories(self):
        """Clean up and merge similar categories"""
        # Remove categories with very few products
        categories_to_remove = []
        for name, category in self.categories.items():
            if len(category.products) == 0 and len(category.children) == 0:
                categories_to_remove.append(name)
        
        for name in categories_to_remove:
            del self.categories[name]
    
    def _generate_insights(self):
        """Generate insights about the discovered brand tree"""
        insights = {
            'total_categories': len(self.categories),
            'total_products': len(self.products),
            'categories_by_level': defaultdict(int),
            'products_by_category': defaultdict(int),
            'top_categories': [],
            'discovery_stats': {
                'urls_visited': len(self.visited_urls),
                'urls_discovered': len(self.discovered_urls)
            }
        }
        
        for category in self.categories.values():
            insights['categories_by_level'][f"Level {category.level}"] += 1
            insights['products_by_category'][category.name] = len(category.products)
        
        # Top categories by product count
        insights['top_categories'] = sorted(
            insights['products_by_category'].items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:10]
        
        self.brand_info['insights'] = insights
    
    def print_brand_tree(self):
        """Print the discovered brand tree structure"""
        print(f"\n🌳 DISCOVERED BRAND TREE FOR: {self.brand_info.get('name', 'Unknown Brand')}")
        print("=" * 70)
        
        # Print brand info
        print(f"🏢 Brand: {self.brand_info.get('name', 'Unknown')}")
        print(f"🌐 Domain: {self.domain}")
        print(f"📊 Categories: {len(self.categories)}")
        print(f"🛍️  Products: {len(self.products)}")
        
        # Print category hierarchy
        print(f"\n📂 CATEGORY STRUCTURE:")
        print("-" * 40)
        
        # Group categories by level
        categories_by_level = defaultdict(list)
        for category in self.categories.values():
            categories_by_level[category.level].append(category)
        
        for level in sorted(categories_by_level.keys()):
            categories = sorted(categories_by_level[level], key=lambda x: len(x.products), reverse=True)
            
            for category in categories:
                indent = "  " * level
                connector = "├─" if level > 0 else "🏛️"
                
                print(f"{indent}{connector} {category.name}")
                print(f"{indent}   📦 {len(category.products)} products")
                if category.url:
                    print(f"{indent}   🔗 {category.url}")
                
                # Show top products
                if category.products:
                    top_products = category.products[:3]
                    for product in top_products:
                        print(f"{indent}     • {product.name} ({product.price})")
                    
                    if len(category.products) > 3:
                        print(f"{indent}     ... and {len(category.products) - 3} more")
    
    def export_to_json(self, filename: str = "discovered_brand_tree.json"):
        """Export discovered brand tree to JSON"""
        export_data = {
            "brand_info": self.brand_info,
            "categories": {},
            "products": [],
            "metadata": {
                "crawled_at": datetime.now().isoformat(),
                "total_categories": len(self.categories),
                "total_products": len(self.products),
                "urls_visited": len(self.visited_urls),
                "base_url": self.base_url
            }
        }
        
        # Export categories
        for name, category in self.categories.items():
            export_data["categories"][name] = {
                "name": category.name,
                "level": category.level,
                "url": category.url,
                "parent": category.parent,
                "children": list(category.children),
                "description": category.description,
                "product_count": len(category.products),
                "keywords": list(category.keywords),
                "metadata": category.metadata
            }
        
        # Export products
        for product in self.products:
            export_data["products"].append({
                "name": product.name,
                "price": product.price,
                "url": product.url,
                "description": product.description,
                "category": product.category,
                "subcategory": product.subcategory,
                "brand": product.brand,
                "availability": product.availability,
                "rating": product.rating,
                "images": product.images,
                "attributes": product.attributes,
                "metadata": product.metadata
            })
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Brand tree exported to {filename}")
    
    def create_visualization(self, save_path: str = "brand_tree_visualization.png"):
        """Create a visual representation of the discovered brand tree"""
        if not self.categories:
            print("❌ No categories to visualize")
            return
        
        # Create network graph
        G = nx.DiGraph()
        
        # Add nodes
        for name, category in self.categories.items():
            G.add_node(name, 
                      level=category.level, 
                      products=len(category.products),
                      url=category.url)
            
            # Add edges to children
            for child in category.children:
                if child in self.categories:
                    G.add_edge(name, child)
        
        # Create visualization
        plt.figure(figsize=(15, 10))
        
        # Use hierarchical layout
        pos = {}
        level_nodes = defaultdict(list)
        
        # Group nodes by level
        for node, data in G.nodes(data=True):
            level_nodes[data['level']].append(node)
        
        # Position nodes
        y_offset = 0
        for level in sorted(level_nodes.keys()):
            nodes = level_nodes[level]
            x_spacing = 2.0
            x_start = -(len(nodes) - 1) * x_spacing / 2
            
            for i, node in enumerate(nodes):
                pos[node] = (x_start + i * x_spacing, -level * 2)
        
        # Draw nodes with different colors by level
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
        
        for level in level_nodes.keys():
            nodes = level_nodes[level]
            node_colors = [colors[level % len(colors)]] * len(nodes)
            node_sizes = [G.nodes[node]['products'] * 100 + 500 for node in nodes]
            
            nx.draw_networkx_nodes(G, pos, nodelist=nodes, 
                                 node_color=node_colors, 
                                 node_size=node_sizes, 
                                 alpha=0.8)
        
        # Draw edges
        nx.draw_networkx_edges(G, pos, alpha=0.6, arrows=True, arrowsize=20)
        
        # Draw labels
        labels = {node: node[:20] + "..." if len(node) > 20 else node for node in G.nodes()}
        nx.draw_networkx_labels(G, pos, labels, font_size=8, font_weight='bold')
        
        plt.title(f'Brand Tree: {self.brand_info.get("name", "Unknown Brand")}', 
                 size=16, weight='bold')
        plt.axis('off')
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Visualization saved to {save_path}")
    
    def generate_report(self, filename: str = "brand_tree_report.md"):
        """Generate a comprehensive report"""
        report_lines = []
        
        # Header
        report_lines.append(f"# Brand Tree Analysis Report")
        report_lines.append(f"**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"**Website:** {self.base_url}")
        report_lines.append("")
        
        # Brand Information
        report_lines.append("## Brand Overview")
        report_lines.append(f"- **Brand Name:** {self.brand_info.get('name', 'Unknown')}")
        report_lines.append(f"- **Domain:** {self.domain}")
        report_lines.append(f"- **Description:** {self.brand_info.get('description', 'N/A')}")
        report_lines.append("")
        
        # Statistics
        insights = self.brand_info.get('insights', {})
        report_lines.append("## Discovery Statistics")
        report_lines.append(f"- **Total Categories:** {len(self.categories)}")
        report_lines.append(f"- **Total Products:** {len(self.products)}")
        report_lines.append(f"- **URLs Visited:** {len(self.visited_urls)}")
        report_lines.append(f"- **URLs Discovered:** {len(self.discovered_urls)}")
        report_lines.append("")
        
        # Category breakdown
        report_lines.append("## Category Structure")
        categories_by_level = defaultdict(list)
        for category in self.categories.values():
            categories_by_level[category.level].append(category)
        
        for level in sorted(categories_by_level.keys()):
            categories = sorted(categories_by_level[level], key=lambda x: len(x.products), reverse=True)
            report_lines.append(f"### Level {level} Categories")
            
            for category in categories:
                report_lines.append(f"- **{category.name}** ({len(category.products)} products)")
                if category.description:
                    report_lines.append(f"  - {category.description}")
                if category.url:
                    report_lines.append(f"  - URL: {category.url}")
            report_lines.append("")
        
        # Top products
        if self.products:
            report_lines.append("## Sample Products")
            sample_products = sorted(self.products, key=lambda x: len(x.name))[:10]
            
            for product in sample_products:
                report_lines.append(f"### {product.name}")
                if product.price:
                    report_lines.append(f"- **Price:** {product.price}")
                if product.category:
                    report_lines.append(f"- **Category:** {product.category}")
                if product.description:
                    report_lines.append(f"- **Description:** {product.description[:200]}...")
                if product.url:
                    report_lines.append(f"- **URL:** {product.url}")
                report_lines.append("")
        
        # Write report
        with open(filename, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))
        
        print(f"✅ Report generated: {filename}")


def main():
    """Main function to run the dynamic brand tree crawler"""
    print("🚀 Dynamic Brand Tree Crawler")
    print("=" * 50)
    
    # Get URL from user
    website_url = input("Enter the website URL to analyze: ").strip()
    
    if not website_url:
        print("❌ Please provide a valid URL")
        return
    
    if not website_url.startswith(('http://', 'https://')):
        website_url = 'https://' + website_url
    
    print(f"🎯 Target URL: {website_url}")
    
    # Initialize crawler with reasonable limits
    crawler = DynamicBrandTreeCrawler(
        base_url=website_url,
        delay=1.0,          # 1 second between requests
        max_depth=4,        # Maximum crawl depth
        max_pages=50        # Maximum pages to crawl
    )
    
    try:
        # Start crawling
        print("\n🔍 Starting brand tree discovery...")
        categories = crawler.crawl_website()
        
        # Display results
        crawler.print_brand_tree()
        
        # Generate outputs
        print(f"\n💾 Generating outputs...")
        crawler.export_to_json()
        crawler.create_visualization()
        crawler.generate_report()
        
        print(f"\n✅ Analysis complete!")
        print(f"📁 Generated files:")
        print(f"   • discovered_brand_tree.json - Complete data")
        print(f"   • brand_tree_visualization.png - Visual diagram")
        print(f"   • brand_tree_report.md - Detailed report")
        
        # Display summary
        insights = crawler.brand_info.get('insights', {})
        if insights:
            print(f"\n📊 Quick Summary:")
            print(f"   • Found {insights.get('total_categories', 0)} categories")
            print(f"   • Discovered {insights.get('total_products', 0)} products") 
            print(f"   • Visited {insights['discovery_stats']['urls_visited']} pages")
            
            top_categories = insights.get('top_categories', [])[:5]
            if top_categories:
                print(f"   • Top categories:")
                for cat_name, product_count in top_categories:
                    print(f"     - {cat_name}: {product_count} products")
        
    except KeyboardInterrupt:
        print(f"\n⏹️  Crawling stopped by user")
    except Exception as e:
        print(f"\n❌ Error during crawling: {e}")
        logger.error(f"Crawling error: {e}")
    
    print(f"\n🎉 Thank you for using Dynamic Brand Tree Crawler!")


# Example usage for different types of websites
def crawl_examples():
    """Examples of how to use the crawler for different websites"""
    
    examples = {
        "E-commerce": ["https://mykaoshop.com/pages/biore", "https://amazon.com", "https://ebay.com"],
        "Fashion": ["https://zara.com", "https://hm.com", "https://nike.com"],
        "Electronics": ["https://apple.com", "https://samsung.com", "https://bestbuy.com"],
        "Beauty": ["https://sephora.com", "https://ulta.com", "https://lorealparis.com"]
    }
    
    print("🌐 Example websites you can analyze:")
    for category, urls in examples.items():
        print(f"\n{category}:")
        for url in urls:
            print(f"  • {url}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--examples":
            crawl_examples()
        elif sys.argv[1].startswith("http"):
            # Direct URL provided
            website_url = sys.argv[1]
            crawler = DynamicBrandTreeCrawler(base_url=website_url, max_pages=30)
            categories = crawler.crawl_website()
            crawler.print_brand_tree()
            crawler.export_to_json()
            crawler.create_visualization()
            crawler.generate_report()
        else:
            print("❌ Invalid argument. Use --examples or provide a URL")
    else:
        main()