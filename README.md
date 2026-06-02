# MMO AI Agents System 🤖🎬

Hệ thống tự động hóa sản xuất nội dung video ngắn (TikTok, YouTube Shorts), bài viết SEO và tự động đăng bài tối ưu chi phí theo mô hình **Hybrid (Cloud + Local)**.

---

## 1. Kiến trúc tổng thể (High-level Architecture)
Hệ thống được chia thành 5 cụm service được đóng gói qua Docker:
1. **API Gateway & Core Logic (FastAPI)**: Quản lý API, người dùng, niches/kênh, và lên lịch đăng bài.
2. **Message Broker & Cache (Redis & PostgreSQL)**: Điều phối hàng đợi tác vụ và lưu trữ data.
3. **AI Engine (LLM Router & RAG)**: Tự động routing giữa các API LLM (Gemini, OpenAI, Claude) và lưu trữ Vector DB (Milvus) làm hệ thống RAG thông tin ngữ cảnh.
4. **Media Generation Workers (Celery)**: Chạy ngầm xử lý tạo ảnh (Stable Diffusion), đọc tiếng (Matcha-TTS), và render video (FFmpeg).
5. **Publishing & Crawling Agents**: Auto-post lên YouTube Shorts, TikTok, WordPress và thu thập trend trên Reddit/Google Trends.

---

## 2. Cấu trúc thư mục dự án
```plaintext
mmo-ai-agents-system/
│
├── core_api/                     # Cụm Backend chính (FastAPI)
│   ├── app/
│   │   ├── api/                  # API Endpoints (Auth, Channels, Content, Scheduler)
│   │   ├── core/                 # Cấu hình config, bảo mật JWT, database engine
│   │   ├── models/               # SQLAlchemy Models (PostgreSQL ORM)
│   │   ├── schemas/              # Pydantic validation schemas
│   │   └── main.py               # Entrypoint FastAPI
│   ├── requirements.txt          # Python dependencies của Backend
│   └── Dockerfile                # API Container build file
│
├── ai_engine/                    # Cụm xử lý LLM & Vector DB
│   ├── agents/                   # Agent logic (Faceless, SEO, Trend Hunter)
│   ├── llm_router/               # Tự động điều hướng & tính toán cost cho LLMs
│   ├── rag_system/               # Tích hợp Milvus Vector DB làm RAG
│   └── prompts/                  # Chứa system prompts cấu hình agent personality
│
├── media_workers/                # Cụm Celery worker xử lý render nặng
│   ├── tts_engine/               # Module Text-to-Speech (Matcha-TTS & ElevenLabs)
│   ├── video_renderer/           # Kịch bản FFmpeg ghép audio + images + subtitles
│   ├── image_gen/                # Sinh ảnh minh họa qua Stable Diffusion/DALL-E
│   ├── tasks.py                  # Định nghĩa Celery Tasks & Workflow pipeline
│   └── Dockerfile.worker         # Worker Container build file
│
├── scrapers_publishers/          # Cụm tương tác platform ngoài
│   ├── crawlers/                 # Cào trend Reddit, Google Trends
│   └── publishers/               # Tự động đăng video, viết bài SEO
│
├── infrastructure/               # Cấu hình deployment
│   ├── docker-compose.yml        # Điều phối các container
│   └── nginx.conf                # Reverse proxy
│
└── .env.example                  # File cấu hình biến môi trường mẫu
```

---

## 3. Chiến lược triển khai Hybrid (Tối ưu chi phí)
Để không tốn hàng nghìn USD thuê server GPU cloud, bạn triển khai theo mô hình **Hybrid**:
1. **Cloud Server ($10-$20/tháng)**:
   - Chạy các dịch vụ online 24/7 cần IP sạch: `nginx`, `core_api`, `postgres`, `redis`, và các scraper tự động.
2. **Local Workstation (Máy trạm cá nhân cấu hình cao)**:
   - Chạy `celery_worker` lắng nghe queue từ Redis trên Cloud.
   - Khi có task render, Local Worker sẽ kéo data, dùng card đồ họa (NVIDIA) tại nhà để chạy sinh ảnh (Stable Diffusion), sinh tiếng (Matcha-TTS) và render FFmpeg, sau đó đẩy video thành phẩm ngược lại Cloud để đăng.

---

## 4. Hướng dẫn cài đặt & Chạy nhanh (Quick Start)

### Bước 1: Thiết lập môi trường
Copy file `.env.example` thành `.env` và điền đầy đủ API key của bạn:
```bash
cp .env.example .env
```

### Bước 2: Khởi động hệ thống qua Docker Compose
Di chuyển vào thư mục `infrastructure` và start toàn bộ services:
```bash
cd infrastructure
docker-compose up -d --build
```

### Bước 3: Truy cập tài liệu API (Swagger Docs)
Mở trình duyệt truy cập:
- `http://localhost/docs` (qua cổng Nginx Proxy)
- Bạn có thể thực hiện đăng ký tài khoản, đăng nhập, kết nối kênh/niche và bắt đầu ra lệnh tạo kịch bản video/bài viết tự động.

---

## 5. Luồng xử lý tạo video tự động (Workflow)
Khi bạn gọi endpoint `/api/v1/content/generate`:
```mermaid
graph TD
    A[FastAPI Gateway] -->|Nhận Topic| B(Tạo Celery Chain Pipeline)
    B --> C[Step 1: AI Agent sinh Script & Tags qua Gemini/GPT]
    C --> D[Step 2: TTS Engine sinh giọng đọc từ kịch bản]
    D --> E[Step 3: Image Generator sinh loạt ảnh minh họa tương ứng]
    E --> F[Step 4: FFmpeg kết hợp ảnh + audio + tự sinh phụ đề]
    F --> G[Kết quả: Video MP4 hoàn chỉnh sẵn sàng đăng]
```
