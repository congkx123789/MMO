import time
from contextlib import asynccontextmanager
from dotenv import load_dotenv
load_dotenv()  # Propagate .env parameters into os.environ

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.core.config import settings
from app.core.database import create_tables
from app.api import auth, channels, content, scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info(f"🚀 Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"🌍 Environment: {settings.app_env}")
    
    # Create DB tables (use Alembic migrations in production)
    try:
        await create_tables()
        logger.info("✅ Database tables verified/created")
    except Exception as e:
        logger.warning(f"⚠️  DB table creation skipped: {e}")

    yield

    logger.info("👋 Shutting down MMO AI Agents System")


# ─── FastAPI Application ─────────────────────────────────────────────────────

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    ## MMO AI Agents System API
    
    Hệ thống tự động hóa nội dung AI cho MMO (Make Money Online) với:
    - 🤖 **AI Script Generation**: Gemini Flash/Pro, GPT-4o-mini
    - 🎙️ **Text-to-Speech**: Matcha-TTS self-hosted
    - 🎬 **Video Rendering**: FFmpeg automation
    - 📅 **Post Scheduling**: Đăng bài tự động lên TikTok, YouTube, Reddit
    - 📊 **RAG System**: Vector search với Milvus
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ─── Middleware ───────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.app_debug else ["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start
    logger.info(
        f"{request.method} {request.url.path} → {response.status_code} "
        f"({duration * 1000:.1f}ms)"
    )
    return response


# ─── Global Error Handler ─────────────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled error on {request.url.path}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "type": type(exc).__name__},
    )


# ─── Health Check ─────────────────────────────────────────────────────────────

@app.get("/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "version": settings.app_version,
        "environment": settings.app_env,
    }


@app.get("/", tags=["System"])
async def root():
    return {
        "message": "MMO AI Agents System",
        "docs": "/docs",
        "version": settings.app_version,
    }


# ─── Routers ──────────────────────────────────────────────────────────────────

API_PREFIX = "/api/v1"

app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(channels.router, prefix=API_PREFIX)
app.include_router(content.router, prefix=API_PREFIX)
app.include_router(scheduler.router, prefix=API_PREFIX)
