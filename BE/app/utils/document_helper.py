import os
import shutil
from fastapi import UploadFile, HTTPException
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.core.config import settings

class DocumentUtil:
    @staticmethod
    def save_and_load_document(file: UploadFile):
        # Kiểm tra kích thước file
        file_size = 0
        file.file.seek(0, os.SEEK_END)
        file_size = file.file.tell()
        file.file.seek(0)
        
        max_size = settings.MAX_FILE_SIZE_MB * 1024 * 1024
        if file_size > max_size:
            raise HTTPException(status_code=400, detail=f"File quá lớn (tối đa {settings.MAX_FILE_SIZE_MB}MB)")

        temp_file_path = f"temp_{file.filename}"
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        try:
            if file.filename.endswith(".pdf"):
                loader = PyPDFLoader(temp_file_path)
            elif file.filename.endswith(".docx"):
                loader = Docx2txtLoader(temp_file_path)
            else:
                raise HTTPException(status_code=400, detail="Định dạng file không hỗ trợ")

            documents = loader.load()
            
            # Sử dụng các tham số cấu hình từ settings
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=settings.CHUNK_SIZE, 
                chunk_overlap=settings.CHUNK_OVERLAP,
                separators=["\n\n", "\n", ".", " ", ""] # Thứ tự ưu tiên khi cắt
            )
            
            return text_splitter.split_documents(documents)
        finally:
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)

document_util = DocumentUtil()
