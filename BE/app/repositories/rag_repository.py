from langchain_community.embeddings import GPT4AllEmbeddings, OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http import models as rest
from app.core.config import settings
from typing import List, Set
import os

class RAGRepository:
    def __init__(self):
        self.client = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY
        )
        # Sử dụng Ollama hoặc GPT4AllEmbeddings (Local)
        if settings.USE_OLLAMA:
            self.embeddings = OllamaEmbeddings(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_EMBED_MODEL
            )
            self.embedding_size = settings.OLLAMA_EMBEDDING_SIZE
            self.collection_name = f"{settings.COLLECTION_NAME}_ollama"
        else:
            self.embeddings = GPT4AllEmbeddings()
            self.embedding_size = settings.EMBEDDING_SIZE
            self.collection_name = settings.COLLECTION_NAME

    def _ensure_collection_exists(self):
        try:
            collections = self.client.get_collections().collections
            exists = any(c.name == self.collection_name for c in collections)
            
            if exists:
                collection_info = self.client.get_collection(self.collection_name)
                vectors_config = collection_info.config.params.vectors
                
                current_size = 0
                if hasattr(vectors_config, 'size'):
                    current_size = vectors_config.size
                elif isinstance(vectors_config, dict):
                    first_val = list(vectors_config.values())[0]
                    current_size = getattr(first_val, 'size', 0)

                # Kiểm tra số chiều
                if current_size != self.embedding_size:
                    print(f"Collection {self.collection_name} có kích thước {current_size} không khớp với {self.embedding_size}. Đang xóa để tạo lại...")
                    self.client.delete_collection(self.collection_name)
                    exists = False

            if not exists:
                print(f"Đang tạo mới collection: {self.collection_name} với size={self.embedding_size}")
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=rest.VectorParams(
                        size=self.embedding_size, 
                        distance=rest.Distance.COSINE
                    )
                )

            # Tạo Payload Index cho metadata.source và source để hỗ trợ lọc (filtering)
            # LangChain có thể lưu metadata lồng nhau hoặc phẳng tùy phiên bản
            try:
                self.client.create_payload_index(
                    collection_name=self.collection_name,
                    field_name="metadata.source",
                    field_schema=rest.PayloadSchemaType.KEYWORD,
                )
            except Exception:
                pass # Bỏ qua nếu đã tồn tại

            try:
                self.client.create_payload_index(
                    collection_name=self.collection_name,
                    field_name="source",
                    field_schema=rest.PayloadSchemaType.KEYWORD,
                )
            except Exception:
                pass # Bỏ qua nếu đã tồn tại
        except Exception as e:
            print(f"Lỗi trong _ensure_collection_exists: {str(e)}")
            raise e

    def get_vector_store(self) -> QdrantVectorStore:
        return QdrantVectorStore(
            client=self.client,
            collection_name=self.collection_name,
            embedding=self.embeddings
        )

    def add_documents(self, texts: List):
        self._ensure_collection_exists()
        vector_store = self.get_vector_store()
        vector_store.add_documents(texts)

    def get_uploaded_documents(self) -> List[str]:
        """Lấy danh sách các tên file đã được tải lên từ metadata trong Qdrant"""
        try:
            # Kiểm tra collection tồn tại
            collections = self.client.get_collections().collections
            if not any(c.name == self.collection_name for c in collections):
                return []

            # Scroll qua các điểm để lấy metadata
            # Lưu ý: Trong thực tế nếu có quá nhiều points thì cần tối ưu hơn
            # Ở đây chúng ta lấy tối đa 1000 points để trích xuất tên file
            response = self.client.scroll(
                collection_name=self.collection_name,
                limit=1000,
                with_payload=True,
                with_vectors=False
            )
            
            points = response[0]
            filenames = set()
            for point in points:
                metadata = point.payload
                # LangChain thường lưu metadata trong field 'metadata' hoặc trực tiếp trong payload
                # tùy thuộc vào phiên bản langchain-qdrant
                source = None
                if 'metadata' in metadata and 'source' in metadata['metadata']:
                    source = metadata['metadata']['source']
                elif 'source' in metadata:
                    source = metadata['source']
                
                if source:
                    # Lấy tên file từ đường dẫn (loại bỏ 'temp_')
                    filename = os.path.basename(source)
                    if filename.startswith("temp_"):
                        filename = filename[5:]
                    filenames.add(filename)
            
            return sorted(list(filenames))
        except Exception as e:
            print(f"Lỗi khi lấy danh sách tài liệu: {str(e)}")
            return []

rag_repository = RAGRepository()
