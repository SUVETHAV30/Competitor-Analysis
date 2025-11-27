import os
import time
import json
import csv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import requests
from urllib.parse import urljoin, urlparse
import re

class BrandAnalysisCrawler:
    def __init__(self, headless=True):
        self.headless = headless
        self.setup_driver()
        self.brand_data = {}
        
        # Create output directories
        os.makedirs("brand_analysis", exist_ok=True)
        os.makedirs("brand_screenshots", exist_ok=True)
        
        # Keywords to identify brand messaging sections
        self.brand_keywords = {
            'taglines': ['tagline', 'slogan', 'motto', 'catchphrase', 'brand promise'],
            'mission': ['mission', 'purpose', 'why we exist', 'our mission'],
            'vision': ['vision', 'future', 'aspiration', 'where we\'re going'],
            'values': ['values', 'beliefs', 'principles', 'what we stand for'],
            'about': ['about us', 'our story', 'who we are', 'company story', 'brand story'],
            'positioning': ['what makes us different', 'why choose us', 'our difference', 'unique'],
            'promise': ['promise', 'commitment', 'guarantee', 'we deliver']
        }
        
        # Common page URLs to check for brand messaging
        self.brand_pages = [
            '', # homepage
            '/about',
            '/about-us',
            '/our-story',
            '/mission',
            '/vision',
            '/values',
            '/why-us',
            '/company',
            '/brand'
        ]
    
    def setup_driver(self):
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        self.driver = webdriver.Chrome(options=chrome_options)
    
    def extract_brand_messaging(self, url, brand_name):
        """Extract brand positioning and messaging from a website"""
        print(f"\n=== Analyzing {brand_name}: {url} ===")
        
        brand_info = {
            'brand_name': brand_name,
            'website': url,
            'taglines': [],
            'mission_vision': [],
            'about_narrative': [],
            'key_messages': [],
            'positioning_indicators': {
                'price_positioning': 'Unknown',
                'emotional_functional': 'Unknown',
                'target_audience': []
            },
            'meta_description': '',
            'page_titles': []
        }
        
        # Analyze homepage first
        homepage_data = self.analyze_page(url, brand_name, 'homepage')
        if homepage_data:
            brand_info.update(homepage_data)
        
        # Check specific brand pages
        base_domain = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
        
        for page_path in self.brand_pages:
            if page_path:  # Skip empty string (homepage already done)
                page_url = base_domain + page_path
                try:
                    page_data = self.analyze_page(page_url, brand_name, page_path.strip('/'))
                    if page_data:
                        # Merge data from this page
                        for key in ['taglines', 'mission_vision', 'about_narrative', 'key_messages']:
                            brand_info[key].extend(page_data.get(key, []))
                        
                        if page_data.get('positioning_indicators'):
                            brand_info['positioning_indicators'].update(page_data['positioning_indicators'])
                
                except Exception as e:
                    print(f"  - Could not analyze {page_url}: {str(e)}")
        
        # Remove duplicates and clean data
        brand_info = self.clean_brand_data(brand_info)
        
        # Determine positioning
        brand_info['positioning_analysis'] = self.analyze_positioning(brand_info)
        
        self.brand_data[brand_name] = brand_info
        return brand_info
    
    def analyze_page(self, url, brand_name, page_type):
        """Analyze a specific page for brand messaging"""
        try:
            print(f"  Analyzing {page_type}: {url}")
            self.driver.get(url)
            time.sleep(3)
            
            # Take screenshot
            screenshot_name = f"{brand_name.lower().replace(' ', '_')}_{page_type}.png"
            self.driver.save_screenshot(f"brand_screenshots/{screenshot_name}")
            
            # Get page content
            html = self.driver.page_source
            soup = BeautifulSoup(html, 'html.parser')
            
            page_data = {
                'taglines': [],
                'mission_vision': [],
                'about_narrative': [],
                'key_messages': [],
                'positioning_indicators': {}
            }
            
            # Extract meta description
            if page_type == 'homepage':
                meta_desc = soup.find('meta', attrs={'name': 'description'})
                if meta_desc:
                    page_data['meta_description'] = meta_desc.get('content', '')
            
            # Extract page title
            title = soup.find('title')
            if title:
                page_data['page_titles'] = [title.get_text().strip()]
            
            
            hero_elements = soup.find_all(['h1', 'h2', 'h3'], class_=re.compile(r'hero|banner|main|primary', re.I))
            for element in hero_elements:
                text = element.get_text().strip()
                if len(text) > 5 and len(text) < 200:
                    page_data['key_messages'].append({
                        'text': text,
                        'context': 'hero_heading',
                        'page': page_type
                    })
            
            
            tagline_selectors = [
                '[class*="tagline"]', '[class*="slogan"]', '[class*="motto"]',
                '.hero-subtitle', '.brand-promise', '.main-message'
            ]
            
            for selector in tagline_selectors:
                elements = soup.select(selector)
                for element in elements:
                    text = element.get_text().strip()
                    if 5 < len(text) < 100:
                        page_data['taglines'].append({
                            'text': text,
                            'page': page_type,
                            'context': selector
                        })
            
            # Look for mission/vision content
            mission_vision_text = self.find_mission_vision(soup, page_type)
            page_data['mission_vision'].extend(mission_vision_text)
            
            # Look for about us content
            about_content = self.find_about_content(soup, page_type)
            page_data['about_narrative'].extend(about_content)
            
            # Analyze pricing indicators
            page_data['positioning_indicators']['price_positioning'] = self.detect_price_positioning(soup)
            
            # Detect emotional vs functional messaging
            page_data['positioning_indicators']['emotional_functional'] = self.detect_messaging_type(soup)
            
            return page_data
            
        except Exception as e:
            print(f"    Error analyzing {url}: {str(e)}")
            return None
    
    def find_mission_vision(self, soup, page_type):
        """Find mission and vision statements"""
        mission_vision = []
        
        # Look for sections with mission/vision keywords
        for category, keywords in self.brand_keywords.items():
            if category in ['mission', 'vision', 'values', 'promise']:
                for keyword in keywords:
                    # Find headings with these keywords
                    headings = soup.find_all(['h1', 'h2', 'h3', 'h4'], 
                                           text=re.compile(keyword, re.IGNORECASE))
                    
                    for heading in headings:
                        # Get the content after the heading
                        content_element = heading.find_next(['p', 'div', 'section'])
                        if content_element:
                            text = content_element.get_text().strip()
                            if 20 < len(text) < 500:
                                mission_vision.append({
                                    'type': category,
                                    'text': text,
                                    'page': page_type
                                })
        
        return mission_vision
    
    def find_about_content(self, soup, page_type):
        """Find about us narratives"""
        about_content = []
        
        # Look for about sections
        about_sections = soup.find_all(['section', 'div'], 
                                     class_=re.compile(r'about|story|company', re.I))
        
        for section in about_sections:
            paragraphs = section.find_all('p')
            for p in paragraphs:
                text = p.get_text().strip()
                if 30 < len(text) < 800:  # Reasonable length for about content
                    about_content.append({
                        'text': text,
                        'page': page_type,
                        'context': 'about_section'
                    })
        
        return about_content
    
    def detect_price_positioning(self, soup):
        """Detect if brand positions itself as premium, mass, or luxury"""
        page_text = soup.get_text().lower()
        
        luxury_indicators = ['luxury', 'premium', 'exclusive', 'prestige', 'high-end', 
                           'sophisticated', 'elite', 'finest', 'exceptional quality']
        mass_indicators = ['affordable', 'everyday', 'accessible', 'budget', 'value', 
                          'economical', 'reasonable', 'cost-effective']
        premium_indicators = ['quality', 'professional', 'advanced', 'superior', 
                            'innovative', 'expert', 'clinically proven']
        
        luxury_score = sum(1 for word in luxury_indicators if word in page_text)
        mass_score = sum(1 for word in mass_indicators if word in page_text)
        premium_score = sum(1 for word in premium_indicators if word in page_text)
        
        if luxury_score > mass_score and luxury_score > premium_score:
            return 'Luxury'
        elif mass_score > luxury_score and mass_score > premium_score:
            return 'Mass/Accessible'
        elif premium_score > 0:
            return 'Premium'
        else:
            return 'Unknown'
    
    def detect_messaging_type(self, soup):
        """Detect if messaging is more emotional or functional"""
        page_text = soup.get_text().lower()
        
        emotional_words = ['feel', 'love', 'beautiful', 'confident', 'happy', 'amazing',
                          'transform', 'glow', 'radiant', 'gorgeous', 'stunning', 'experience']
        functional_words = ['proven', 'effective', 'results', 'clinical', 'formula', 
                           'ingredient', 'technology', 'science', 'research', 'dermatologist']
        
        emotional_score = sum(1 for word in emotional_words if word in page_text)
        functional_score = sum(1 for word in functional_words if word in page_text)
        
        if emotional_score > functional_score * 1.5:
            return 'Emotional'
        elif functional_score > emotional_score * 1.5:
            return 'Functional'
        else:
            return 'Balanced'
    
    def clean_brand_data(self, brand_info):
        """Remove duplicates and clean up extracted data"""
        # Remove duplicate taglines
        seen_taglines = set()
        clean_taglines = []
        for tagline in brand_info['taglines']:
            if tagline['text'] not in seen_taglines:
                seen_taglines.add(tagline['text'])
                clean_taglines.append(tagline)
        brand_info['taglines'] = clean_taglines
        
        # Remove duplicate about content
        seen_about = set()
        clean_about = []
        for about in brand_info['about_narrative']:
            if about['text'] not in seen_about:
                seen_about.add(about['text'])
                clean_about.append(about)
        brand_info['about_narrative'] = clean_about
        
        return brand_info
    
    def analyze_positioning(self, brand_info):
        """Analyze overall brand positioning"""
        analysis = {
            'category_positioning': brand_info['positioning_indicators']['price_positioning'],
            'messaging_approach': brand_info['positioning_indicators']['emotional_functional'],
            'key_differentiators': [],
            'brand_personality': []
        }
        
        # Extract key differentiators from taglines and key messages
        for tagline in brand_info['taglines']:
            if len(tagline['text']) < 50:  # Short, punchy differentiators
                analysis['key_differentiators'].append(tagline['text'])
        
        return analysis
    
    def analyze_competitors(self, competitor_data):
        """Analyze multiple competitors"""
        print("\n" + "="*50)
        print("STARTING COMPETITOR BRAND ANALYSIS")
        print("="*50)
        
        results = {}
        
        for brand_name, url in competitor_data.items():
            try:
                brand_analysis = self.extract_brand_messaging(url, brand_name)
                results[brand_name] = brand_analysis
                time.sleep(2)  # Be respectful to websites
                
            except Exception as e:
                print(f"Error analyzing {brand_name}: {str(e)}")
                results[brand_name] = {'error': str(e)}
        
        # Save results
        self.save_results(results)
        return results
    
    def save_results(self, results):
        """Save analysis results to files"""
        # Save as JSON
        with open('brand_analysis/competitor_analysis.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        # Save as CSV summary
        with open('brand_analysis/competitor_summary.csv', 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Brand', 'Website', 'Category Positioning', 'Messaging Type',
                'Main Taglines', 'Mission/Vision Found', 'About Content Found'
            ])
            
            for brand_name, data in results.items():
                if 'error' not in data:
                    taglines = ' | '.join([t['text'] for t in data.get('taglines', [])][:3])
                    mission_count = len(data.get('mission_vision', []))
                    about_count = len(data.get('about_narrative', []))
                    
                    writer.writerow([
                        brand_name,
                        data.get('website', ''),
                        data.get('positioning_analysis', {}).get('category_positioning', 'Unknown'),
                        data.get('positioning_analysis', {}).get('messaging_approach', 'Unknown'),
                        taglines,
                        f"{mission_count} items found",
                        f"{about_count} items found"
                    ])
        
        print("\n" + "="*50)
        print("ANALYSIS COMPLETE!")
        print("="*50)
        print("Results saved to:")
        print("- brand_analysis/competitor_analysis.json (detailed)")
        print("- brand_analysis/competitor_summary.csv (summary)")
        print("- brand_screenshots/ (page screenshots)")
    
    def close(self):
        """Close the browser"""
        self.driver.quit()


if __name__ == "__main__":
    crawler = BrandAnalysisCrawler(headless=True)
    
    
    competitors = {
        'Biore': 'https://www.biore.com/en-gb/',
        'Neutrogena': 'https://www.neutrogena.com/',
        'Olay': 'https://olay.com/',
        'Cetaphil': 'https://www.cetaphil.com/',
        'La Roche Posay': 'https://www.laroche-posay.com/'
    }
    
    try:
        results = crawler.analyze_competitors(competitors)
        
        # Print summary
        print("\n" + "="*60)
        print("QUICK SUMMARY")
        print("="*60)
        
        for brand, data in results.items():
            if 'error' not in data:
                print(f"\n{brand.upper()}:")
                print(f"  Category: {data.get('positioning_analysis', {}).get('category_positioning', 'Unknown')}")
                print(f"  Messaging: {data.get('positioning_analysis', {}).get('messaging_approach', 'Unknown')}")
                
                if data.get('taglines'):
                    print(f"  Key Taglines: {data['taglines'][0]['text']}")
                
                if data.get('mission_vision'):
                    print(f"  Mission/Vision: Found {len(data['mission_vision'])} statements")
    
    finally:
        crawler.close()