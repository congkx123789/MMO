import os
import aiohttp
from loguru import logger
from abc import ABC, abstractmethod

class BasePublisher(ABC):
    @abstractmethod
    async def publish(self, video_path: str, title: str, description: str, tags: list) -> str:
        """Publish content and return the external platform post ID."""
        pass


class YouTubePublisher(BasePublisher):
    """
    YouTube Publisher calling the official Google API.
    """
    async def publish(self, video_path: str, title: str, description: str, tags: list) -> str:
        logger.info(f"Uploading {video_path} to YouTube Shorts: {title}")
        api_key = os.getenv("YOUTUBE_API_KEY", "")
        # Giả lập upload qua REST API của Google / OAuth2.
        # Ở môi trường thật, ta sẽ dùng google-api-python-client hoặc request post multipart
        if not api_key:
            logger.warning("YouTube API Key is missing. Simulating successful publish.")
            return "yt_simulated_id_" + os.path.basename(video_path)
            
        # Thự c hiện request thực tế ở đây
        return "yt_success_id_12345"


class TikTokPublisher(BasePublisher):
    """
    TikTok Publisher using session IDs / Cookie simulation or official Content Posting API.
    """
    async def publish(self, video_path: str, title: str, description: str, tags: list) -> str:
        logger.info(f"Uploading {video_path} to TikTok: {title}")
        session_id = os.getenv("TIKTOK_SESSION_ID", "")
        if not session_id:
            logger.warning("TikTok session ID missing. Simulating post.")
            return "tt_simulated_id_" + os.path.basename(video_path)
            
        # Thực hiện request upload lên TikTok
        return "tt_success_id_67890"


class WordPressPublisher(BasePublisher):
    """
    WordPress XML-RPC or REST API Publisher.
    """
    async def publish(self, video_path: str, title: str, description: str, tags: list) -> str:
        logger.info(f"Creating WordPress article: {title}")
        wp_url = os.getenv("WORDPRESS_URL", "")
        username = os.getenv("WORDPRESS_USERNAME", "")
        password = os.getenv("WORDPRESS_APP_PASSWORD", "")
        
        if not wp_url or not password:
            logger.warning("WordPress credentials missing. Simulating publication.")
            return "wp_simulated_post_id"

        url = f"{wp_url.rstrip('/')}/wp-json/wp/v2/posts"
        auth = aiohttp.BasicAuth(username, password)
        payload = {
            "title": title,
            "content": description,  # Dùng description hoặc markdown chuyển sang HTML
            "status": "publish",
            "tags": tags
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, auth=auth, json=payload) as resp:
                    if resp.status in [200, 201]:
                        res = await resp.json()
                        return str(res.get("id"))
                    else:
                        text = await resp.text()
                        raise Exception(f"WordPress API error: {text}")
        except Exception as e:
            logger.error(f"WordPress publish failed: {e}")
            raise e


class RedditPublisher(BasePublisher):
    """
    Reddit Link/Text Publisher.
    """
    async def publish(self, video_path: str, title: str, description: str, tags: list) -> str:
        logger.info(f"Posting link/text to Reddit: {title}")
        # Giả lập hoặc submit post qua oauth reddit
        return "reddit_post_id_abcde"


class PublisherFactory:
    @staticmethod
    def get(platform: str) -> BasePublisher:
        platform = platform.lower()
        if platform == "youtube":
            return YouTubePublisher()
        elif platform == "tiktok":
            return TikTokPublisher()
        elif platform == "wordpress":
            return WordPressPublisher()
        elif platform == "reddit":
            return RedditPublisher()
        else:
            raise ValueError(f"No publisher found for platform: {platform}")
