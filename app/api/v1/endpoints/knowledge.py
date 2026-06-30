from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List, Optional
from pydantic import BaseModel

from app.services.rag_service import RAGService
from app.schemas.response import ApiResponse

router = APIRouter()


class KnowledgeUploadResponse(BaseModel):
    doc_id: str
    chunks: int
    status: str


class KnowledgeSearchRequest(BaseModel):
    query: str
    top_k: int = 5
    filter: Optional[dict] = None


@router.post("/upload", response_model=ApiResponse[KnowledgeUploadResponse])
async def upload_document(
    file: UploadFile = File(...),
    doc_type: str = "text",
):
    """
    上传文档到知识库（支持txt/pdf/docx/图片）
    """
    try:
        rag = RAGService()
        result = await rag.add_document(file, doc_type=doc_type)
        return ApiResponse.success(data=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search", response_model=ApiResponse)
async def search_knowledge(request: KnowledgeSearchRequest):
    """
    知识库检索接口
    """
    try:
        rag = RAGService()
        results = await rag.search(
            query=request.query,
            top_k=request.top_k,
            filter=request.filter,
        )
        return ApiResponse.success(data=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    """
    删除知识库文档
    """
    try:
        rag = RAGService()
        await rag.delete_document(doc_id)
        return ApiResponse.success(message="Document deleted successfully")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
