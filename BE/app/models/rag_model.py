from pydantic import BaseModel
from typing import List, Optional

class QueryRequest(BaseModel):
    query: str
    filenames: Optional[List[str]] = None

class QueryResponse(BaseModel):
    answer: str
