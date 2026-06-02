from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache
from typing import Optional
import os


class Settings(BaseSettings):
    # Application
    app_env: str = Field("development", env="APP_ENV")
    app_secret_key: str = Field(..., env="APP_SECRET_KEY")
    app_debug: bool = Field(False, env="APP_DEBUG")
    app_host: str = Field("0.0.0.0", env="APP_HOST")
    app_port: int = Field(8000, env="APP_PORT")
    app_name: str = "MMO AI Agents System"
    app_version: str = "1.0.0"

    # Database
    database_url: str = Field(..., env="DATABASE_URL")
    db_pool_size: int = 10
    db_max_overflow: int = 20

    # Redis / Celery
    redis_url: str = Field("redis://redis:6379/0", env="REDIS_URL")
    celery_broker_url: str = Field("redis://redis:6379/1", env="CELERY_BROKER_URL")
    celery_result_backend: str = Field("redis://redis:6379/2", env="CELERY_RESULT_BACKEND")

    # Milvus
    milvus_host: str = Field("milvus", env="MILVUS_HOST")
    milvus_port: int = Field(19530, env="MILVUS_PORT")

    # JWT
    jwt_secret_key: str = Field(..., env="JWT_SECRET_KEY")
    jwt_algorithm: str = Field("HS256", env="JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(60, env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    jwt_refresh_token_expire_days: int = Field(30, env="JWT_REFRESH_TOKEN_EXPIRE_DAYS")

    # LLM
    gemini_api_key: Optional[str] = Field(None, env="GEMINI_API_KEY")
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    default_llm_provider: str = Field("gemini", env="DEFAULT_LLM_PROVIDER")
    default_gemini_model: str = Field("gemini-2.0-flash", env="DEFAULT_GEMINI_MODEL")
    fallback_llm_provider: str = Field("openai", env="FALLBACK_LLM_PROVIDER")
    fallback_openai_model: str = Field("gpt-4o-mini", env="FALLBACK_OPENAI_MODEL")

    # TTS
    tts_engine: str = Field("matcha", env="TTS_ENGINE")
    elevenlabs_api_key: Optional[str] = Field(None, env="ELEVENLABS_API_KEY")
    matcha_tts_url: str = Field("http://matcha-tts:5001", env="MATCHA_TTS_URL")

    # Image Gen
    stable_diffusion_url: str = Field("http://stable-diffusion:7860", env="STABLE_DIFFUSION_URL")
    image_gen_provider: str = Field("stable_diffusion", env="IMAGE_GEN_PROVIDER")
    midjourney_api_key: Optional[str] = Field(None, env="MIDJOURNEY_API_KEY")

    # Storage
    storage_backend: str = Field("local", env="STORAGE_BACKEND")
    local_media_path: str = Field("/app/media", env="LOCAL_MEDIA_PATH")
    s3_bucket_name: Optional[str] = Field(None, env="S3_BUCKET_NAME")
    s3_access_key: Optional[str] = Field(None, env="S3_ACCESS_KEY")
    s3_secret_key: Optional[str] = Field(None, env="S3_SECRET_KEY")
    s3_region: Optional[str] = Field(None, env="S3_REGION")

    # Reddit
    reddit_client_id: Optional[str] = Field(None, env="REDDIT_CLIENT_ID")
    reddit_client_secret: Optional[str] = Field(None, env="REDDIT_CLIENT_SECRET")
    reddit_username: Optional[str] = Field(None, env="REDDIT_USERNAME")
    reddit_password: Optional[str] = Field(None, env="REDDIT_PASSWORD")

    # TikTok
    tiktok_session_id: Optional[str] = Field(None, env="TIKTOK_SESSION_ID")
    tiktok_csrf_token: Optional[str] = Field(None, env="TIKTOK_CSRF_TOKEN")

    # YouTube
    youtube_api_key: Optional[str] = Field(None, env="YOUTUBE_API_KEY")
    youtube_client_id: Optional[str] = Field(None, env="YOUTUBE_CLIENT_ID")
    youtube_client_secret: Optional[str] = Field(None, env="YOUTUBE_CLIENT_SECRET")

    # WordPress
    wordpress_url: Optional[str] = Field(None, env="WORDPRESS_URL")
    wordpress_username: Optional[str] = Field(None, env="WORDPRESS_USERNAME")
    wordpress_app_password: Optional[str] = Field(None, env="WORDPRESS_APP_PASSWORD")

    # Logging
    log_level: str = Field("INFO", env="LOG_LEVEL")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"



@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
