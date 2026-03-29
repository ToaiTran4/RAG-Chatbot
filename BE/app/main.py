from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import rag_api

app = FastAPI(
    title="RAG Backend - Professional Structure",
    description="Backend for RAG application using FastAPI, Gemini, and Qdrant with a professional project structure.",
    version="1.0.0"
)

# Thêm cấu hình CORS để Frontend (React) có thể gọi API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Trong sản xuất nên giới hạn origins cụ thể (ví dụ: ["http://localhost:5173"])
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(rag_api.router, prefix="/api/v1/rag", tags=["RAG"])

@app.get("/", tags=["Health Check"])
async def root():
    return {"message": "Welcome to the RAG API"}
