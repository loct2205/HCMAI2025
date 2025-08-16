# AI Challenge 2025 - Multimedia Query Assistant

Hệ thống Trợ lý ảo thông minh hỗ trợ phân tích và truy xuất thông tin trong dữ liệu multimedia cho cuộc thi AI Challenge 2025.

## Tính năng chính

### Input Types
- **TEXT2IMAGE**: Chuyển đổi text thành hình ảnh
- **IMAGE2TEXT**: Phân tích nội dung hình ảnh thành text
- **TEXT -> KEY FRAME IN VIDEO**: Tìm frame quan trọng trong video từ mô tả text
- **ASK VISIONING IN VIDEO**: Truy vấn nội dung video
- **UPLOAD FILE TO ASK**: Upload file để phân tích

### AI Agents
- **Gemini API**: Google's Gemini models
- **ChatGPT API**: OpenAI GPT models  
- **Claude API**: Anthropic Claude models

### Web Interface
- Frontend: React.js
- Backend: FastAPI (Python)
- Database: SQLite
- Real-time logs và progress tracking

## Cài đặt và chạy

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm start
```

## Cấu trúc dự án

```
AIHCM2025/
├── backend/           # FastAPI backend
├── frontend/          # React frontend
├── docker/           # Docker configurations
├── docs/             # Competition documentation
└── README.md
```

## API Endpoints

- `POST /api/text2image` -  text to image
- `POST /api/image2text` - Extract text from image
- `POST /api/video/keyframe` - Find key frames in video
- `POST /api/video/query` - Query video content
- `POST /api/upload` - Upload and analyze files
- `GET /api/history` - Get query history
- `GET /api/logs` - Get system logs

## Competition Format

Hệ thống hỗ trợ các dạng truy vấn theo yêu cầu cuộc thi:
- **Textual KIS**: Truy vấn dạng văn bản
- **Video KIS**: Truy vấn dạng video
- **Q&A**: Truy vấn hỏi đáp

## Deployment

Sử dụng Docker để deploy:
```bash
docker-compose up
``` 