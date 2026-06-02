import aiohttp
from loguru import logger
import xml.etree.ElementTree as ET

class GoogleTrendsCrawler:
    """
    Crawls Google Trends RSS feed for hot search terms and keywords.
    """
    async def get_trending(self, geo: str = "VN") -> list:
        url = f"https://trends.google.com/trends/trendingsearches/daily/rss?geo={geo}"
        trends = []
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        xml_data = await resp.text()
                        root = ET.fromstring(xml_data)
                        
                        # Parse RSS structure
                        for item in root.findall(".//item"):
                            title = item.find("title")
                            approx_traffic = item.find("{htrempl}approx_traffic") # Namespaced tag or custom tag
                            
                            # Standard RSS parser search if namespace fails
                            traffic_text = "5000+"
                            for child in item:
                                if "approx_traffic" in child.tag:
                                    traffic_text = child.text
                            
                            title_text = title.text if title is not None else ""
                            if title_text:
                                trends.append({
                                    "source_platform": "google_trends",
                                    "title": f"Trending Search: {title_text}",
                                    "url": f"https://www.google.com/search?q={title_text.replace(' ', '+')}",
                                    "score": self._parse_traffic(traffic_text),
                                    "sentiment": "neutral",
                                    "keywords": [title_text],
                                    "raw_data": {
                                        "approx_traffic": traffic_text,
                                        "geo": geo
                                    }
                                })
        except Exception as e:
            logger.error(f"Error crawling Google Trends: {e}")
            
        return trends

    def _parse_traffic(self, traffic_str: str) -> float:
        """Parse traffic string like '50K+' to numeric score 50000.0"""
        if not traffic_str:
            return 1000.0
        try:
            cleaned = traffic_str.replace("+", "").replace(",", "").strip().lower()
            if "m" in cleaned:
                return float(cleaned.replace("m", "")) * 1_000_000
            elif "k" in cleaned:
                return float(cleaned.replace("k", "")) * 1_000
            return float(cleaned)
        except Exception:
            return 1000.0
