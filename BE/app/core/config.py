import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    QDRANT_URL = os.getenv("QDRANT_URL")
    QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
    COLLECTION_NAME = "rag_documents_local"
    # GPT4All thường có size là 384 cho model mặc định all-MiniLM-L6-v2
    EMBEDDING_SIZE = 384 
    LLM_MODEL = "gemini-2.5-flash"
    
    # Cấu hình RAG
    CHUNK_SIZE = 1000       # Độ dài mỗi đoạn văn bản
    CHUNK_OVERLAP = 200    # Độ chồng lấp giữa các đoạn
    TOP_K = 3              # Số lượng đoạn văn bản gần nhất được lấy ra
    MAX_FILE_SIZE_MB = 10  # Giới hạn file tải lên (MB)

    # Cấu hình Ollama
    USE_OLLAMA = os.getenv("USE_OLLAMA", "false").lower() == "true"
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_LLM_MODEL = os.getenv("OLLAMA_LLM_MODEL", "llama3")
    OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    # Kích thước embedding của nomic-embed-text là 768
    OLLAMA_EMBEDDING_SIZE = 768

settings = Settings()
