import asyncio
from typing import Dict, Any, Optional, List
from loguru import logger

from app.agent.base_agent import BaseAgent
from app.agent.react_agent import ReActAgent
from app.agent.sub_agents import ResearchAgent, TradeAgent, ComplianceAgent, MultimodalAgent
from app.agent.tool_registry import ToolRegistry
from app.services.rag_service import RAGService
from app.services.llm_service import LLMService
from app.core.config import settings


class MasterAgent(BaseAgent):
    """
    主规划Agent：负责智能任务拆解与子Agent并发调度
    """

    def __init__(self):
        super().__init__(
            name="master_agent",
            description="主规划Agent，负责任务拆解、子Agent调度、结果聚合"
        )
        self.llm_service = LLMService()
        self.rag_service = RAGService()
        self.sub_agents = {
            "research": ResearchAgent(),
            "trade": TradeAgent(),
            "compliance": ComplianceAgent(),
            "multimodal": MultimodalAgent(),
        }

    async def run(
        self,
        query: str,
        session_id: Optional[str] = None,
        use_rag: bool = True,
        use_tools: bool = True,
        multimodal: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        执行主流程
        """
        self.reset_iteration()
        self.add_memory("user", query)

        # 1. 输入清洗与意图识别
        intent = await self._classify_intent(query)
        logger.info(f"Query intent classified: {intent}")

        # 2. RAG检索（如启用）
        rag_context = None
        if use_rag:
            rag_context = await self.rag_service.retrieve(query)
            self.add_memory("system", f"RAG context: {rag_context}")

        # 3. 任务拆解
        subtasks = await self._decompose_task(query, intent)
        logger.info(f"Task decomposed into {len(subtasks)} subtasks")

        # 4. 并发调度子Agent
        results = await self._dispatch_subagents(subtasks, multimodal)

        # 5. 结果聚合与风控校验
        final_result = await self._aggregate_results(query, results, rag_context)

        # 6. 合规检查
        if "compliance" in results:
            compliance_result = results["compliance"]
            final_result["risk_check"] = compliance_result.get("risk_check", {})

        return final_result

    async def run_with_subagent(
        self,
        query: str,
        agent_type: str,
        session_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """调用特定子Agent"""
        if agent_type not in self.sub_agents:
            raise ValueError(f"Unknown agent type: {agent_type}")
        agent = self.sub_agents[agent_type]
        return await agent.run(query, context)

    async def run_stream(
        self,
        query: str,
        session_id: Optional[str] = None,
        use_rag: bool = True,
        use_tools: bool = True,
    ):
        """流式执行"""
        result = await self.run(query, session_id, use_rag, use_tools)
        # 模拟流式输出
        words = result["answer"].split()
        for word in words:
            yield word + " "
            await asyncio.sleep(0.05)

    async def _classify_intent(self, query: str) -> Dict[str, Any]:
        """意图识别"""
        prompt = f"""分析以下用户查询的意图，返回JSON格式：
{{"intent": "research|trade|compliance|general", "confidence": 0.9, "entities": []}}

查询：{query}"""
        try:
            response = await self.llm_service.generate(prompt)
            import json
            return json.loads(response)
        except:
            return {"intent": "general", "confidence": 1.0, "entities": []}

    async def _decompose_task(self, query: str, intent: Dict[str, Any]) -> List[Dict[str, Any]]:
        """任务拆解"""
        subtasks = []

        # 根据意图分配子任务
        intent_type = intent.get("intent", "general")

        if intent_type == "research":
            subtasks.append({"agent": "research", "task": query, "priority": 1})
        elif intent_type == "trade":
            subtasks.append({"agent": "trade", "task": query, "priority": 1})
            subtasks.append({"agent": "compliance", "task": f"校验交易合规性: {query}", "priority": 2})
        elif intent_type == "compliance":
            subtasks.append({"agent": "compliance", "task": query, "priority": 1})
        else:
            # 通用查询，可能需要多个Agent协作
            subtasks.append({"agent": "research", "task": query, "priority": 1})

        return subtasks

    async def _dispatch_subagents(
        self,
        subtasks: List[Dict[str, Any]],
        multimodal: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """并发调度子Agent"""
        tasks = []
        for subtask in subtasks:
            agent_name = subtask["agent"]
            if agent_name in self.sub_agents:
                agent = self.sub_agents[agent_name]
                context = multimodal if agent_name == "multimodal" else None
                tasks.append(
                    asyncio.create_task(
                        agent.run(subtask["task"], context),
                        name=agent_name,
                    )
                )

        # 并发执行，带超时控制
        results = {}
        if tasks:
            done, pending = await asyncio.wait(
                tasks,
                timeout=settings.AGENT_TIMEOUT,
                return_when=asyncio.ALL_COMPLETED,
            )

            for task in done:
                try:
                    agent_name = task.get_name()
                    result = task.result()
                    results[agent_name] = result
                except Exception as e:
                    logger.error(f"Subagent error: {e}")

            # 取消超时任务
            for task in pending:
                task.cancel()

        return results

    async def _aggregate_results(
        self,
        query: str,
        results: Dict[str, Any],
        rag_context: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """结果聚合"""
        # 收集各Agent的答案
        answers = []
        tools_used = []

        for agent_name, result in results.items():
            if "answer" in result:
                answers.append(f"[{agent_name}] {result['answer']}")
            if "tools_used" in result:
                tools_used.extend(result["tools_used"])

        # 使用LLM生成最终答案
        if len(answers) > 1:
            combined = "\n".join(answers)
            prompt = f"""基于以下各专家Agent的分析结果，给出综合回答：

用户问题：{query}

各Agent分析：
{combined}

请整合以上信息，给出简洁、准确的最终回答。"""
            final_answer = await self.llm_service.generate(prompt)
        elif answers:
            final_answer = answers[0].split("] ", 1)[-1]
        else:
            final_answer = "抱歉，暂时无法回答您的问题。"

        return {
            "answer": final_answer,
            "reasoning": combined if len(answers) > 1 else "",
            "tools_used": list(set(tools_used)),
            "sources": rag_context[:3] if rag_context else [],
        }
