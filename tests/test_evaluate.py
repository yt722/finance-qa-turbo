import pytest
import allure


@allure.feature("评测体系模块")
@allure.story("自动化评测")
class TestEvaluate:

    @allure.title("测试默认评测套件")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_run_default_suite(self, client):
        payload = {
            "test_suite": "default",
            "metrics": ["accuracy", "hallucination", "tool_call"],
        }
        response = client.post("/api/v1/evaluate/run", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "summary" in data["data"] or "details" in data["data"]

    @allure.title("测试批量评测")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_batch_evaluate(self, client):
        payload = {
            "test_cases": [
                {"id": "T001", "query": "查询股价", "expected": "股价", "category": "tool_call"},
                {"id": "T002", "query": "什么是MACD", "expected": "MACD", "category": "rag"},
            ],
            "parallel": True,
        }
        response = client.post("/api/v1/evaluate/batch", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "total" in data["data"]

    @allure.title("测试评测报告列表")
    @allure.severity(allure.severity_level.NORMAL)
    def test_list_reports(self, client):
        response = client.get("/api/v1/evaluate/reports")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert isinstance(data["data"], list)

    @allure.title("测试RAG专项评测")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_rag_suite(self, client):
        payload = {
            "test_suite": "rag",
            "metrics": ["accuracy", "latency"],
        }
        response = client.post("/api/v1/evaluate/run", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200

    @allure.title("测试Agent专项评测")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_agent_suite(self, client):
        payload = {
            "test_suite": "agent",
            "metrics": ["accuracy", "tool_call", "hallucination"],
        }
        response = client.post("/api/v1/evaluate/run", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
