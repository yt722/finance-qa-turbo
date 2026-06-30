import pytest
import allure
import io


@allure.feature("RAG检索模块")
@allure.story("知识库管理")
class TestRAG:

    @allure.title("测试文档上传")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_upload_document(self, client):
        file_content = "这是测试文档内容。市盈率是股票价格除以每股收益的比率。"
        file = io.BytesIO(file_content.encode())
        response = client.post(
            "/api/v1/knowledge/upload",
            files={"file": ("test.txt", file, "text/plain")},
            data={"doc_type": "text"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "doc_id" in data["data"]

    @allure.title("测试知识库检索")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_search_knowledge(self, client):
        payload = {
            "query": "什么是市盈率",
            "top_k": 5,
        }
        response = client.post("/api/v1/knowledge/search", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200

    @allure.title("测试空查询检索")
    @allure.severity(allure.severity_level.NORMAL)
    def test_search_empty_query(self, client):
        payload = {"query": "", "top_k": 5}
        response = client.post("/api/v1/knowledge/search", json=payload)
        assert response.status_code == 200

    @allure.title("测试文档删除")
    @allure.severity(allure.severity_level.NORMAL)
    def test_delete_document(self, client):
        # 先上传再删除
        file_content = "临时测试文档"
        file = io.BytesIO(file_content.encode())
        upload_resp = client.post(
            "/api/v1/knowledge/upload",
            files={"file": ("temp.txt", file, "text/plain")},
        )
        doc_id = upload_resp.json()["data"]["doc_id"]

        response = client.delete(f"/api/v1/knowledge/documents/{doc_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200

    @allure.title("测试多路召回+RAG问答")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_rag_chat_integration(self, client):
        payload = {
            "query": "如何计算ROE",
            "use_rag": True,
            "use_tools": False,
        }
        response = client.post("/api/v1/chat/query", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "sources" in data["data"]
