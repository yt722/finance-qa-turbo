from fastapi import APIRouter
from app.schemas.response import ApiResponse

router = APIRouter()


@router.get("/check")
async def health_check():
    """
    系统健康检查
    """
    return ApiResponse.success(data={
        "status": "healthy",
        "version": "1.0.0",
        "services": {
            "api": "up",
            "agent_scheduler": "up",
            "rag_retrieval": "up",
            "model_inference": "up",
        }
    })
