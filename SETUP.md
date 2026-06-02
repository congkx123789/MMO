# MMO AI Agents System - Hướng dẫn Cài đặt & Vận hành (SETUP)

Tài liệu này hướng dẫn chi tiết cách cài đặt, cấu hình và chạy hệ thống MMO AI Agents tự động sản xuất nội dung đa kênh và SEO trên máy tính mới sử dụng Docker.

---

## 🛠️ Yêu cầu Hệ thống (Prerequisites)

Trước khi bắt đầu, hãy đảm bảo máy tính của bạn đã cài đặt các công cụ sau:
1. **Docker & Docker Compose**: Để đóng gói và chạy các dịch vụ (PostgreSQL, Redis, Celery, FastAPI, Next.js, Nginx).
2. **Git**: Để quản lý mã nguồn.
3. **Node.js (phiên bản >= 20.9.0)**: Nếu bạn muốn chạy/phát triển frontend dashboard trực tiếp trên máy host thay vì chạy qua Docker (tuy nhiên Docker đã đóng gói sẵn Node v20).

---

## 📁 Cấu trúc dự án chính

```plaintext
mmo-ai-agents-system/
│
├── core_api/                     # FastAPI Backend chính
│   ├── app/                      # Routes, Schema, Models, Core Logic
│   └── Dockerfile                # Docker build backend
│
├── media_workers/                # Các Agent chạy ngầm tạo kịch bản, giọng đọc, ảnh, render video
│   ├── tasks.py                  # Các Celery Tasks điều phối kịch bản & render
│   └── Dockerfile.worker         # Docker build Celery worker & beat
│
├── frontend_dashboard/           # Dashboard UI (Next.js, TypeScript, Tailwind CSS, Zustand, Recharts)
│   ├── src/app/                  # Màn hình Analytics, Faceless, Live Commerce, Outreach, SEO
│   └── Dockerfile.frontend       # Docker build Next.js Dashboard
│
├── infrastructure/               # Cấu hình Deploy & Gateway
│   ├── docker-compose.yml        # Docker Compose chứa 7 containers
│   └── nginx.conf                # Nginx Reverse Proxy Gateway
│
├── scratch/                      # Script test tự động
│   └── test_api.py               # Script test khởi tạo dữ liệu DB và test API backend
│
└── .env                          # File cấu hình biến môi trường (Database, API Keys...)
```

---

## 🚀 Các Bước Cài Đặt và Khởi Chạy

### Bước 1: Clone mã nguồn về máy mới
```bash
git clone https://github.com/congkx123789/MMO.git
cd MMO
```

### Bước 2: Thiết lập cấu hình Môi trường (`.env`)
Tạo file `.env` tại thư mục gốc của dự án từ file mẫu:
```bash
cp .env.example .env
```
Mở file `.env` bằng trình chỉnh sửa của bạn và thiết lập các API Keys cần thiết:
```env
# ─── DATABASE CONFIG ───────────────────────────────────
DATABASE_URL=postgresql://mmo_user:mmo_password@postgres:5432/mmo_db

# ─── REDIS CONFIG ──────────────────────────────────────
REDIS_URL=redis://redis:6379/0

# ─── JWT AUTH SECURITY ──────────────────────────────────
SECRET_KEY=supersecretjwtkeyforlocaldevelopment1234567890
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# ─── AI MODELS PROVIDERS ──────────────────────────────
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
```

### Bước 3: Khởi chạy toàn bộ hệ thống bằng Docker Compose
Di chuyển vào thư mục `infrastructure/` và chạy lệnh sau để build và khởi chạy tất cả 7 dịch vụ chạy song song:
```bash
cd infrastructure
docker compose up -d --build
```
Lệnh này sẽ tự động khởi động các containers sau:
1. `mmo_postgres`: Cơ sở dữ liệu PostgreSQL.
2. `mmo_redis`: Hàng đợi Celery Task.
3. `mmo_core_api`: API Backend FastAPI (lắng nghe cổng 8000 nội bộ).
4. `mmo_celery_worker`: Worker sinh kịch bản AI, vẽ ảnh, TTS giọng nói, render video ngầm.
5. `mmo_celery_beat`: Scheduler kích hoạt tác vụ chạy theo lịch trình.
6. `mmo_frontend`: Dashboard Next.js (lắng nghe cổng 3000 nội bộ).
7. `mmo_nginx`: Gateway Reverse Proxy (lắng nghe cổng `80` trên máy host).

Kiểm tra trạng thái các container đang chạy:
```bash
docker compose ps
```

---

## 🧪 Khởi Tạo Dữ Liệu Test & Kiểm Tra Kết Nối API

Hệ thống cung cấp một script Python để tự động tạo tài khoản Admin, đăng ký các Kênh MMO test và gửi thử yêu cầu tạo video:
1. Cài đặt thư viện `requests` trên máy của bạn (nếu chưa có):
   ```bash
   pip install requests
   ```
2. Chạy script test:
   ```bash
   python scratch/test_api.py
   ```
*Script sẽ in ra kết quả đăng ký tài khoản thành công, đăng nhập nhận JWT Token, tạo kênh và kích hoạt pipeline Celery.*

---

## 🖥️ Hướng dẫn Sử dụng Giao diện (Frontend Dashboard)

Mở trình duyệt web của bạn và truy cập địa chỉ:
👉 **`http://localhost`** (cổng 80 mặc định của Nginx).

### Đăng nhập bằng tài khoản test mặc định:
* **Tên đăng nhập (Email)**: `test_mmo@example.com`
* **Mật khẩu (Password)**: `strongpassword123`

### 💡 Các chức năng chính để test:
* **Màn hình Tổng Quan (Analytics)**: Hiển thị biểu đồ Recharts đo lường chi phí gọi API mô hình LLM (Gemini/OpenAI) và lượng view TikTok/YouTube.
* **Màn hình Faceless Agents (Tự động tạo video)**:
  1. Chọn kênh MMO.
  2. Gõ tiêu đề chủ đề video mới (Ví dụ: *Làm sao để tiết kiệm 10 triệu đầu tiên*).
  3. Chọn phong cách video & thời lượng $\rightarrow$ nhấn **Kích hoạt Pipeline**.
  4. Xem tiến độ Celery Worker thực hiện ngầm trôi lên bảng theo dõi trạng thái.
* **Màn hình Live Commerce (MC ảo & Live Chat)**:
  - Nhấn **Bắt đầu Livestream** để mở trình giả lập MC ảo.
  - Theo dõi bình luận khách hàng trôi qua WebSockets, AI tự động phân tích ý định (Hỏi giá, Hỏi size...) và sinh câu trả lời tự động cho MC.
* **Outreach Campaigns & SEO Arbitrage**: Trình điều khiển các chiến dịch rải comment/DMs trên Reddit và tự động viết bài đăng lên WordPress.

---

## 🛠️ Một số lệnh debug hữu ích

* **Xem log của Backend API**:
  ```bash
  docker logs -f mmo_core_api
  ```
* **Xem log của Celery Background Worker (Render video, voice)**:
  ```bash
  docker logs -f mmo_celery_worker
  ```
* **Xem log của Dashboard Frontend Next.js**:
  ```bash
  docker logs -f mmo_frontend
  ```
* **Khởi động lại một dịch vụ cụ thể (Ví dụ: Nginx Gateway)**:
  ```bash
  docker restart mmo_nginx
  ```
* **Dừng toàn bộ hệ thống**:
  ```bash
  docker compose down -v
  ```
