from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Optional, List, Dict, Any
from pydantic import BaseModel

from app.services.financial_report_service import FinancialReportService
from app.services.research_report_service import ResearchReportService
from app.schemas.response import ApiResponse

router = APIRouter()


# ==================== 财报分析接口 ====================

class FinancialReportRequest(BaseModel):
    stock_code: str
    report_period: str  # 如 2024Q3
    income_statement: Dict[str, Any]
    balance_sheet: Dict[str, Any]
    cashflow_statement: Dict[str, Any]


class CompareRequest(BaseModel):
    stock_codes: List[str]
    report_period: str


@router.post("/analyze", response_model=ApiResponse)
async def analyze_financial_report(request: FinancialReportRequest):
    """
    财报综合分析：三大报表解析 + 财务比率 + 杜邦分析 + 异常检测
    """
    try:
        service = FinancialReportService()
        raw_reports = {
            "income": request.income_statement,
            "balance": request.balance_sheet,
            "cashflow": request.cashflow_statement,
        }
        result = await service.analyze_report(
            stock_code=request.stock_code,
            report_period=request.report_period,
            raw_reports=raw_reports,
        )
        # 保存分析结果
        await service.save_report(request.stock_code, request.report_period, result)
        return ApiResponse.success(data=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/report/{stock_code}/{report_period}", response_model=ApiResponse)
async def get_financial_report(stock_code: str, report_period: str):
    """
    获取已分析的财报
    """
    try:
        service = FinancialReportService()
        report = await service.get_report(stock_code, report_period)
        if report:
            return ApiResponse.success(data=report)
        return ApiResponse.error(message="Report not found", code=404)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare", response_model=ApiResponse)
async def compare_companies(request: CompareRequest):
    """
    多公司财报对比分析
    """
    try:
        service = FinancialReportService()
        result = await service.compare_companies(
            stock_codes=request.stock_codes,
            report_period=request.report_period,
        )
        return ApiResponse.success(data=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ratios/{stock_code}", response_model=ApiResponse)
async def get_financial_ratios(stock_code: str, report_period: str):
    """
    获取财务比率指标
    """
    try:
        service = FinancialReportService()
        report = await service.get_report(stock_code, report_period)
        if report and "financial_ratios" in report:
            return ApiResponse.success(data=report["financial_ratios"])
        return ApiResponse.error(message="Report not found", code=404)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 研报分析接口 ====================

@router.post("/research/upload", response_model=ApiResponse)
async def upload_research_report(
    file: UploadFile = File(...),
    stock_code: Optional[str] = None,
    stock_name: Optional[str] = None,
):
    """
    上传研报并自动解析关键信息
    """
    try:
        service = ResearchReportService()
        metadata = {}
        if stock_code:
            metadata["stock_code"] = stock_code
        if stock_name:
            metadata["stock_name"] = stock_name

        result = await service.upload_report(file, metadata)
        return ApiResponse.success(data=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/research/list", response_model=ApiResponse)
async def list_research_reports(
    stock_code: Optional[str] = None,
    institution: Optional[str] = None,
    rating: Optional[str] = None,
    limit: int = 20,
):
    """
    列出游报列表，支持按股票、机构、评级筛选
    """
    try:
        service = ResearchReportService()
        reports = await service.list_reports(
            stock_code=stock_code,
            institution=institution,
            rating=rating,
            limit=limit,
        )
        return ApiResponse.success(data=reports)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/research/{report_id}", response_model=ApiResponse)
async def get_research_report(report_id: str):
    """
    获取研报详情
    """
    try:
        service = ResearchReportService()
        report = await service.get_report(report_id)
        if report:
            return ApiResponse.success(data=report)
        return ApiResponse.error(message="Report not found", code=404)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/research/ratings/{stock_code}", response_model=ApiResponse)
async def analyze_research_ratings(stock_code: str):
    """
    分析某只股票的研报评级分布与一致性预期
    """
    try:
        service = ResearchReportService()
        result = await service.analyze_ratings(stock_code)
        return ApiResponse.success(data=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/research/compare", response_model=ApiResponse)
async def compare_research_reports(report_ids: List[str]):
    """
    对比多篇研报的观点差异
    """
    try:
        service = ResearchReportService()
        result = await service.compare_reports(report_ids)
        return ApiResponse.success(data=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
