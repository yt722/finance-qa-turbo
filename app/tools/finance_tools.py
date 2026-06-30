import random
from typing import Dict, Any, List
from loguru import logger

from app.agent.tool_registry import ToolRegistry


def register_all():
    """注册所有金融工具"""
    ToolRegistry.register(
        name="query_market_data",
        description="查询实时行情数据，支持股票、基金、期货等",
        func=query_market_data,
        parameters={
            "symbol": {"type": "string", "description": "股票代码，如600519"},
            "market": {"type": "string", "description": "市场类型: stock/fund/futures"},
        },
        required_params=["symbol"],
    )

    ToolRegistry.register(
        name="calculate_position",
        description="持仓测算与盈亏分析",
        func=calculate_position,
        parameters={
            "holdings": {"type": "array", "description": "持仓列表 [{symbol, quantity, cost_price}]"},
            "current_prices": {"type": "object", "description": "当前价格 {symbol: price}"},
        },
        required_params=["holdings", "current_prices"],
    )

    ToolRegistry.register(
        name="risk_assessment",
        description="风控校验与风险评估",
        func=risk_assessment,
        parameters={
            "trade_request": {"type": "object", "description": "交易请求信息"},
            "user_profile": {"type": "object", "description": "用户风险画像"},
        },
        required_params=["trade_request"],
    )

    ToolRegistry.register(
        name="technical_analysis",
        description="技术分析指标计算（MA/MACD/RSI/KDJ）",
        func=technical_analysis,
        parameters={
            "symbol": {"type": "string", "description": "股票代码"},
            "indicator": {"type": "string", "description": "指标类型: MA/MACD/RSI/KDJ"},
            "period": {"type": "integer", "description": "计算周期，默认20"},
        },
        required_params=["symbol", "indicator"],
    )

    ToolRegistry.register(
        name="financial_report_parser",
        description="财报数据解析与关键指标提取",
        func=financial_report_parser,
        parameters={
            "stock_code": {"type": "string", "description": "股票代码"},
            "report_type": {"type": "string", "description": "报表类型: income/balance/cashflow"},
            "quarter": {"type": "string", "description": "季度，如2024Q1"},
        },
        required_params=["stock_code", "report_type"],
    )

    ToolRegistry.register(
        name="compliance_check",
        description="交易合规性检查",
        func=compliance_check,
        parameters={
            "order": {"type": "object", "description": "订单信息"},
            "account_type": {"type": "string", "description": "账户类型: individual/institution"},
        },
        required_params=["order"],
    )

    ToolRegistry.register(
        name="news_sentiment",
        description="新闻舆情情感分析",
        func=news_sentiment,
        parameters={
            "query": {"type": "string", "description": "查询关键词"},
            "days": {"type": "integer", "description": "查询天数，默认7"},
        },
        required_params=["query"],
    )

    logger.info("All finance tools registered")


def query_market_data(symbol: str, market: str = "stock") -> Dict[str, Any]:
    """模拟行情查询"""
    base_price = random.uniform(10, 500)
    return {
        "symbol": symbol,
        "market": market,
        "current_price": round(base_price, 2),
        "open": round(base_price * random.uniform(0.97, 1.03), 2),
        "high": round(base_price * random.uniform(1.0, 1.05), 2),
        "low": round(base_price * random.uniform(0.95, 1.0), 2),
        "volume": random.randint(100000, 10000000),
        "change_percent": round(random.uniform(-5, 5), 2),
        "timestamp": "2024-12-01 10:30:00",
    }


def calculate_position(holdings: List[Dict], current_prices: Dict[str, float]) -> Dict[str, Any]:
    """持仓测算"""
    total_cost = 0
    total_value = 0
    details = []

    for h in holdings:
        symbol = h["symbol"]
        qty = h["quantity"]
        cost = h["cost_price"]
        current = current_prices.get(symbol, cost)

        cost_amount = qty * cost
        value_amount = qty * current
        pnl = value_amount - cost_amount
        pnl_pct = (pnl / cost_amount * 100) if cost_amount > 0 else 0

        total_cost += cost_amount
        total_value += value_amount
        details.append({
            "symbol": symbol,
            "quantity": qty,
            "cost_price": cost,
            "current_price": current,
            "cost_amount": round(cost_amount, 2),
            "value_amount": round(value_amount, 2),
            "pnl": round(pnl, 2),
            "pnl_percent": round(pnl_pct, 2),
        })

    total_pnl = total_value - total_cost
    total_pnl_pct = (total_pnl / total_cost * 100) if total_cost > 0 else 0

    return {
        "summary": {
            "total_cost": round(total_cost, 2),
            "total_value": round(total_value, 2),
            "total_pnl": round(total_pnl, 2),
            "total_pnl_percent": round(total_pnl_pct, 2),
        },
        "details": details,
    }


