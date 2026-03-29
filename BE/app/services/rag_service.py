from fastapi import UploadFile, HTTPException
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.chat_models import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from qdrant_client.http import models as rest
from app.core.config import settings
from app.repositories.rag_repository import rag_repository
from app.utils.document_helper import document_util
from typing import List, Optional

class RAGService:
    def __init__(self):
        if settings.USE_OLLAMA:
            self.llm = ChatOllama(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_LLM_MODEL,
                temperature=0
            )
        else:
            self.llm = ChatGoogleGenerativeAI(
                model=settings.LLM_MODEL,
                google_api_key=settings.GOOGLE_API_KEY,
                temperature=0
            )

    async def process_and_store_document(self, file: UploadFile):
        try:
            texts = document_util.save_and_load_document(file)
            rag_repository.add_documents(texts)
            return {"message": f"Đã tải và xử lý thành công: {file.filename}"}
        except Exception as e:
            print(f"Lỗi khi xử lý tài liệu: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))

    async def query_rag(self, query: str, filenames: Optional[List[str]] = None):
        try:
            vector_store = rag_repository.get_vector_store()
            
            search_kwargs = {"k": settings.TOP_K}
            
            # Áp dụng bộ lọc nếu có danh sách file được chọn
            if filenames:
                # Chuyển đổi tên file hiển thị sang tên file lưu trong metadata (có prefix 'temp_')
                # Lưu ý: Metadata 'source' có thể chứa 'temp_' do loader tạo ra
                meta_filenames = [f"temp_{f}" for f in filenames] + filenames
                
                search_kwargs["filter"] = rest.Filter(
                    should=[
                        rest.FieldCondition(
                            key="metadata.source",
                            match=rest.MatchAny(any=meta_filenames)
                        ),
                        rest.FieldCondition(
                            key="source",
                            match=rest.MatchAny(any=meta_filenames)
                        )
                    ]
                )

            # Cấu hình lấy TOP_K đoạn gần nhất
            retriever = vector_store.as_retriever(search_kwargs=search_kwargs)

            # Thiết lập Prompt mẫu
            template = """Bạn là một trợ lý AI thông minh. Sử dụng các đoạn ngữ cảnh sau đây để trả lời câu hỏi. 
            Nếu bạn không biết câu trả lời, hãy nói rằng bạn không biết, đừng cố bịa ra câu trả lời.
            
            Ngữ cảnh: {context}
            
            Câu hỏi: {question}
            
            Trả lời:"""
            
            prompt = ChatPromptTemplate.from_template(template)

            # Tạo chuỗi xử lý LCEL (hiện đại hơn RetrievalQA)
            rag_chain = (
                {"context": retriever, "question": RunnablePassthrough()}
                | prompt
                | self.llm
                | StrOutputParser()
            )

            result = rag_chain.invoke(query)
            return result
        except Exception as e:
            print(f"Lỗi khi truy vấn RAG: {str(e)}")
            # Nếu lỗi là do chưa có dữ liệu, hãy thử trả lời bằng LLM thuần túy
            try:
                print("Đang thử trả lời bằng LLM thuần túy vì lỗi RAG...")
                normal_chain = prompt | self.llm | StrOutputParser()
                result = normal_chain.invoke({"context": "Không có tài liệu nào được cung cấp.", "question": query})
                return result
            except Exception as llm_error:
                print(f"Lỗi LLM thuần túy: {str(llm_error)}")
                raise HTTPException(status_code=500, detail=str(e))

rag_service = RAGService()
