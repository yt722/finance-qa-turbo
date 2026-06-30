import pytest
import allure
import io
import json


@allure.feature("财报研报分析模块")
@allure.story("财报分析")
class TestFinancialReport:

    @allure.title("测试财报综合分析")
    @allure.description("验证三大报表解析、财务比率计算、杜邦分析、异常检测")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_analyze_financial_report(self, client):
        payload = {
            "stock_code": "600519",
            "report_period": "2024Q3",
            "income_statement": {
                "revenue": 1200.5,
                "cost_of_revenue": 600.2,
                "operating_expenses": 150.3,
                "net_profit": 280.6,
                "eps_basic": 2.35,
                "stock_name": "贵州茅台",
                "yoy": {"revenue": 15.2, "net_profit": 12.8},
                "qoq": {"revenue": 5.3, "net_profit": 3.1},
            },
            "balance_sheet": {
                "total_assets": 2500.8,
                "total_liabilities": 800.3,
                "total_equity": 1700.5,
                "current_assets": 1200.1,
                "current_liabilities": 500.2,
                "inventory": 300.5,
                "accounts_receivable": 150.3,
                "share_capital": 100.0,
            },
            "cashflow_statement": {
                "net_cash_operating": 320.5,
                "net_cash_investing": -120.3,
                "net_cash_financing": -80.2,
                "capex": 100.0,
            },
        }
        response = client.post("/api/v1/finance/analyze", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "financial_ratios" in data["data"]
        assert "dupont_analysis" in data["data"]
        assert "anomalies" in data["data"]
        assert "summary" in data["data"]

    @allure.title("测试获取已分析财报")
    @allure.severity(allure.severity_level.NORMAL)
    def test_get_financial_report(self, client):
        # 先分析保存
        payload = {
            "stock_code": "000001",
            "report_period": "2024Q3",
            "income_statement": {"revenue": 500, "net_profit": 80, "eps_basic": 1.2},
            "balance_sheet": {"total_assets": 3000, "total_liabilities": 2000, "total_equity": 1000, "current_assets": 1500, "current_liabilities": 1200, "inventory": 200, "accounts_receivable": 300, "share_capital": 50},
            "cashflow_statement": {"net_cash_operating": 100},
        }
        client.post("/api/v1/finance/analyze", json=payload)

        response = client.get("/api/v1/finance/report/000001/2024Q3")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert data["data"]["stock_code"] == "000001"

    @allure.title("测试财务比率查询")
    @allure.severity(allure.severity_level.NORMAL)
    def test_get_financial_ratios(self, client):
        response = client.get("/api/v1/finance/ratios/600519?report_period=2024Q3")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200 or data["code"] == 404

    @allure.title("测试多公司财报对比")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_compare_companies(self, client):
        payload = {
            "stock_codes": ["600519", "000858"],
            "report_period": "2024Q3",
        }
        response = client.post("/api/v1/finance/compare", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "comparison" in data["data"]

    @allure.title("测试财报异常检测")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_anomaly_detection(self, client):
        # 构造有异常的财报数据：流动比率低于1
        payload = {
            "stock_code": "999999",
            "report_period": "2024Q3",
            "income_statement": {
                "revenue": 100,
                "net_profit": 10,
                "eps_basic": 0.5,
            },
            "balance_sheet": {
                "total_assets": 500,
                "total_liabilities": 450,
                "total_equity": 50,
                "current_assets": 100,
                "current_liabilities": 200,
                "inventory": 50,
                "accounts_receivable": 30,
                "share_capital": 20,
            },
            "cashflow_statement": {
                "net_cash_operating": -20,
            },
        }
        response = client.post("/api/v1/finance/analyze", json=payload)
        assert response.status_code == 200
        data = response.json()
        anomalies = data["data"].get("anomalies", [])
        assert len(anomalies) > 0


@allure.feature("财报研报分析模块")
@allure.story("研报分析")
class TestResearchReport:

    @allure.title("测试研报上传解析")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_upload_research_report(self, client):
        report_content = """
贵州茅台（600519）深度研究报告
分析师：张三
机构：中信证券
发布日期：2024-12-01
投资评级：买入
目标价：2000元
当前价：1500元

核心观点：
1. 公司高端白酒龙头地位稳固
2. 渠道改革持续推进
3. 产能扩张支撑长期增长

风险提示：宏观经济波动、行业竞争加剧
"""
        file = io.BytesIO(report_content.encode())
        response = client.post(
            "/api/v1/finance/research/upload",
            files={"file": ("report.txt", file, "text/plain")},
            data={"stock_code": "600519"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "report_id" in data["data"]
        assert data["data"]["rating"] == "买入"

    @allure.title("测试研报列表查询")
    @allure.severity(allure.severity_level.NORMAL)
    def test_list_research_reports(self, client):
        response = client.get("/api/v1/finance/research/list?stock_code=600519")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert isinstance(data["data"], list)

    @allure.title("测试研报评级分布分析")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_analyze_research_ratings(self, client):
        # 先上传几篇研报
        for i, rating in enumerate(["买入", "增持", "买入"]):
            content = f"""
            测试研报{i}
            股票代码：600519
            评级：{rating}
            目标价：{1800 + i * 100}
            分析师：测试分析师
            机构：测试证券
            """
            file = io.BytesIO(content.encode())
            client.post(
                "/api/v1/finance/research/upload",
                files={"file": (f"report_{i}.txt", file, "text/plain")},
            )

        response = client.get("/api/v1/finance/research/ratings/600519")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "rating_distribution" in data["data"]
        assert "consensus" in data["data"]

    @allure.title("测试研报对比")
    @allure.severity(allure.severity_level.NORMAL)
    def test_compare_research_reports(self, client):
        # 先获取研报列表
        list_resp = client.get("/api/v1/finance/research/list")
        reports = list_resp.json().get("data", [])
        if len(reports) >= 2:
            report_ids = [r["report_id"] for r in reports[:2]]
            response = client.post("/api/v1/finance/research/compare", json=report_ids)
            assert response.status_code == 200
            data = response.json()
            assert data["code"] == 200

    @allure.title("测试研报详情获取")
    @allure.severity(allure.severity_level.NORMAL)
    def test_get_research_report_detail(self, client):
        list_resp = client.get("/api/v1/finance/research/list")
        reports = list_resp.json().get("data", [])
        if reports:
            report_id = reports[0]["report_id"]
            response = client.get(f"/api/v1/finance/research/{report_id}")
            assert response.status_code == 200
            data = response.json()
            assert data["code"] == 200
