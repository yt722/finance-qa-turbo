from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Optional, List
from pydantic import BaseModel

from app.agent.master_agent import MasterAgent
from app.services.rag_service import RAGService
from app.schemas.response import ApiResponse

router = APIRouter()


class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = None
    use_rag: bool = True
    use_tools: bool = True
    stream: bool = False
    multimodal: Optional[dict] = None  # 支持语音/图片输入


class ChatResponse(BaseModel):
    answer: str
    reasoning: Optional[str] = None
    tools_used: Optional[List[str]] = None
    sources: Optional[List[dict]] = None
    risk_check: Optional[dict] = None


@router.post("/query", response_model=ApiResponse[ChatResponse])
async def chat_query(request: ChatRequest):
    """
    金融智能问答主接口
    """
    try:
        agent = MasterAgent()
        result = await agent.run(
            query=request.query,
            session_id=request.session_id,
            use_rag=request.use_rag,
            use_tools=request.use_tools,
            multimodal=request.multimodal,
        )
        return ApiResponse.success(data=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def chat_stream(request: ChatRequest):
    """
    流式问答接口
    """
    from fastapi.responses import StreamingResponse

    async def event_generator():
        agent = MasterAgent()
        async for chunk in agent.run_stream(
            query=request.query,
            session_id=request.session_id,
            use_rag=request.use_rag,
            use_tools=request.use_tools,
        ):
            yield f"data: {chunk}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
    )
