from fastapi import APIRouter, UploadFile, File, HTTPException
from app.models.rag_model import QueryRequest, QueryResponse
from app.services.rag_service import rag_service
from app.repositories.rag_repository import rag_repository

router = APIRouter()

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith((".pdf", ".docx")):
        raise HTTPException(status_code=400, detail="Chỉ hỗ trợ file PDF hoặc Word (.docx)")
    return await rag_service.process_and_store_document(file)

@router.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    answer = await rag_service.query_rag(request.query, request.filenames)
    return QueryResponse(answer=answer)

@router.get("/documents")
async def get_documents():
    docs = rag_repository.get_uploaded_documents()
    return {"documents": docs}

@router.get("/check-db")
async def check_db_connection():
    try:
        # Chỉ kiểm tra kết nối cơ bản thay vì gọi logic phức tạp
        rag_repository.client.get_collections()
        return {"status": "ok", "message": "Kết nối tới Qdrant Vector DB thành công."}
    except Exception as e:
        print(f"Lỗi check-db: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Không thể kết nối tới Qdrant: {str(e)}")

@router.get("/check-model")
async def check_model_connection():
    try:
        # Thử tạo một truy vấn ngắn để kiểm tra model
        await rag_service.llm.ainvoke("Hello")
        return {"status": "ok", "message": "Kết nối tới Google Gemini Model thành công."}
    except Exception as e:
        print(f"Lỗi check-model: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Không thể kết nối tới Gemini: {str(e)}")
