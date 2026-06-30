import os
import hashlib
from typing import List, Dict, Any, Optional
from loguru import logger

from app.core.config import settings


class RAGService:
    """RAG检索服务：多路召回 + BERT重排序"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self.vector_db_path = settings.VECTOR_DB_PATH
        self.top_k = settings.RAG_TOP_K
        self.rerank_top_k = settings.RAG_RERANK_TOP_K
        self.documents: Dict[str, Dict] = {}
        os.makedirs(self.vector_db_path, exist_ok=True)

    async def retrieve(self, query: str, top_k: int = None) -> List[Dict[str, Any]]:
        """
        多路召回检索：向量检索 + 关键词检索 -> BERT重排序
        """
        top_k = top_k or self.top_k

        # 1. 向量检索（模拟）
        vector_results = await self._vector_search(query, top_k)

        # 2. 关键词检索（模拟）
        keyword_results = await self._keyword_search(query, top_k)

        # 3. 多路召回合并去重
        merged = self._merge_results(vector_results, keyword_results)

        # 4. BERT重排序
        reranked = await self._rerank(query, merged)

        return reranked[:self.rerank_top_k]

    async def add_document(self, file, doc_type: str = "text") -> Dict[str, Any]:
        """添加文档到知识库"""
        content = await self._extract_content(file, doc_type)
        doc_id = hashlib.md5(content.encode()).hexdigest()[:12]

        # 文本分片
        chunks = self._split_text(content)

        self.documents[doc_id] = {
            "doc_id": doc_id,
            "filename": getattr(file, "filename", "unknown"),
            "doc_type": doc_type,
            "chunks": chunks,
            "chunk_count": len(chunks),
        }

        return {
            "doc_id": doc_id,
            "chunks": len(chunks),
            "status": "indexed",
        }

    async def delete_document(self, doc_id: str):
        """删除文档"""
        if doc_id in self.documents:
            del self.documents[doc_id]

    async def search(self, query: str, top_k: int = 5, filter: Dict = None) -> List[Dict]:
        """知识库搜索"""
        results = []
        query_lower = query.lower()

        for doc_id, doc in self.documents.items():
            if filter and doc.get("doc_type") != filter.get("doc_type"):
                continue

            for idx, chunk in enumerate(doc["chunks"]):
                score = self._compute_similarity(query_lower, chunk.lower())
                if score > 0.1:
                    results.append({
                        "doc_id": doc_id,
                        "chunk_id": f"{doc_id}_{idx}",
                        "content": chunk,
                        "score": score,
                        "source": doc["filename"],
                    })

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    async def _vector_search(self, query: str, top_k: int) -> List[Dict]:
        """向量检索（模拟实现）"""
        # 实际应使用FAISS或Milvus
        return await self.search(query, top_k)

    async def _keyword_search(self, query: str, top_k: int) -> List[Dict]:
        """关键词检索（BM25模拟）"""
        return await self.search(query, top_k)

    def _merge_results(self, *result_lists: List[Dict]) -> List[Dict]:
        """合并多路召回结果"""
        seen = {}
        for results in result_lists:
            for r in results:
                key = r.get("chunk_id", r.get("content", ""))
                if key not in seen:
                    seen[key] = r
                else:
                    seen[key]["score"] = max(seen[key].get("score", 0), r.get("score", 0))
        return list(seen.values())

    async def _rerank(self, query: str, candidates: List[Dict]) -> List[Dict]:
        """BERT重排序"""
        # 实际应使用CrossEncoder等重排序模型
        for c in candidates:
            c["score"] = self._compute_similarity(query.lower(), c.get("content", "").lower())
        candidates.sort(key=lambda x: x["score"], reverse=True)
        return candidates

    def _compute_similarity(self, query: str, text: str) -> float:
        """计算简单相似度（Jaccard）"""
        query_words = set(query.split())
        text_words = set(text.split())
        if not query_words:
            return 0.0
        intersection = query_words & text_words
        union = query_words | text_words
        return len(intersection) / len(union) if union else 0.0

    async def _extract_content(self, file, doc_type: str) -> str:
        """提取文档内容"""
        if hasattr(file, "read"):
            content = await file.read()
            if isinstance(content, bytes):
                content = content.decode("utf-8", errors="ignore")
            return content
        return str(file)

    def _split_text(self, text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
        """文本分片"""
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            if chunk.strip():
                chunks.append(chunk.strip())
            start = end - overlap
        return chunks
