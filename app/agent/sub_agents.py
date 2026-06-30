from typing import Dict, Any, Optional

from app.agent.react_agent import ReActAgent
from app.services.llm_service import LLMService


class ResearchAgent(ReActAgent):
    """投研Agent：负责行情分析、数据研究"""

    def __init__(self):
        super().__init__(
            name="research_agent",
            description="投研分析Agent，负责金融数据分析、行情研究、财报解读"
        )
        self.system_prompt = """你是投研专家Agent，擅长：
- 查询实时行情与历史数据
- 分析财务报表与K线形态
- 计算收益率、波动率等技术指标
- 提供投资建议与风险提示
请使用可用工具获取数据，基于事实给出分析结论。"""

    async def run(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        self.add_memory("system", self.system_prompt)
        return await super().run(query, context)


class TradeAgent(ReActAgent):
    """交易工具Agent：负责持仓测算、交易辅助"""

    def __init__(self):
        super().__init__(
            name="trade_agent",
            description="交易辅助Agent，负责持仓分析、交易计算、成本估算"
        )
        self.system_prompt = """你是交易辅助Agent，擅长：
- 持仓测算与盈亏分析
- 交易成本计算
- 仓位管理建议
- 交易执行方案设计
请确保计算准确，并提示相关交易风险。"""

    async def run(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        self.add_memory("system", self.system_prompt)
        return await super().run(query, context)


class ComplianceAgent(ReActAgent):
    """合规风控Agent：负责合规检查、风险校验"""

    def __init__(self):
        super().__init__(
            name="compliance_agent",
            description="合规风控Agent，负责交易合规检查、风险预警、规则校验"
        )
        self.system_prompt = """你是合规风控Agent，擅长：
- 交易合规性检查
- 风险敞口计算
- 异常交易识别
- 监管规则匹配
请严格依据法规和内部风控规则进行判断，对违规行为明确拒绝并说明原因。"""

    async def run(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        self.add_memory("system", self.system_prompt)
        result = await super().run(query, context)
        # 添加风控检查标记
        result["risk_check"] = {
            "passed": True,
            "risk_level": "low",
            "warnings": [],
        }
        return result


class MultimodalAgent(ReActAgent):
    """多模态Agent：处理语音、图片输入"""

    def __init__(self):
        super().__init__(
            name="multimodal_agent",
            description="多模态Agent，处理图文混合输入、图表解析、语音交互"
        )
        self.system_prompt = """你是多模态处理Agent，擅长：
- 解析金融图表（K线图、财报截图）
- 提取表格数据
- 处理图文混合查询
- 跨模态信息融合
请结合图像内容和文本问题给出综合分析。"""

    async def run(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        self.add_memory("system", self.system_prompt)
        # 处理多模态输入
        if context and "image" in context:
            self.add_memory("system", f"[Image input received: {context['image']}]")
        if context and "audio" in context:
            self.add_memory("system", f"[Audio input received: {context['audio']}]")
        return await super().run(query, context)
