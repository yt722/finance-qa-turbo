import pytest
import allure


@allure.feature("智能问答模块")
@allure.story("文本问答")
class TestChat:

    @allure.title("测试单轮问答")
    @allure.description("验证基本问答功能是否正常")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_chat_query(self, client):
        payload = {
            "query": "查询贵州茅台最新股价",
            "use_rag": True,
            "use_tools": True,
        }
        response = client.post("/api/v1/chat/query", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "data" in data
        assert "answer" in data["data"]

    @allure.title("测试带RAG的问答")
    @allure.description("验证RAG检索增强功能")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_chat_with_rag(self, client):
        payload = {
            "query": "什么是市盈率",
            "use_rag": True,
            "use_tools": False,
        }
        response = client.post("/api/v1/chat/query", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200

    @allure.title("测试带工具调用的问答")
    @allure.description("验证Function Calling工具调用")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_chat_with_tools(self, client):
        payload = {
            "query": "查询600519行情并分析",
            "use_rag": False,
            "use_tools": True,
        }
        response = client.post("/api/v1/chat/query", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        # 验证工具调用
        tools_used = data["data"].get("tools_used", [])
        assert len(tools_used) > 0

    @allure.title("测试空输入处理")
    @allure.severity(allure.severity_level.NORMAL)
    def test_chat_empty_query(self, client):
        payload = {"query": ""}
        response = client.post("/api/v1/chat/query", json=payload)
        assert response.status_code == 422  # Validation error

    @allure.title("测试超长输入处理")
    @allure.severity(allure.severity_level.NORMAL)
    def test_chat_long_query(self, client):
        payload = {"query": "A" * 5000}
        response = client.post("/api/v1/chat/query", json=payload)
        assert response.status_code == 200

    @allure.title("测试流式输出")
    @allure.severity(allure.severity_level.NORMAL)
    def test_chat_stream(self, client):
        payload = {
            "query": "分析当前市场",
            "stream": True,
        }
        response = client.post("/api/v1/chat/stream", json=payload)
        assert response.status_code == 200
        assert "text/event-stream" in response.headers.get("content-type", "")
