import uuid
import enum
from datetime import datetime
from sqlalchemy import (
    Column, String, Text, Integer, Float, Boolean,
    DateTime, Enum, ForeignKey, JSON, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


# ─── Enums ──────────────────────────────────────────────────────────────────

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"
    VIEWER = "viewer"


class PlatformType(str, enum.Enum):
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    REDDIT = "reddit"
    WORDPRESS = "wordpress"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"


class ContentStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    FAILED = "failed"


class AgentType(str, enum.Enum):
    FACELESS = "faceless"
    SEO = "seo"
    OUTREACH = "outreach"
    COMMENTER = "commenter"
    TREND_HUNTER = "trend_hunter"


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"


# ─── Mixins ─────────────────────────────────────────────────────────────────

class TimestampMixin:
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class UUIDMixin:
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)


# ─── User Model ─────────────────────────────────────────────────────────────

class User(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "users"

    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.USER, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    full_name = Column(String(255), nullable=True)

    channels = relationship("Channel", back_populates="owner", cascade="all, delete-orphan")
    social_accounts = relationship("SocialAccount", back_populates="owner", cascade="all, delete-orphan")


# ─── Channel Model ───────────────────────────────────────────────────────────

class Channel(Base, UUIDMixin, TimestampMixin):
    """Represents a content channel/niche (e.g., 'Finance Tips Vietnam')."""
    __tablename__ = "channels"

    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    niche = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    target_language = Column(String(10), default="vi", nullable=False)
    agent_type = Column(Enum(AgentType), default=AgentType.FACELESS, nullable=False)
    system_prompt_override = Column(Text, nullable=True)
    config = Column(JSON, default={}, nullable=False)

    owner = relationship("User", back_populates="channels")
    content_items = relationship("ContentItem", back_populates="channel", cascade="all, delete-orphan")
    scheduled_posts = relationship("ScheduledPost", back_populates="channel", cascade="all, delete-orphan")


# ─── Social Account Model ────────────────────────────────────────────────────

class SocialAccount(Base, UUIDMixin, TimestampMixin):
    """Linked social media accounts."""
    __tablename__ = "social_accounts"

    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    platform = Column(Enum(PlatformType), nullable=False)
    username = Column(String(255), nullable=False)
    credentials_encrypted = Column(Text, nullable=True)  # Encrypted JSON of tokens
    is_active = Column(Boolean, default=True)
    last_used_at = Column(DateTime(timezone=True), nullable=True)
    extra_metadata = Column(JSON, default={})

    owner = relationship("User", back_populates="social_accounts")
    scheduled_posts = relationship("ScheduledPost", back_populates="social_account")


# ─── Content Item Model ──────────────────────────────────────────────────────

class ContentItem(Base, UUIDMixin, TimestampMixin):
    """A single piece of content (video, article, post)."""
    __tablename__ = "content_items"

    channel_id = Column(UUID(as_uuid=True), ForeignKey("channels.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(500), nullable=False)
    script = Column(Text, nullable=True)            # Full AI-generated script
    hook = Column(Text, nullable=True)              # First 3 seconds hook
    status = Column(Enum(ContentStatus), default=ContentStatus.DRAFT, nullable=False)

    # Media paths
    audio_path = Column(String(500), nullable=True)
    video_path = Column(String(500), nullable=True)
    thumbnail_path = Column(String(500), nullable=True)
    subtitle_path = Column(String(500), nullable=True)

    # SEO
    seo_title = Column(String(255), nullable=True)
    seo_description = Column(Text, nullable=True)
    tags = Column(JSON, default=[], nullable=False)

    # AI metadata
    llm_provider_used = Column(String(50), nullable=True)
    prompt_tokens_used = Column(Integer, default=0)
    generation_cost_usd = Column(Float, default=0.0)

    celery_task_id = Column(String(255), nullable=True, index=True)

    channel = relationship("Channel", back_populates="content_items")
    scheduled_posts = relationship("ScheduledPost", back_populates="content_item")


# ─── Scheduled Post Model ────────────────────────────────────────────────────

class ScheduledPost(Base, UUIDMixin, TimestampMixin):
    """Scheduled publishing job."""
    __tablename__ = "scheduled_posts"

    channel_id = Column(UUID(as_uuid=True), ForeignKey("channels.id", ondelete="CASCADE"), nullable=False)
    content_item_id = Column(UUID(as_uuid=True), ForeignKey("content_items.id", ondelete="CASCADE"), nullable=False)
    social_account_id = Column(UUID(as_uuid=True), ForeignKey("social_accounts.id", ondelete="SET NULL"), nullable=True)
    platform = Column(Enum(PlatformType), nullable=False)
    scheduled_at = Column(DateTime(timezone=True), nullable=False, index=True)
    published_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(Enum(ContentStatus), default=ContentStatus.SCHEDULED, nullable=False)
    platform_post_id = Column(String(255), nullable=True)  # ID returned by platform after publish
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0)

    channel = relationship("Channel", back_populates="scheduled_posts")
    content_item = relationship("ContentItem", back_populates="scheduled_posts")
    social_account = relationship("SocialAccount", back_populates="scheduled_posts")


# ─── Task Log Model ──────────────────────────────────────────────────────────

class TaskLog(Base, UUIDMixin, TimestampMixin):
    """Tracks Celery background task executions."""
    __tablename__ = "task_logs"

    celery_task_id = Column(String(255), nullable=False, index=True)
    task_name = Column(String(255), nullable=False)
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING, nullable=False)
    input_data = Column(JSON, nullable=True)
    result_data = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    finished_at = Column(DateTime(timezone=True), nullable=True)
    duration_seconds = Column(Float, nullable=True)


# ─── TrendItem Model ─────────────────────────────────────────────────────────

class TrendItem(Base, UUIDMixin, TimestampMixin):
    """Trending topics crawled from various platforms."""
    __tablename__ = "trend_items"

    source_platform = Column(String(50), nullable=False)   # reddit, douyin, google_trends
    title = Column(String(500), nullable=False)
    url = Column(Text, nullable=True)
    score = Column(Float, default=0.0)
    sentiment = Column(String(20), nullable=True)
    keywords = Column(JSON, default=[])
    raw_data = Column(JSON, nullable=True)
    is_processed = Column(Boolean, default=False)
    language = Column(String(10), default="en")
