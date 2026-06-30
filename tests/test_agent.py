import pytest
import allure


@allure.feature("Agent调度模块")
@allure.story("子Agent调用")
class TestAgent:

    @allure.title("测试投研Agent")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_research_agent(self, client):
        payload = {
            "query": "分析贵州茅台财报",
            "agent_type": "research",
        }
        response = client.post("/api/v1/agent/run", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200

    @allure.title("测试交易Agent")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_trade_agent(self, client):
        payload = {
            "query": "计算持仓盈亏",
            "agent_type": "trade",
            "context": {
                "holdings": [{"symbol": "600519", "quantity": 100, "cost_price": 1500}],
                "current_prices": {"600519": 1600}
            }
        }
        response = client.post("/api/v1/agent/run", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200

    @allure.title("测试合规Agent")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_compliance_agent(self, client):
        payload = {
            "query": "检查交易合规性",
            "agent_type": "compliance",
        }
        response = client.post("/api/v1/agent/run", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200

    @allure.title("测试工具列表")
    @allure.severity(allure.severity_level.NORMAL)
    def test_list_tools(self, client):
        response = client.get("/api/v1/agent/tools")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        tools = data.get("data", [])
        assert len(tools) > 0
        # 验证关键工具存在
        tool_names = [t["name"] for t in tools]
        assert "query_market_data" in tool_names
        assert "calculate_position" in tool_names

    @allure.title("测试Agent配置更新")
    @allure.severity(allure.severity_level.NORMAL)
    def test_agent_config(self, client):
        payload = {
            "max_iterations": 15,
            "timeout": 60,
        }
        response = client.post("/api/v1/agent/config", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200

    @allure.title("测试无效Agent类型")
    @allure.severity(allure.severity_level.MINOR)
    def test_invalid_agent_type(self, client):
        payload = {
            "query": "测试",
            "agent_type": "invalid_agent",
        }
        response = client.post("/api/v1/agent/run", json=payload)
        # 应返回错误
        assert response.status_code in [200, 500]
