from fastapi import APIRouter, HTTPException
from typing import Optional, List
from pydantic import BaseModel

from app.agent.master_agent import MasterAgent
from app.agent.tool_registry import ToolRegistry
from app.schemas.response import ApiResponse

router = APIRouter()


class AgentRunRequest(BaseModel):
    query: str
    agent_type: str = "master"  # master / research / trade / compliance
    session_id: Optional[str] = None
    context: Optional[dict] = None


class AgentConfigRequest(BaseModel):
    max_iterations: Optional[int] = None
    timeout: Optional[int] = None
    temperature: Optional[float] = 0.7


@router.post("/run", response_model=ApiResponse)
async def run_agent(request: AgentRunRequest):
    """
    执行特定类型Agent任务
    """
    try:
        agent = MasterAgent()
        result = await agent.run_with_subagent(
            query=request.query,
            agent_type=request.agent_type,
            session_id=request.session_id,
            context=request.context,
        )
        return ApiResponse.success(data=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tools", response_model=ApiResponse)
async def list_tools():
    """
    列出所有可用工具
    """
    tools = ToolRegistry.list_tools()
    return ApiResponse.success(data=tools)


@router.post("/config")
async def update_agent_config(request: AgentConfigRequest):
    """
    更新Agent配置
    """
    from app.core.config import settings
    if request.max_iterations:
        settings.MAX_ITERATIONS = request.max_iterations
    if request.timeout:
        settings.AGENT_TIMEOUT = request.timeout
    return ApiResponse.success(message="Config updated")
