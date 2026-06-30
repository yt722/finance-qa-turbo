import os
from typing import Optional, Dict, Any, AsyncGenerator
from loguru import logger

from app.core.config import settings


class LLMService:
    """大模型服务：支持阿里云百炼、OpenAI等接口"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self.api_key = settings.DASHSCOPE_API_KEY or os.getenv("DASHSCOPE_API_KEY")
        self.model = "qwen-max"

    async def generate(self, prompt: str, temperature: float = 0.7, max_tokens: int = 2048) -> str:
        """同步生成文本"""
        try:
            # 优先使用阿里云百炼API
            if self.api_key:
                return await self._call_dashscope(prompt, temperature, max_tokens)
            # fallback: 模拟响应
            return await self._mock_generate(prompt)
        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            return await self._mock_generate(prompt)

    async def generate_stream(self, prompt: str, temperature: float = 0.7) -> AsyncGenerator[str, None]:
        """流式生成文本"""
        response = await self.generate(prompt, temperature)
        # 模拟流式输出
        import asyncio
        words = response.split()
        for word in words:
            yield word + " "
            await asyncio.sleep(0.02)

    async def _call_dashscope(self, prompt: str, temperature: float, max_tokens: int) -> str:
        """调用阿里云百炼API"""
        import httpx
        url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "input": {"prompt": prompt},
            "parameters": {
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
        }
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=payload, headers=headers)
            data = resp.json()
            return data.get("output", {}).get("text", "")

    async def _mock_generate(self, prompt: str) -> str:
        """模拟LLM响应（用于演示和测试）"""
        # 根据prompt内容返回不同的模拟响应
        if "Final Answer" in prompt or "Thought:" in prompt:
            return """Thought: 根据可用工具，我可以直接回答这个问题。
Action: Final Answer
Action Input: 根据分析，当前市场行情呈现震荡上行趋势。建议您关注以下要点：
1. 大盘指数近期在3200点附近波动，成交量温和放大
2. 北向资金持续净流入，显示外资对A股信心增强
3. 建议关注科技、消费板块的投资机会，同时注意控制仓位风险"""

        if "intent" in prompt.lower():
            import json
            if any(k in prompt for k in ["买", "卖", "交易", "持仓", "成本"]):
                return json.dumps({"intent": "trade", "confidence": 0.92, "entities": []})
            elif any(k in prompt for k in ["合规", "风险", "监管"]):
                return json.dumps({"intent": "compliance", "confidence": 0.88, "entities": []})
            else:
                return json.dumps({"intent": "research", "confidence": 0.85, "entities": []})

        return """根据您的查询，我整理了以下信息：

1. 当前市场总体处于震荡整理阶段，主要指数波动幅度收窄
2. 从技术面看，MACD指标出现金叉信号，短期有望延续反弹
3. 资金流向显示主力资金在科技板块有明显布局
4. 建议采取均衡配置策略，保持60%左右仓位，重点关注业绩确定性强的龙头企业

风险提示：以上分析仅供参考，不构成投资建议。股市有风险，投资需谨慎。"""
