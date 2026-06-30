from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Optional, List
from pydantic import BaseModel

from app.services.evaluate_service import EvaluateService
from app.schemas.response import ApiResponse

router = APIRouter()


class EvaluateRequest(BaseModel):
    test_suite: str = "default"
    model_version: Optional[str] = None
    metrics: List[str] = ["accuracy", "hallucination", "tool_call", "latency"]


class BatchEvaluateRequest(BaseModel):
    test_cases: List[dict]
    parallel: bool = True


@router.post("/run", response_model=ApiResponse)
async def run_evaluation(
    request: EvaluateRequest,
    background_tasks: BackgroundTasks,
):
    """
    执行自动化评测
    """
    try:
        service = EvaluateService()
        if request.test_suite == "default":
            result = await service.run_default_suite(
                metrics=request.metrics,
                model_version=request.model_version,
            )
        else:
            result = await service.run_custom_suite(
                suite_name=request.test_suite,
                metrics=request.metrics,
            )
        return ApiResponse.success(data=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch", response_model=ApiResponse)
async def batch_evaluate(request: BatchEvaluateRequest):
    """
    批量评测接口
    """
    try:
        service = EvaluateService()
        result = await service.batch_evaluate(
            test_cases=request.test_cases,
            parallel=request.parallel,
        )
        return ApiResponse.success(data=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reports")
async def get_reports():
    """
    获取评测报告列表
    """
    service = EvaluateService()
    reports = await service.list_reports()
    return ApiResponse.success(data=reports)


@router.get("/reports/{report_id}")
async def get_report_detail(report_id: str):
    """
    获取评测报告详情
    """
    service = EvaluateService()
    report = await service.get_report(report_id)
    return ApiResponse.success(data=report)
