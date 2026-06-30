from fastapi import APIRouter

from app.api.v1.endpoints import chat, knowledge, agent, evaluate, health, financial_report

api_router_v1 = APIRouter()

api_router_v1.include_router(chat.router, prefix="/chat", tags=["智能问答"])
api_router_v1.include_router(knowledge.router, prefix="/knowledge", tags=["知识库管理"])
api_router_v1.include_router(agent.router, prefix="/agent", tags=["Agent调度"])
api_router_v1.include_router(evaluate.router, prefix="/evaluate", tags=["评测体系"])
api_router_v1.include_router(health.router, prefix="/health", tags=["系统健康"])
api_router_v1.include_router(financial_report.router, prefix="/finance", tags=["财报研报分析"])