def risk_assessment(trade_request: Dict, user_profile: Dict = None) -> Dict[str, Any]:
    """风险评估"""
    risk_level = random.choice(["low", "medium", "high"])
    warnings = []

    if trade_request.get("amount", 0) > 1000000:
        warnings.append("单笔交易金额超过100万，请注意风险控制")
    if trade_request.get("leverage", 1) > 2:
        warnings.append("高杠杆交易，风险较大")

    return {
        "risk_level": risk_level,
        "risk_score": random.randint(1, 100),
        "warnings": warnings,
        "suggestions": [
            "建议设置止损点",
            "分散投资降低风险",
        ],
        "passed": risk_level != "high",
    }


def technical_analysis(symbol: str, indicator: str, period: int = 20) -> Dict[str, Any]:
    """技术分析"""
    indicators = {
        "MA": {"value": round(random.uniform(10, 100), 2), "signal": "golden_cross" if random.random() > 0.5 else "death_cross"},
        "MACD": {"dif": round(random.uniform(-2, 2), 2), "dea": round(random.uniform(-2, 2), 2), "macd": round(random.uniform(-1, 1), 2)},
        "RSI": {"value": round(random.uniform(20, 80), 2), "status": "overbought" if random.random() > 0.7 else "oversold" if random.random() < 0.3 else "neutral"},
        "KDJ": {"k": round(random.uniform(0, 100), 2), "d": round(random.uniform(0, 100), 2), "j": round(random.uniform(0, 100), 2)},
    }

    return {
        "symbol": symbol,
        "indicator": indicator,
        "period": period,
        "result": indicators.get(indicator, {}),
        "trend": random.choice(["up", "down", "sideways"]),
    }


def financial_report_parser(stock_code: str, report_type: str, quarter: str = "2024Q3") -> Dict[str, Any]:
    """财报解析"""
    reports = {
        "income": {
            "revenue": round(random.uniform(10, 1000), 2),
            "net_profit": round(random.uniform(1, 100), 2),
            "gross_margin": round(random.uniform(20, 60), 2),
            "roe": round(random.uniform(5, 25), 2),
        },
        "balance": {
            "total_assets": round(random.uniform(100, 5000), 2),
            "total_liabilities": round(random.uniform(50, 3000), 2),
            "equity": round(random.uniform(50, 2000), 2),
            "debt_ratio": round(random.uniform(0.3, 0.7), 2),
        },
        "cashflow": {
            "operating_cf": round(random.uniform(-50, 200), 2),
            "investing_cf": round(random.uniform(-100, 50), 2),
            "financing_cf": round(random.uniform(-50, 100), 2),
        },
    }

    return {
        "stock_code": stock_code,
        "report_type": report_type,
        "quarter": quarter,
        "data": reports.get(report_type, {}),
        "yoy_growth": round(random.uniform(-20, 50), 2),
    }


def compliance_check(order: Dict, account_type: str = "individual") -> Dict[str, Any]:
    """合规检查"""
    violations = []

    if order.get("price", 0) <= 0:
        violations.append("委托价格必须大于0")
    if order.get("quantity", 0) <= 0:
        violations.append("委托数量必须大于0")
    if account_type == "individual" and order.get("quantity", 0) > 1000000:
        violations.append("个人账户单笔委托数量超限")

    return {
        "compliant": len(violations) == 0,
        "violations": violations,
        "risk_level": "low" if len(violations) == 0 else "high",
    }


def news_sentiment(query: str, days: int = 7) -> Dict[str, Any]:
    """舆情分析"""
    sentiment = random.choice(["positive", "negative", "neutral"])
    sentiment_map = {
        "positive": {"score": round(random.uniform(0.6, 1.0), 2), "label": "正面"},
        "negative": {"score": round(random.uniform(0.0, 0.4), 2), "label": "负面"},
        "neutral": {"score": round(random.uniform(0.4, 0.6), 2), "label": "中性"},
    }

    return {
        "query": query,
        "days": days,
        "sentiment": sentiment_map[sentiment],
        "article_count": random.randint(10, 500),
        "hot_keywords": [query, "行情", "涨跌", "政策"],
    }
