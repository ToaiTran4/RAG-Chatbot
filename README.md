# Hệ thống RAG (Retrieval-Augmented Generation)

Đây là một dự án đầy đủ (Full-stack) triển khai kỹ thuật RAG để truy xuất thông tin từ tài liệu cá nhân và trả lời câu hỏi dựa trên ngữ cảnh đó.

## Cấu trúc dự án

Dự án được chia làm hai phần chính:
- **BE (Backend)**: Xử lý logic nghiệp vụ, nhúng tài liệu (embedding), lưu trữ vào cơ sở dữ liệu vector và gọi API của mô hình ngôn ngữ lớn (LLM).
- **FE (Frontend)**: Giao diện người dùng được xây dựng bằng React và Vite, cho phép tải lên tài liệu và đặt câu hỏi.

## Công nghệ sử dụng

### Backend (Python)
- **FastAPI**: Framework web hiệu năng cao.
- **LangChain**: Thư viện mạnh mẽ để xây dựng các ứng dụng LLM.
- **Google Gemini API**: Mô hình ngôn ngữ lớn được sử dụng để tạo câu trả lời.
- **Qdrant**: Cơ sở dữ liệu vector để lưu trữ và truy xuất các đoạn văn bản.
- **GPT4All**: Hỗ trợ các mô hình ngôn ngữ chạy cục bộ (tùy chọn).
- **PyPDF / docx2txt**: Xử lý các định dạng tài liệu PDF và Word.

### Frontend (React)
- **Vite**: Công cụ xây dựng nhanh cho dự án web hiện đại.
- **React 19**: Thư viện UI phổ biến.
- **Tailwind CSS**: Framework CSS để thiết kế giao diện nhanh chóng và đẹp mắt.
- **Lucide-React**: Bộ icon đẹp và nhẹ.
- **Axios**: Thư viện gọi API.

## Hướng dẫn cài đặt

### 1. Backend
Di chuyển vào thư mục `BE`:
```bash
cd BE
pip install -r requirements.txt
```
Tạo file `.env` trong thư mục `BE` và thêm API Key của bạn:
```env
GOOGLE_API_KEY=your_google_api_key
QDRANT_URL=your_qdrant_url
QDRANT_API_KEY=your_qdrant_api_key
```
Chạy backend:
```bash
python run.py
```

### 2. Frontend
Di chuyển vào thư mục `FE`:
```bash
cd FE
npm install
```
Tạo file `.env` trong thư mục `FE`:
```env
VITE_API_URL=http://localhost:8000/api/v1
```
Chạy frontend:
```bash
npm run dev
```

## Tính năng chính
- Tải lên tài liệu (PDF, DOCX, TXT).
- Tự động chia nhỏ văn bản (Text Splitting) và tạo embedding.
- Lưu trữ vào cơ sở dữ liệu vector Qdrant.
- Truy vấn thông tin chính xác dựa trên ngữ cảnh từ tài liệu đã tải lên.
- Giao diện chat thân thiện và trực quan.
