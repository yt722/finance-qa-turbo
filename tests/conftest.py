import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    """同步测试客户端"""
    return TestClient(app)


@pytest_asyncio.fixture(scope="session")
async def async_client():
    """异步测试客户端"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
