import os
import aiohttp
from loguru import logger
from datetime import datetime, timezone
import uuid

class RedditCrawler:
    """
    Reddit Crawler to grab trending posts from subreddits using standard API.
    Does not require PRAW to keep it lightweight.
    """
    def __init__(self):
        self.client_id = os.getenv("REDDIT_CLIENT_ID", "")
        self.client_secret = os.getenv("REDDIT_CLIENT_SECRET", "")
        self.username = os.getenv("REDDIT_USERNAME", "")
        self.password = os.getenv("REDDIT_PASSWORD", "")
        self.user_agent = "mmo-ai-agent/1.0.0"

    async def _get_access_token(self) -> str:
        if not self.client_id or not self.client_secret:
            return ""
        
        url = "https://www.reddit.com/api/v1/access_token"
        auth = aiohttp.BasicAuth(self.client_id, self.client_secret)
        data = {
            "grant_type": "password",
            "username": self.username,
            "password": self.password
        }
        headers = {"User-Agent": self.user_agent}

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, auth=auth, data=data, headers=headers) as resp:
                    if resp.status == 200:
                        res = await resp.json()
                        return res.get("access_token", "")
        except Exception as e:
            logger.error(f"Failed to retrieve Reddit access token: {e}")
        return ""

    async def get_hot_posts(self, subreddit: str = "all", limit: int = 10) -> list:
        """Fetch hot posts from a given subreddit."""
        token = await self._get_access_token()
        url = f"https://oauth.reddit.com/r/{subreddit}/hot"
        headers = {"User-Agent": self.user_agent}
        
        if token:
            headers["Authorization"] = f"bearer {token}"
            request_url = url
        else:
            # Fallback to public feed if auth config is missing
            request_url = f"https://www.reddit.com/r/{subreddit}/hot.json"

        params = {"limit": str(limit)}
        trends = []

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(request_url, headers=headers, params=params) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        posts = data.get("data", {}).get("children", [])
                        for post in posts:
                            pdata = post.get("data", {})
                            trends.append({
                                "source_platform": "reddit",
                                "title": pdata.get("title", ""),
                                "url": f"https://reddit.com{pdata.get('permalink', '')}",
                                "score": float(pdata.get("ups", 0)),
                                "sentiment": "neutral",
                                "keywords": [subreddit],
                                "raw_data": {
                                    "subreddit": pdata.get("subreddit"),
                                    "num_comments": pdata.get("num_comments"),
                                    "selftext": pdata.get("selftext", "")[:500]
                                }
                            })
        except Exception as e:
            logger.error(f"Error crawling Reddit hot posts: {e}")
        
        return trends
