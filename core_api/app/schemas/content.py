from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid
from app.models.models import AgentType, ContentStatus, PlatformType


# ─── Channel Schemas ─────────────────────────────────────────────────────────

class ChannelCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    niche: Optional[str] = None
    description: Optional[str] = None
    target_language: str = "vi"
    agent_type: AgentType = AgentType.FACELESS
    system_prompt_override: Optional[str] = None
    config: Dict[str, Any] = {}


class ChannelUpdate(BaseModel):
    name: Optional[str] = None
    niche: Optional[str] = None
    description: Optional[str] = None
    system_prompt_override: Optional[str] = None
    config: Optional[Dict[str, Any]] = None


class ChannelOut(BaseModel):
    id: uuid.UUID
    name: str
    niche: Optional[str]
    description: Optional[str]
    target_language: str
    agent_type: AgentType
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ─── Content Schemas ──────────────────────────────────────────────────────────

class ContentGenerateRequest(BaseModel):
    channel_id: uuid.UUID
    topic: str = Field(..., min_length=3)
    style: Optional[str] = "educational"           # educational | entertainment | news
    duration_seconds: Optional[int] = 60           # target video length
    platform: PlatformType = PlatformType.YOUTUBE
    extra_instructions: Optional[str] = None


class ContentItemOut(BaseModel):
    id: uuid.UUID
    channel_id: uuid.UUID
    title: str
    script: Optional[str]
    hook: Optional[str]
    status: ContentStatus
    audio_path: Optional[str]
    video_path: Optional[str]
    thumbnail_path: Optional[str]
    tags: List[str]
    seo_title: Optional[str]
    seo_description: Optional[str]
    celery_task_id: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Schedule Schemas ─────────────────────────────────────────────────────────

class SchedulePostRequest(BaseModel):
    content_item_id: uuid.UUID
    social_account_id: uuid.UUID
    platform: PlatformType
    scheduled_at: datetime


class ScheduledPostOut(BaseModel):
    id: uuid.UUID
    content_item_id: uuid.UUID
    platform: PlatformType
    scheduled_at: datetime
    published_at: Optional[datetime]
    status: ContentStatus
    platform_post_id: Optional[str]
    error_message: Optional[str]

    model_config = {"from_attributes": True}


# ─── Social Account Schemas ───────────────────────────────────────────────────

class SocialAccountCreate(BaseModel):
    platform: PlatformType
    username: str
    credentials: Dict[str, Any] = {}  # Will be encrypted before storage


class SocialAccountOut(BaseModel):
    id: uuid.UUID
    platform: PlatformType
    username: str
    is_active: bool
    last_used_at: Optional[datetime]

    model_config = {"from_attributes": True}


# ─── Generic Schemas ──────────────────────────────────────────────────────────

class TaskResponse(BaseModel):
    task_id: str
    status: str
    message: str


class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    size: int
    pages: int
