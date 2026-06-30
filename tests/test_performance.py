import pytest
import allure
import time
import concurrent.futures


@allure.feature("性能测试模块")
@allure.story("并发压测")
class TestPerformance:

    @allure.title("测试问答接口响应时间")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_query_latency(self, client):
        payload = {"query": "查询贵州茅台最新股价", "use_rag": True, "use_tools": True}

        latencies = []
        for _ in range(5):
            start = time.time()
            response = client.post("/api/v1/chat/query", json=payload)
            latency = time.time() - start
            latencies.append(latency)
            assert response.status_code == 200

        avg_latency = sum(latencies) / len(latencies)
        allure.attach(f"平均响应时间: {avg_latency:.3f}s\n各次: {latencies}", "性能数据")
        assert avg_latency < 10, f"平均响应时间超过10秒: {avg_latency}"

    @allure.title("测试并发请求处理")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_concurrent_requests(self, client):
        payload = {"query": "查询行情", "use_rag": False, "use_tools": True}

        def make_request(i):
            try:
                resp = client.post("/api/v1/chat/query", json=payload)
                return resp.status_code == 200
            except Exception:
                return False

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_request, i) for i in range(10)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        success_rate = sum(results) / len(results)
        allure.attach(f"成功率: {success_rate:.1%}", "并发结果")
        assert success_rate >= 0.8, f"成功率低于80%: {success_rate}"

    @allure.title("测试健康检查接口")
    @allure.severity(allure.severity_level.NORMAL)
    def test_health_check(self, client):
        response = client.get("/api/v1/health/check")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert data["data"]["status"] == "healthy"
