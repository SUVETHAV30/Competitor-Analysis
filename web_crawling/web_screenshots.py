import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup

class WebsiteCrawler:
    def __init__(self, headless=True, wait_time=3):
        """
        Initialize the crawler
        
        Args:
            headless (bool): Run browser in headless mode
            wait_time (int): Time to wait for page to load before screenshot
        """
        self.wait_time = wait_time
        self.visited_urls = set()
        self.screenshots_dir = "screenshots"
        
        # Create screenshots directory
        if not os.path.exists(self.screenshots_dir):
            os.makedirs(self.screenshots_dir)
        
        # Setup Chrome options
        chrome_options = Options()
        if headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # Initialize the driver
        self.driver = webdriver.Chrome(options=chrome_options)
    
    def take_screenshot(self, url, filename=None):
        """
        Take a screenshot of a specific URL
        
        Args:
            url (str): The URL to screenshot
            filename (str): Optional custom filename
        """
        try:
            print(f"Taking screenshot of: {url}")
            self.driver.get(url)
            
            # Wait for page to load
            time.sleep(self.wait_time)
            
            # Generate filename if not provided
            if not filename:
                parsed_url = urlparse(url)
                filename = f"{parsed_url.netloc}_{parsed_url.path.replace('/', '_')}.png"
                filename = filename.replace('__', '_').strip('_')
            
            # Ensure filename ends with .png
            if not filename.endswith('.png'):
                filename += '.png'
            
            # Take screenshot
            screenshot_path = os.path.join(self.screenshots_dir, filename)
            self.driver.save_screenshot(screenshot_path)
            print(f"Screenshot saved: {screenshot_path}")
            
            return screenshot_path
            
        except Exception as e:
            print(f"Error taking screenshot of {url}: {str(e)}")
            return None
    
    def get_all_links(self, base_url, same_domain_only=True):
        """
        Get all links from a webpage
        
        Args:
            base_url (str): The base URL to crawl
            same_domain_only (bool): Only return links from the same domain
        """
        try:
            response = requests.get(base_url)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            links = []
            base_domain = urlparse(base_url).netloc
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                full_url = urljoin(base_url, href)
                
                if same_domain_only:
                    if urlparse(full_url).netloc == base_domain:
                        links.append(full_url)
                else:
                    links.append(full_url)
            
            # Remove duplicates
            return list(set(links))
            
        except Exception as e:
            print(f"Error getting links from {base_url}: {str(e)}")
            return []
    
    def crawl_and_screenshot(self, base_url, max_pages=10, same_domain_only=True):
        """
        Crawl a website and take screenshots of all pages
        
        Args:
            base_url (str): The starting URL
            max_pages (int): Maximum number of pages to screenshot
            same_domain_only (bool): Only crawl pages from the same domain
        """
        print(f"Starting crawl of: {base_url}")
        
        # Take screenshot of the base URL first
        self.take_screenshot(base_url, "homepage.png")
        self.visited_urls.add(base_url)
        
        # Get all links
        all_links = self.get_all_links(base_url, same_domain_only)
        print(f"Found {len(all_links)} links")
        
        # Screenshot each link (up to max_pages)
        count = 1
        for link in all_links:
            if count >= max_pages:
                break
                
            if link not in self.visited_urls:
                self.take_screenshot(link)
                self.visited_urls.add(link)
                count += 1
                
                # Small delay between requests
                time.sleep(1)
        
        print(f"Crawling complete. {len(self.visited_urls)} pages processed.")
    
    def screenshot_specific_urls(self, urls):
        """
        Take screenshots of specific URLs
        
        Args:
            urls (list): List of URLs to screenshot
        """
        for i, url in enumerate(urls):
            filename = f"page_{i+1}.png"
            self.take_screenshot(url, filename)
    
    def close(self):
        """Close the browser driver"""
        self.driver.quit()

# Example usage for Biore UK website
if __name__ == "__main__":
    # Initialize crawler with longer wait time for Biore website
    crawler = WebsiteCrawler(headless=True, wait_time=5)
    
    try:
        # Crawl Biore UK website
        biore_url = "https://www.biore.com/de-de/"
        print("Starting Biore UK website crawl...")
        crawler.crawl_and_screenshot(biore_url, max_pages=15, same_domain_only=True)
        
        # Alternative: Screenshot specific Biore pages if you know them
        # biore_specific_urls = [
        #     "https://www.biore.com/en-gb/",
        #     "https://www.biore.com/en-gb/products/",
        #     "https://www.biore.com/en-gb/skincare-tips/",
        #     "https://www.biore.com/en-gb/about-biore/"
        # ]
        # crawler.screenshot_specific_urls(biore_specific_urls)
        
    except Exception as e:
        print(f"Error during crawling: {e}")
    finally:
        # Always close the browser
        crawler.close()