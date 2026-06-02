"""
Celery Task Definitions — Media Workers
All heavy processing runs here: script generation, TTS, image gen, video render, publishing.
Workers listen on Redis queue and process jobs sequentially/concurrently.
"""
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from loguru import logger
from celery import Celery, chain
from celery.utils.log import get_task_logger

from dotenv import load_dotenv
load_dotenv()

def setup_sys_path():
    """Setup sys.path to find core_api and other modules correctly."""
    import sys
    from pathlib import Path
    current_dir = Path(__file__).resolve().parent.parent
    core_api_dir = current_dir / "core_api"
    
    if str(core_api_dir) not in sys.path:
        sys.path.insert(0, str(core_api_dir))
    if str(current_dir) not in sys.path:
        sys.path.insert(0, str(current_dir))
    if "/app" not in sys.path:
        sys.path.insert(0, "/app")
    if "/app/core_api" not in sys.path:
        sys.path.insert(0, "/app/core_api")


# ─── Celery App Configuration ─────────────────────────────────────────────────

celery_app = Celery(
    "mmo_workers",
    broker=os.getenv("CELERY_BROKER_URL", "redis://redis:6379/1"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/2"),
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Ho_Chi_Minh",
    enable_utc=True,
    task_acks_late=True,                      # Acknowledge after completion (reliable)
    worker_prefetch_multiplier=1,             # One task at a time per worker
    task_reject_on_worker_lost=True,
    task_max_retries=3,
    task_soft_time_limit=300,                 # 5 min soft limit
    task_time_limit=600,                      # 10 min hard limit
    result_expires=86400,                     # Results expire after 24h
    beat_schedule={
        # Publish scheduled posts every minute
        "check-scheduled-posts": {
            "task": "media_workers.tasks.check_and_publish_scheduled",
            "schedule": 60.0,
        },
        # Crawl trends every 2 hours
        "crawl-trends": {
            "task": "media_workers.tasks.crawl_all_trends",
            "schedule": 7200.0,
        },
    }
)

task_logger = get_task_logger(__name__)


# ─── Helper: Update Content Status in DB ──────────────────────────────────────

def update_content_status(content_id: str, status: str, **kwargs):
    """Update content item status in PostgreSQL."""
    import asyncio
    try:
        # Dynamic import to avoid circular dependency
        setup_sys_path()
        from app.core.database import AsyncSessionLocal
        from app.models.models import ContentItem

        async def _update():
            import uuid
            content_uuid = uuid.UUID(content_id) if isinstance(content_id, str) else content_id
            async with AsyncSessionLocal() as session:
                from sqlalchemy import select
                result = await session.execute(
                    select(ContentItem).where(ContentItem.id == content_uuid)
                )
                item = result.scalar_one_or_none()
                if item:
                    item.status = status
                    for k, v in kwargs.items():
                        if hasattr(item, k):
                            setattr(item, k, v)
                    await session.commit()

        asyncio.run(_update())
    except Exception as e:
        task_logger.warning(f"Could not update DB status: {e}")


# ─── Task 1: Generate Script via AI ──────────────────────────────────────────

@celery_app.task(
    name="media_workers.tasks.generate_script_task",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
)
def generate_script_task(self, content_id: str, channel_id: str, topic: str,
                          style: str = "educational", duration_seconds: int = 60,
                          platform: str = "youtube", extra_instructions: Optional[str] = None):
    """Step 1: Generate video script using AI Agents."""
    task_logger.info(f"📝 Generating script for content_id={content_id}")
    
    try:
        import asyncio
        from dotenv import load_dotenv
        load_dotenv()

        # Settings object from environment
        class SimpleSettings:
            gemini_api_key = os.getenv("GEMINI_API_KEY")
            openai_api_key = os.getenv("OPENAI_API_KEY")
            anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
            milvus_host = os.getenv("MILVUS_HOST", "milvus")
            milvus_port = int(os.getenv("MILVUS_PORT", 19530))
            default_llm_provider = os.getenv("DEFAULT_LLM_PROVIDER", "gemini")
            default_gemini_model = os.getenv("DEFAULT_GEMINI_MODEL", "gemini-2.0-flash")
            fallback_llm_provider = os.getenv("FALLBACK_LLM_PROVIDER", "openai")
            fallback_openai_model = os.getenv("FALLBACK_OPENAI_MODEL", "gpt-4o-mini")

        setup_sys_path()
        from ai_engine.agents.agents import FacelessVideoAgent

        async def _gen():
            agent = FacelessVideoAgent(SimpleSettings())
            result = await agent.generate_video_package(
                topic=topic,
                channel_id=channel_id,
                platform=platform,
                duration_seconds=duration_seconds,
                style=style,
                extra_instructions=extra_instructions,
            )
            await agent.close()
            return result

        video_package = asyncio.run(_gen())

        # Save script to DB
        update_content_status(
            content_id,
            status="ready",
            title=video_package.get("title", topic),
            script=video_package.get("script"),
            hook=video_package.get("hook"),
            seo_title=video_package.get("title"),
            seo_description=video_package.get("description"),
            tags=video_package.get("tags", []),
            llm_provider_used=video_package.get("llm_metadata", {}).get("provider"),
            generation_cost_usd=video_package.get("llm_metadata", {}).get("cost_usd", 0),
        )

        task_logger.info(f"✅ Script generated: {video_package.get('title')}")
        return {
            "content_id": content_id,
            "script": video_package.get("script"),
            "title": video_package.get("title"),
            "video_package": video_package,
        }

    except Exception as exc:
        task_logger.error(f"❌ Script generation failed: {exc}")
        update_content_status(content_id, "failed")
        raise self.retry(exc=exc)


# ─── Task 2: Text-to-Speech ──────────────────────────────────────────────────

@celery_app.task(
    name="media_workers.tasks.tts_task",
    bind=True,
    max_retries=3,
    default_retry_delay=60,
)
def tts_task(self, content_id: str, script: str, title: str = "", **kwargs):
    """Step 2: Convert script to audio using TTS engine."""
    task_logger.info(f"🎙️  TTS for content_id={content_id}")

    try:
        from media_workers.tts_engine.tts import TTSEngine
        
        output_dir = Path(os.getenv("LOCAL_MEDIA_PATH", "/app/media")) / "audio"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{content_id}.wav"

        engine = TTSEngine()
        engine.synthesize(text=script, output_path=str(output_path))

        update_content_status(content_id, "processing", audio_path=str(output_path))

        task_logger.info(f"✅ TTS complete: {output_path}")
        return {
            "content_id": content_id,
            "audio_path": str(output_path),
            "script": script,
            "title": title,
            **kwargs,
        }

    except Exception as exc:
        task_logger.error(f"❌ TTS failed: {exc}")
        raise self.retry(exc=exc)


# ─── Task 3: Image Generation ────────────────────────────────────────────────

@celery_app.task(
    name="media_workers.tasks.image_gen_task",
    bind=True,
    max_retries=2,
    default_retry_delay=30,
)
def image_gen_task(self, content_id: str, title: str, script: str, **kwargs):
    """Step 3: Generate background images for video."""
    task_logger.info(f"🖼️  Image gen for content_id={content_id}")

    try:
        from media_workers.image_gen.generator import ImageGenerator

        output_dir = Path(os.getenv("LOCAL_MEDIA_PATH", "/app/media")) / "images" / content_id
        output_dir.mkdir(parents=True, exist_ok=True)

        gen = ImageGenerator()
        image_paths = gen.generate_batch(
            topic=title,
            script=script,
            output_dir=str(output_dir),
            count=5,  # 5 images for a 60s video
        )

        task_logger.info(f"✅ Generated {len(image_paths)} images")
        return {
            "content_id": content_id,
            "image_paths": image_paths,
            **kwargs,
        }

    except Exception as exc:
        task_logger.error(f"❌ Image gen failed: {exc}")
        raise self.retry(exc=exc)


# ─── Task 4: FFmpeg Video Render ─────────────────────────────────────────────

@celery_app.task(
    name="media_workers.tasks.render_video_task",
    bind=True,
    max_retries=2,
    default_retry_delay=60,
)
def render_video_task(self, content_id: str, audio_path: str, image_paths: list,
                       title: str = "", script: str = "", **kwargs):
    """Step 4: Render final video using FFmpeg."""
    task_logger.info(f"🎬 Rendering video for content_id={content_id}")

    try:
        from media_workers.video_renderer.renderer import VideoRenderer

        output_dir = Path(os.getenv("LOCAL_MEDIA_PATH", "/app/media")) / "videos"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{content_id}.mp4"

        renderer = VideoRenderer()
        renderer.render(
            audio_path=audio_path,
            image_paths=image_paths,
            output_path=str(output_path),
            title=title,
            add_subtitles=True,
            subtitle_text=script,
        )

        update_content_status(
            content_id,
            status="ready",
            video_path=str(output_path),
        )

        task_logger.info(f"✅ Video rendered: {output_path}")
        return {
            "content_id": content_id,
            "video_path": str(output_path),
            "status": "ready",
        }

    except Exception as exc:
        task_logger.error(f"❌ Video render failed: {exc}")
        update_content_status(content_id, "failed")
        raise self.retry(exc=exc)


# ─── Pipeline: Chained Tasks ─────────────────────────────────────────────────

@celery_app.task(name="media_workers.tasks.generate_content_pipeline")
def generate_content_pipeline(content_id: str, channel_id: str, topic: str,
                               style: str = "educational", duration_seconds: int = 60,
                               platform: str = "youtube", extra_instructions: Optional[str] = None):
    """
    Orchestrates the full content pipeline as a Celery chain:
    Script → TTS → ImageGen → VideoRender
    """
    task_logger.info(f"🚀 Starting full pipeline for content_id={content_id}")
    update_content_status(content_id, "processing")

    pipeline = chain(
        generate_script_task.s(
            content_id=content_id,
            channel_id=channel_id,
            topic=topic,
            style=style,
            duration_seconds=duration_seconds,
            platform=platform,
            extra_instructions=extra_instructions,
        ),
        tts_task.s(content_id=content_id),
        image_gen_task.s(content_id=content_id),
        render_video_task.s(content_id=content_id),
    )
    return pipeline.apply_async()


# ─── Task 5: Publish Content ──────────────────────────────────────────────────

@celery_app.task(
    name="media_workers.tasks.publish_content_task",
    bind=True,
    max_retries=3,
    default_retry_delay=300,
)
def publish_content_task(self, scheduled_post_id: str):
    """Publish a scheduled post to its target platform."""
    task_logger.info(f"📤 Publishing scheduled_post_id={scheduled_post_id}")

    try:
        import asyncio, sys
        setup_sys_path()
        from app.core.database import AsyncSessionLocal
        from app.models.models import ScheduledPost, ContentItem, SocialAccount, ContentStatus
        from scrapers_publishers.publishers.publisher import PublisherFactory

        async def _publish():
            import uuid
            post_uuid = uuid.UUID(scheduled_post_id) if isinstance(scheduled_post_id, str) else scheduled_post_id
            async with AsyncSessionLocal() as session:
                from sqlalchemy import select
                result = await session.execute(
                    select(ScheduledPost).where(ScheduledPost.id == post_uuid)
                )
                post = result.scalar_one_or_none()
                if not post:
                    return {"error": "Post not found"}

                # Get content item
                content_result = await session.execute(
                    select(ContentItem).where(ContentItem.id == post.content_item_id)
                )
                content = content_result.scalar_one_or_none()
                if not content or not content.video_path:
                    raise Exception("Content not ready for publishing")

                # Publish
                publisher = PublisherFactory.get(post.platform.value)
                platform_id = await publisher.publish(
                    video_path=content.video_path,
                    title=content.seo_title or content.title,
                    description=content.seo_description or "",
                    tags=content.tags or [],
                )

                # Update post status
                post.status = ContentStatus.PUBLISHED
                post.published_at = datetime.now(timezone.utc)
                post.platform_post_id = platform_id
                await session.commit()

                return {"platform_post_id": platform_id}

        result = asyncio.run(_publish())
        task_logger.info(f"✅ Published: {result}")
        return result

    except Exception as exc:
        task_logger.error(f"❌ Publish failed: {exc}")
        raise self.retry(exc=exc)


# ─── Periodic Task: Check Scheduled Posts ────────────────────────────────────

@celery_app.task(name="media_workers.tasks.check_and_publish_scheduled")
def check_and_publish_scheduled():
    """Beat task: find due scheduled posts and publish them."""
    import asyncio, sys
    setup_sys_path()

    async def _check():
        from core_api.app.core.database import AsyncSessionLocal
        from core_api.app.models.models import ScheduledPost, ContentStatus
        from sqlalchemy import select

        async with AsyncSessionLocal() as session:
            now = datetime.now(timezone.utc)
            result = await session.execute(
                select(ScheduledPost).where(
                    ScheduledPost.scheduled_at <= now,
                    ScheduledPost.status == ContentStatus.SCHEDULED,
                )
            )
            due_posts = result.scalars().all()
            for post in due_posts:
                publish_content_task.delay(str(post.id))
                task_logger.info(f"📅 Dispatched publish for post {post.id}")
            return len(due_posts)

    try:
        count = asyncio.run(_check())
        task_logger.info(f"⏰ Beat: dispatched {count} scheduled posts")
    except Exception as e:
        task_logger.error(f"Beat check failed: {e}")


# ─── Periodic Task: Crawl Trends ─────────────────────────────────────────────

@celery_app.task(name="media_workers.tasks.crawl_all_trends")
def crawl_all_trends():
    """Beat task: crawl trends from Reddit, Google Trends, etc."""
    import asyncio, sys
    setup_sys_path()

    async def _crawl():
        from scrapers_publishers.crawlers.reddit_crawler import RedditCrawler
        from scrapers_publishers.crawlers.google_trends import GoogleTrendsCrawler

        results = []
        try:
            rc = RedditCrawler()
            results.extend(await rc.get_hot_posts(limit=20))
        except Exception as e:
            task_logger.warning(f"Reddit crawl failed: {e}")

        try:
            gc = GoogleTrendsCrawler()
            results.extend(await gc.get_trending(geo="VN"))
        except Exception as e:
            task_logger.warning(f"Google Trends crawl failed: {e}")

        task_logger.info(f"🕷️  Crawled {len(results)} trend items")
        return results

    try:
        asyncio.run(_crawl())
    except Exception as e:
        task_logger.error(f"Trend crawl failed: {e}")
