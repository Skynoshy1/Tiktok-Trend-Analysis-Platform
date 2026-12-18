<div align="center">

# ⚡ TikPulse AI

**Hệ thống phân tích DNA kênh TikTok, chẩn đoán nội dung, tìm video tham khảo thực tế & đề xuất kịch bản chuẩn ngách bằng AI**

[![CI/CD](https://img.shields.io/badge/GitHub%20Actions-Docker%20Hub-2088FF?style=for-the-badge&logo=github-actions&logoColor=white)](https://github.com/Skynoshy1/TikPulse-AI/actions)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![Docker](https://img.shields.io/badge/Docker-CPU--Only%20Optimized-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Supabase](https://img.shields.io/badge/Database-Supabase-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white)](https://supabase.com/)

</div>

---

## 📖 Giới thiệu dự án

**TikPulse AI** giúp nhà sáng tạo nội dung (Creators) và đội ngũ Marketing hiểu rõ **bản sắc thực sự (Channel DNA)** của một kênh TikTok công khai dựa trên **lời thoại thật trong video (ASR)** chứ không chỉ đoán mò qua caption. Từ đó, hệ thống tự động tìm kiếm các **video tham khảo đang có tương tác tốt trên TikTok**, chẩn đoán điểm yếu/điểm mạnh của kênh so với mặt bằng chung, và sinh ra **ý tưởng + kịch bản quay chi tiết** có bằng chứng xác thực.

### ✨ Tính năng nổi bật

| Tính năng | Mô tả chi tiết |
| :--- | :--- |
| 🎙️ **Nghe & Hiểu lời thoại thật (ASR)** | Tự động tải audio tạm từ video công khai, chuyển giọng nói thành văn bản bằng `faster-whisper`, chuẩn hóa tiếng Việt/teencode và xóa file audio ngay sau khi xử lý. |
| 🧬 **Phân tích Channel DNA & Ngách** | Tạo embedding ngữ nghĩa (`BGE-M3`) kết hợp LLM (`Gemini`) để xác định tuyến nội dung, tệp khán giả và phong cách thể hiện riêng của từng kênh. |
| 🩺 **Chẩn đoán kênh (Channel Diagnosis)** | So sánh tỷ lệ tương tác của kênh với mặt bằng các kênh cùng ngách, chỉ ra **Vấn đề đang gặp phải** và **Giải pháp cải thiện** kèm dẫn chứng cụ thể. |
| 🎯 **Tìm Video tham khảo thực tế** | Tự động tìm kiếm video công khai trên TikTok theo chủ đề kênh, lọc ngưỡng tương tác cao (`>= 10.000` lượt xem, `>= 1.000` lượt thích) và đánh giá độ phù hợp khán giả. Phân tách rõ nhóm **Cùng chủ đề** và **Ngoài chủ đề · Chỉ học cách quay dựng**. |
| 🔥 **Trend & Âm nhạc phù hợp** | Tổng hợp xu hướng từ video tham khảo thật và phong cách kênh, kèm **link âm thanh/nhạc trực tiếp** trên TikTok để nghe thử và hướng dẫn cách quay. |
| 💡 **Ý tưởng & Citation Validator** | Sinh ý tưởng video với câu mở đầu 3 giây, các cảnh quay chi tiết và kiểm tra tính xác thực qua `Citation Validator` (không bịa số liệu, không bịa link). |
| ⚡ **Cache 30 phút & Tối ưu tài nguyên** | Lưu tạm báo cáo 30 phút trên trình duyệt (`localStorage`) để reload không bị mất; giới hạn luồng CPU khi chạy ASR (`ASR_CONCURRENCY=1`, `ASR_CPU_THREADS=2`) giúp máy chạy êm, không quá tải. |

---

## 🏗️ Kiến trúc công nghệ

```text
TikPulse-AI/
├── frontend/          # React + TypeScript + Vite + Tailwind CSS (Nginx reverse proxy /api)
├── backend/           # FastAPI + faster-whisper + BGE-M3 + Gemini + yt-dlp + Supabase
├── scripts/           # Script khởi chạy (start-dev.ps1) & dọn dẹp Docker (docker-cleanup.ps1)
├── docs/              # Tài liệu hướng dẫn vận hành & dọn dung lượng Docker
├── docker-compose.yml # Cấu hình chạy local (hot-reload backend, volume model_cache)
└── .github/workflows/ # CI/CD tự động test, build & push image lên Docker Hub
```

---

## 🚀 Hướng dẫn cài đặt & khởi chạy (Dành cho người mới)

### Yêu cầu hệ thống
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (đang mở và chạy ổn định)
- [Git](https://git-scm.com/)
- Kết nối Internet (để tải model lần đầu và phân tích kênh TikTok)

### Bước 1: Tạo file cấu hình môi trường
Mở PowerShell tại thư mục gốc của dự án (`c:\Uni\TikPulse AI\Development`) và chạy lệnh sau để tạo `backend/.env` từ file mẫu (nếu chưa có):

```powershell
if (Test-Path backend/.env) {
    Write-Host "backend/.env đã tồn tại; giữ nguyên và chỉnh sửa nếu cần."
} else {
    Copy-Item .env.example backend/.env
}
notepad backend/.env
```

Điền các biến môi trường cần thiết vào `backend/.env`:
- `SUPABASE_URL` và `SUPABASE_SECRET_KEY`: **Bắt buộc** để backend lưu trữ và truy xuất dữ liệu.
- `GEMINI_API_KEY`: **Khuyên dùng** để bật phân tích chuyên sâu, chẩn đoán kênh và sinh kịch bản bằng Gemini (nếu bỏ trống, hệ thống sẽ dùng chế độ fallback cơ bản).

> ⚠️ **Lưu ý bảo mật:** Tuyệt đối không đưa file `.env` hoặc API key lên Git, ảnh chụp màn hình hay frontend.

### Bước 2: Khởi chạy hệ thống
Sử dụng script có sẵn để tự động dọn tiến trình Vite cũ (tránh lỗi `HTTP 404` trên cổng `5173`) và bật Docker Compose:

```powershell
.\scripts\start-dev.ps1
```

Hoặc chạy trực tiếp bằng Docker Compose:

```powershell
docker compose up --build
```

### Bước 3: Mở website
Truy cập trình duyệt tại địa chỉ: 👉 **http://localhost:5173**

---

## 🧭 Hướng dẫn sử dụng Website

1. **Nhập kênh TikTok cần phân tích**
   - Tại màn hình chính, nhập `@username` (ví dụ: `@schannelvn`, `@mystoragevn`, `@khoailangthang`) hoặc dán trực tiếp đường dẫn kênh TikTok vào ô tìm kiếm, sau đó bấm **Phân tích kênh**.
2. **Theo dõi thanh tiến độ thực tế**
   - Hệ thống sẽ hiển thị từng bước đang xử lý: *Kiểm tra kênh → Lấy video công khai → Nghe & chuyển lời thoại → Phân tích phong cách → Tìm video tham khảo → Tạo gợi ý → Tải báo cáo*.
   - Thanh tiến độ chỉ đạt `100%` khi toàn bộ báo cáo đã sẵn sàng hiển thị.
3. **Đọc kết quả theo 4 phần trực quan**
   - **01. Phân tích & Chẩn đoán:** Xem tóm tắt tuyến nội dung, tệp khán giả, tỷ lệ tương tác so với mặt bằng ngách và danh sách **Vấn đề + Giải pháp** cụ thể.
   - **02. Video đã phân tích & Video tham khảo:** Xem lưới ảnh bìa thật của các video trên kênh và các video tham khảo chất lượng cao (có nút **Mở video gốc trên TikTok →** để xem trực tiếp).
   - **03. Trend & Âm nhạc phù hợp:** Xem các xu hướng đang lên kèm link nhạc/âm thanh gốc và gợi ý góc quay.
   - **04. Ý tưởng kịch bản:** Xem câu mở đầu 3 giây, các cảnh quay chi tiết và tải toàn bộ báo cáo dưới dạng file Markdown (`.md`) ở góc trên bên phải.

> 💡 **Mẹo:** Kết quả phân tích được tự động lưu tạm trong **30 phút** trên trình duyệt. Nếu bạn lỡ bấm tải lại trang (F5), báo cáo vẫn được giữ nguyên mà không cần chờ phân tích lại.

---

## 🧹 Quản lý dung lượng Docker (Khuyên dùng trên Windows)

Sau nhiều lần build image tại máy cá nhân, build cache của Docker có thể chiếm nhiều dung lượng ổ đĩa. Dự án đã tích hợp sẵn script dọn dẹp an toàn tại `scripts/docker-cleanup.ps1`:

- **Kiểm tra dung lượng hiện tại (không xóa gì):**
  ```powershell
  .\scripts\docker-cleanup.ps1
  ```
- **Dọn phần tạm an toàn (giữ lại ~2GB cache mới nhất, không xóa model & container đang chạy):**
  ```powershell
  .\scripts\docker-cleanup.ps1 -Mode SafeClean -Force
  ```
- **Nén sâu file đĩa ảo `docker_data.vhdx` (chạy PowerShell với quyền Administrator sau khi đóng Docker Desktop):**
  ```powershell
  .\scripts\docker-cleanup.ps1 -Mode DeepCompact
  ```

Xem thêm chi tiết tại [docs/docker-local-cleanup.md](docs/docker-local-cleanup.md).

---

## 🧪 Kiểm thử & Build thủ công

### Chạy unit test Backend
```powershell
Set-Location backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m pytest tests --ignore=tests/test_supabase_integration.py -q
```

### Build Frontend Production
```powershell
Set-Location frontend
npm ci
npm run build
```

---

## 🔄 Quy trình CI/CD (GitHub Actions)

Mỗi khi code được push lên nhánh `main`, workflow [`.github/workflows/docker-publish.yml`](.github/workflows/docker-publish.yml) sẽ tự động:
1. Chạy kiểm thử Backend (`pytest`) và build thử Frontend (`npm run build`).
2. Build và push 2 Docker image tối ưu lên Docker Hub:
   - `skynoshy/tikpulse-backend` (`latest` và `sha-<commit>`)
   - `skynoshy/tikpulse-frontend` (`latest` và `sha-<commit>`)
3. Bước deploy lên server được khóa an toàn mặc định (`ENABLE_DEPLOY != true`) để tránh tự động ghi đè môi trường production khi chưa có xác nhận.
