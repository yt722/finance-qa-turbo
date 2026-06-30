import os
import json
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass
from loguru import logger


@dataclass
class FinancialStatement:
    """财务报表数据"""
    stock_code: str
    stock_name: str
    report_period: str  # 如 2024Q3
    report_type: str    # income / balance / cashflow
    data: Dict[str, Any]
    yoy_change: Dict[str, float]  # 同比变化
    qoq_change: Dict[str, float]  # 环比变化


@dataclass
class FinancialRatio:
    """财务比率指标"""
    roe: float                    # 净资产收益率
    roa: float                    # 总资产收益率
    gross_margin: float           # 毛利率
    net_margin: float             # 净利率
    debt_ratio: float             # 资产负债率
    current_ratio: float          # 流动比率
    quick_ratio: float            # 速动比率
    inventory_turnover: float     # 存货周转率
    receivable_turnover: float    # 应收账款周转率
    asset_turnover: float         # 总资产周转率
    eps: float                    # 每股收益
    bps: float                    # 每股净资产
    cash_flow_per_share: float    # 每股经营现金流


class FinancialReportService:
    """财报分析服务：支持三大报表解析、财务比率计算、杜邦分析"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self.reports_dir = "./data/financial_reports"
        os.makedirs(self.reports_dir, exist_ok=True)
        self._reports_cache: Dict[str, List[FinancialStatement]] = {}

    async def parse_income_statement(self, stock_code: str, raw_data: Dict) -> FinancialStatement:
        """解析利润表"""
        data = {
            "revenue": raw_data.get("revenue", 0),
            "cost_of_revenue": raw_data.get("cost_of_revenue", 0),
            "gross_profit": raw_data.get("revenue", 0) - raw_data.get("cost_of_revenue", 0),
            "operating_expenses": raw_data.get("operating_expenses", 0),
            "admin_expenses": raw_data.get("admin_expenses", 0),
            "rd_expenses": raw_data.get("rd_expenses", 0),
            "financial_expenses": raw_data.get("financial_expenses", 0),
            "operating_profit": raw_data.get("operating_profit", 0),
            "non_operating_income": raw_data.get("non_operating_income", 0),
            "total_profit": raw_data.get("total_profit", 0),
            "income_tax": raw_data.get("income_tax", 0),
            "net_profit": raw_data.get("net_profit", 0),
            "net_profit_parent": raw_data.get("net_profit_parent", 0),
            "eps_basic": raw_data.get("eps_basic", 0),
            "eps_diluted": raw_data.get("eps_diluted", 0),
        }

        return FinancialStatement(
            stock_code=stock_code,
            stock_name=raw_data.get("stock_name", ""),
            report_period=raw_data.get("report_period", ""),
            report_type="income",
            data=data,
            yoy_change=raw_data.get("yoy", {}),
            qoq_change=raw_data.get("qoq", {}),
        )

    async def parse_balance_sheet(self, stock_code: str, raw_data: Dict) -> FinancialStatement:
        """解析资产负债表"""
        data = {
            "total_assets": raw_data.get("total_assets", 0),
            "current_assets": raw_data.get("current_assets", 0),
            "non_current_assets": raw_data.get("non_current_assets", 0),
            "total_liabilities": raw_data.get("total_liabilities", 0),
            "current_liabilities": raw_data.get("current_liabilities", 0),
            "non_current_liabilities": raw_data.get("non_current_liabilities", 0),
            "total_equity": raw_data.get("total_equity", 0),
            "share_capital": raw_data.get("share_capital", 0),
            "capital_reserve": raw_data.get("capital_reserve", 0),
            "surplus_reserve": raw_data.get("surplus_reserve", 0),
            "retained_earnings": raw_data.get("retained_earnings", 0),
            "inventory": raw_data.get("inventory", 0),
            "accounts_receivable": raw_data.get("accounts_receivable", 0),
            "cash_and_equivalents": raw_data.get("cash_and_equivalents", 0),
            "short_term_borrowings": raw_data.get("short_term_borrowings", 0),
            "long_term_borrowings": raw_data.get("long_term_borrowings", 0),
        }

        return FinancialStatement(
            stock_code=stock_code,
            stock_name=raw_data.get("stock_name", ""),
            report_period=raw_data.get("report_period", ""),
            report_type="balance",
            data=data,
            yoy_change=raw_data.get("yoy", {}),
            qoq_change=raw_data.get("qoq", {}),
        )

    async def parse_cashflow_statement(self, stock_code: str, raw_data: Dict) -> FinancialStatement:
        """解析现金流量表"""
        data = {
            "net_cash_operating": raw_data.get("net_cash_operating", 0),
            "cash_from_sales": raw_data.get("cash_from_sales", 0),
            "cash_to_suppliers": raw_data.get("cash_to_suppliers", 0),
            "cash_to_employees": raw_data.get("cash_to_employees", 0),
            "net_cash_investing": raw_data.get("net_cash_investing", 0),
            "capex": raw_data.get("capex", 0),
            "net_cash_financing": raw_data.get("net_cash_financing", 0),
            "dividends_paid": raw_data.get("dividends_paid", 0),
            "net_cash_change": raw_data.get("net_cash_change", 0),
            "beginning_cash": raw_data.get("beginning_cash", 0),
            "ending_cash": raw_data.get("ending_cash", 0),
        }

        return FinancialStatement(
            stock_code=stock_code,
            stock_name=raw_data.get("stock_name", ""),
            report_period=raw_data.get("report_period", ""),
            report_type="cashflow",
            data=data,
            yoy_change=raw_data.get("yoy", {}),
            qoq_change=raw_data.get("qoq", {}),
        )

    async def calculate_financial_ratios(self, income: FinancialStatement,
                                         balance: FinancialStatement,
                                         cashflow: FinancialStatement) -> FinancialRatio:
        """计算财务比率指标"""
        i = income.data
        b = balance.data
        c = cashflow.data

        # 防止除零
        revenue = i.get("revenue", 1) or 1
        total_assets = b.get("total_assets", 1) or 1
        total_equity = b.get("total_equity", 1) or 1
        current_assets = b.get("current_assets", 1) or 1
        current_liabilities = b.get("current_liabilities", 1) or 1
        inventory = b.get("inventory", 1) or 1
        receivable = b.get("accounts_receivable", 1) or 1
        share_capital = b.get("share_capital", 1) or 1

        return FinancialRatio(
            roe=(i.get("net_profit", 0) / total_equity * 100),
            roa=(i.get("net_profit", 0) / total_assets * 100),
            gross_margin=(i.get("gross_profit", 0) / revenue * 100),
            net_margin=(i.get("net_profit", 0) / revenue * 100),
            debt_ratio=(b.get("total_liabilities", 0) / total_assets * 100),
            current_ratio=(current_assets / current_liabilities),
            quick_ratio=((current_assets - inventory) / current_liabilities),
            inventory_turnover=(revenue / inventory),
            receivable_turnover=(revenue / receivable),
            asset_turnover=(revenue / total_assets),
            eps=i.get("eps_basic", 0),
            bps=(total_equity / share_capital),
            cash_flow_per_share=(c.get("net_cash_operating", 0) / share_capital),
        )

    async def dupont_analysis(self, income: FinancialStatement,
                              balance: FinancialStatement) -> Dict[str, Any]:
        """杜邦分析法：拆解ROE驱动因素"""
        i = income.data
        b = balance.data

        revenue = i.get("revenue", 1) or 1
        net_profit = i.get("net_profit", 0)
        total_assets = b.get("total_assets", 1) or 1
        total_equity = b.get("total_equity", 1) or 1

        net_margin = net_profit / revenue
        asset_turnover = revenue / total_assets
        equity_multiplier = total_assets / total_equity
        roe = net_margin * asset_turnover * equity_multiplier

        return {
            "roe": round(roe * 100, 2),
            "net_margin": round(net_margin * 100, 2),
            "asset_turnover": round(asset_turnover, 4),
            "equity_multiplier": round(equity_multiplier, 4),
            "breakdown": {
                "description": "ROE = 净利率 x 总资产周转率 x 权益乘数",
                "net_margin_contribution": round(net_margin * 100, 2),
                "asset_turnover_contribution": round(asset_turnover * 100, 2),
                "equity_multiplier_contribution": round(equity_multiplier, 2),
            },
            "interpretation": self._interpret_dupont(net_margin, asset_turnover, equity_multiplier),
        }

    def _interpret_dupont(self, net_margin: float, asset_turnover: float, equity_multiplier: float) -> str:
        """杜邦分析解读"""
        parts = []
        if net_margin > 0.15:
            parts.append("公司盈利能力较强，净利率高于行业平均水平")
        elif net_margin < 0.05:
            parts.append("公司盈利能力偏弱，需关注成本控制")

        if asset_turnover > 1.0:
            parts.append("资产运营效率较高")
        elif asset_turnover < 0.3:
            parts.append("资产周转较慢，可能存在闲置资产")

        if equity_multiplier > 3:
            parts.append("财务杠杆较高，需注意偿债风险")
        elif equity_multiplier < 1.5:
            parts.append("财务结构稳健，杠杆水平较低")

        return "；".join(parts) if parts else "各项指标处于正常区间"

    async def analyze_report(self, stock_code: str, report_period: str,
                             raw_reports: Dict[str, Dict]) -> Dict[str, Any]:
        """综合分析一份财报"""
        income = await self.parse_income_statement(stock_code, raw_reports.get("income", {}))
        balance = await self.parse_balance_sheet(stock_code, raw_reports.get("balance", {}))
        cashflow = await self.parse_cashflow_statement(stock_code, raw_reports.get("cashflow", {}))

        ratios = await self.calculate_financial_ratios(income, balance, cashflow)
        dupont = await self.dupont_analysis(income, balance)

        # 趋势分析
        trend = await self._trend_analysis(stock_code, report_period, income, balance, cashflow)

        # 异常检测
        anomalies = self._detect_anomalies(ratios, income, balance, cashflow)

        return {
            "stock_code": stock_code,
            "report_period": report_period,
            "income_statement": {
                "data": income.data,
                "yoy": income.yoy_change,
                "qoq": income.qoq_change,
            },
            "balance_sheet": {
                "data": balance.data,
                "yoy": balance.yoy_change,
                "qoq": balance.qoq_change,
            },
            "cashflow_statement": {
                "data": cashflow.data,
                "yoy": cashflow.yoy_change,
                "qoq": cashflow.qoq_change,
            },
            "financial_ratios": {
                "roe": round(ratios.roe, 2),
                "roa": round(ratios.roa, 2),
                "gross_margin": round(ratios.gross_margin, 2),
                "net_margin": round(ratios.net_margin, 2),
                "debt_ratio": round(ratios.debt_ratio, 2),
                "current_ratio": round(ratios.current_ratio, 2),
                "quick_ratio": round(ratios.quick_ratio, 2),
                "eps": round(ratios.eps, 2),
                "bps": round(ratios.bps, 2),
            },
            "dupont_analysis": dupont,
            "trend_analysis": trend,
            "anomalies": anomalies,
            "summary": self._generate_summary(ratios, dupont, anomalies),
        }

    async def _trend_analysis(self, stock_code: str, current_period: str,
                              income: FinancialStatement, balance: FinancialStatement,
                              cashflow: FinancialStatement) -> Dict[str, Any]:
        """趋势分析"""
        return {
            "revenue_trend": {
                "current": income.data.get("revenue", 0),
                "yoy_change": income.yoy_change.get("revenue", 0),
                "qoq_change": income.qoq_change.get("revenue", 0),
                "assessment": "增长强劲" if income.yoy_change.get("revenue", 0) > 20 else "平稳增长" if income.yoy_change.get("revenue", 0) > 0 else "收入下滑",
            },
            "profit_trend": {
                "current": income.data.get("net_profit", 0),
                "yoy_change": income.yoy_change.get("net_profit", 0),
                "qoq_change": income.qoq_change.get("net_profit", 0),
                "assessment": "利润增长" if income.yoy_change.get("net_profit", 0) > 0 else "利润下滑",
            },
            "cashflow_trend": {
                "operating_cf": cashflow.data.get("net_cash_operating", 0),
                "assessment": "经营现金流健康" if cashflow.data.get("net_cash_operating", 0) > 0 else "经营现金流为负，需关注",
            },
        }

    def _detect_anomalies(self, ratios: FinancialRatio, income: FinancialStatement,
                          balance: FinancialStatement, cashflow: FinancialStatement) -> List[Dict]:
        """财务异常检测"""
        anomalies = []

        if ratios.current_ratio < 1:
            anomalies.append({
                "type": "liquidity_risk",
                "severity": "high",
                "description": f"流动比率{ratios.current_ratio:.2f}低于1，存在短期偿债风险",
            })

        if ratios.debt_ratio > 70:
            anomalies.append({
                "type": "high_leverage",
                "severity": "medium",
                "description": f"资产负债率{ratios.debt_ratio:.2f}%较高",
            })

        if income.data.get("net_profit", 0) > 0 and cashflow.data.get("net_cash_operating", 0) < 0:
            anomalies.append({
                "type": "profit_quality",
                "severity": "medium",
                "description": "净利润为正但经营现金流为负，利润质量存疑",
            })

        if income.yoy_change.get("revenue", 0) < -30:
            anomalies.append({
                "type": "revenue_decline",
                "severity": "high",
                "description": f"收入同比下滑{income.yoy_change.get('revenue', 0):.1f}%",
            })

        return anomalies

    def _generate_summary(self, ratios: FinancialRatio, dupont: Dict,
                          anomalies: List[Dict]) -> str:
        """生成分析摘要"""
        summary_parts = []

        summary_parts.append(f"公司ROE为{dupont['roe']:.2f}%，")
        if dupont["roe"] > 15:
            summary_parts.append("盈利能力优秀；")
        elif dupont["roe"] > 8:
            summary_parts.append("盈利能力良好；")
        else:
            summary_parts.append("盈利能力有待提升；")

        summary_parts.append(f"毛利率{ratios.gross_margin:.2f}%，净利率{ratios.net_margin:.2f}%；")
        summary_parts.append(f"资产负债率{ratios.debt_ratio:.2f}%，")

        if ratios.debt_ratio > 60:
            summary_parts.append("杠杆水平偏高；")
        else:
            summary_parts.append("财务结构稳健；")

        if anomalies:
            summary_parts.append(f"发现{len(anomalies)}项异常需关注。")
        else:
            summary_parts.append("暂无重大财务异常。")

        return "".join(summary_parts)

    async def compare_companies(self, stock_codes: List[str],
                                report_period: str) -> Dict[str, Any]:
        """多公司财报对比分析"""
        comparisons = []
        for code in stock_codes:
            report = await self.get_report(code, report_period)
            if report:
                comparisons.append({
                    "stock_code": code,
                    "roe": report.get("financial_ratios", {}).get("roe", 0),
                    "net_margin": report.get("financial_ratios", {}).get("net_margin", 0),
                    "revenue": report.get("income_statement", {}).get("data", {}).get("revenue", 0),
                    "debt_ratio": report.get("financial_ratios", {}).get("debt_ratio", 0),
                })

        return {
            "companies": stock_codes,
            "report_period": report_period,
            "comparison": comparisons,
            "ranking": {
                "by_roe": sorted(comparisons, key=lambda x: x["roe"], reverse=True),
                "by_net_margin": sorted(comparisons, key=lambda x: x["net_margin"], reverse=True),
            },
        }

    async def get_report(self, stock_code: str, report_period: str) -> Optional[Dict]:
        """获取已存储的财报"""
        filepath = os.path.join(self.reports_dir, f"{stock_code}_{report_period}.json")
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    async def save_report(self, stock_code: str, report_period: str, report: Dict):
        """保存财报分析结果"""
        filepath = os.path.join(self.reports_dir, f"{stock_code}_{report_period}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
