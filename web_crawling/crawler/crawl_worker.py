import asyncio
import aiohttp
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List, Set, Optional
from .crawler_utils import CrawlerUtils


class CrawlWorker:
    """Async web crawler with sitemap support"""

    def __init__(self, max_pages: int = 1000, max_depth: int = 3):
        self.max_pages = max_pages
        self.max_depth = max_depth
        self.utils = CrawlerUtils()
        self.visited: Set[str] = set()
        self.found_pages: List[dict] = []
        self.found_pages: List[dict] = []
        self.visited: Set[str] = set()
        self.utils = CrawlerUtils()
        self.max_pages = max_pages
        self.max_depth = max_depth
        self.found_pages: List[dict] = []
        self.visited: Set[str] = set()
        self.utils = CrawlerUtils()
        self.max_pages = max_pages
        
    

    async def crawl(self, seed_url: str, callback=None) -> List[dict]:
        """Main crawl method"""
        print(f"Starting crawl of {seed_url}")

        # Get sitemap URLs first (with recursion-safe logic)
        sitemap_urls = self.utils.get_sitemap_urls(seed_url)
        print(f"Found {len(sitemap_urls)} URLs in sitemap")

        # Initialize crawl queue
        queue = [(url, 0) for url in sitemap_urls[:100]]  
        queue.append((seed_url, 0))

        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            headers={"User-Agent": self.utils.user_agent},
        ) as session:
            while queue and len(self.visited) < self.max_pages:
                current_url, depth = queue.pop(0)

                if current_url in self.visited or depth > self.max_depth:
                    continue

                if not self.utils.can_fetch(current_url):
                    print(f"Robots.txt disallows: {current_url}")
                    continue

                # Optional: rate limiting
                self.utils.respect_rate_limit(current_url)

                try:
                    page_data = await self.fetch_page(session, current_url)
                    if page_data:
                        self.visited.add(current_url)
                        self.found_pages.append(page_data)

                        if callback:
                            await callback(page_data)

                        # Extract links for further crawling
                        if depth < self.max_depth:
                            links = self.extract_links(
                                page_data["html"], current_url
                            )
                            for link in links:
                                if link not in self.visited and len(queue) < 500:
                                    queue.append((link, depth + 1))

                        print(
                            f"Crawled {len(self.visited)}/{self.max_pages}: {current_url}"
                        )

                except Exception as e:
                    print(f"Error crawling {current_url}: {e}")

        print(f"Crawl completed. Found {len(self.found_pages)} pages.")
        return self.found_pages

    async def fetch_page(
        self, session: aiohttp.ClientSession, url: str
    ) -> Optional[dict]:
        """Fetch a single page asynchronously"""
        try:
            async with session.get(url) as response:
                if response.status == 200:
                    html = await response.text()
                    return {
                        "url": url,
                        "html": html,
                        "status_code": response.status,
                        "content_type": response.headers.get("content-type", ""),
                    }
        except Exception as e:
            print(f"Failed to fetch {url}: {e}")
        return None

    def extract_links(self, html: str, base_url: str) -> List[str]:
        """Extract same-domain links from HTML"""
        soup = BeautifulSoup(html, "html.parser")
        links = []
        base_domain = urlparse(base_url).netloc

        for a_tag in soup.find_all("a", href=True):
            href = a_tag["href"]
            full_url = urljoin(base_url, href)
            parsed = urlparse(full_url)

            if parsed.netloc == base_domain:
                normalized = self.utils.normalize_url(full_url)
                links.append(normalized)

        return links
