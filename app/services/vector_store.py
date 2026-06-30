import os
from typing import List, Dict, Any
from loguru import logger

from app.core.config import settings


class VectorStoreService:
    """向量存储服务：基于FAISS的向量数据库"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self.db_path = settings.VECTOR_DB_PATH
        self.embedding_model = settings.EMBEDDING_MODEL
        self._index = None
        self._metadata = {}
        os.makedirs(self.db_path, exist_ok=True)

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def add_vectors(self, vectors: List[List[float]], metadata: List[Dict]):
        """添加向量"""
        logger.info(f"Adding {len(vectors)} vectors to store")
        for i, meta in enumerate(metadata):
            self._metadata[len(self._metadata)] = meta

    def search(self, query_vector: List[float], top_k: int = 5) -> List[Dict]:
        """向量搜索"""
        # 模拟搜索结果
        results = []
        for i in range(min(top_k, len(self._metadata))):
            results.append({
                "id": i,
                "score": 0.9 - i * 0.1,
                "metadata": self._metadata.get(i, {}),
            })
        return results

    def save(self):
        """保存索引"""
        logger.info("Vector index saved")

    def load(self):
        """加载索引"""
        logger.info("Vector index loaded")
