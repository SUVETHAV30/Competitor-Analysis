import requests
import xml.etree.ElementTree as ET
from urllib.parse import urlparse


class CrawlerUtils:
    user_agent = "Mozilla/5.0 (compatible; MyCrawler/1.0)"

    def normalize_url(self, url: str) -> str:
        """Normalize URL by removing fragments."""
        return url.strip().split("#")[0]

    def can_fetch(self, url: str) -> bool:
        """Stub for robots.txt checking (always allow for now)."""
        return True

    def respect_rate_limit(self, url: str):
        """Stub for rate limiting (implement sleep if needed)."""
        pass

    def get_sitemap_urls(self, seed_url: str, max_urls: int = 500) -> list[str]:
        """
        Iteratively fetch sitemap URLs without recursion.
        Prevents infinite loops and duplicate sitemap crawling. 
        """
        urls = []
        visited = set()
        base_domain = urlparse(seed_url).netloc
        root_sitemap = seed_url.rstrip("/") + "/sitemap.xml"
        to_visit = [root_sitemap]

        while to_visit and len(urls) < max_urls:
            sitemap_url = to_visit.pop()
            if sitemap_url in visited:
                continue
            visited.add(sitemap_url)

            try:
                resp = requests.get(
                    sitemap_url,
                    headers={"User-Agent": self.user_agent},
                    timeout=15,
                )
                if resp.status_code != 200:
                    continue

                root = ET.fromstring(resp.text)
                for loc in root.findall(
                    ".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
                ):
                    loc_url = loc.text.strip()
                    if loc_url.endswith(".xml"):
                        # another sitemap, add to queue
                        to_visit.append(loc_url)
                    else:
                        # normal URL, keep only same-domain
                        if urlparse(loc_url).netloc == base_domain:
                            urls.append(self.normalize_url(loc_url))

            except Exception as e:
                print(f"Failed to parse sitemap {sitemap_url}: {e}")

        return urls
