import re
from typing import Dict, Any, List, Optional
from loguru import logger

from app.agent.base_agent import BaseAgent
from app.agent.tool_registry import ToolRegistry
from app.services.llm_service import LLMService


class ReActAgent(BaseAgent):
    """
    ReAct范式Agent：Reasoning + Acting
    支持Thought -> Action -> Observation循环
    """

    def __init__(self, name: str = "react_agent", description: str = "ReAct reasoning agent"):
        super().__init__(name, description)
        self.llm_service = LLMService()
        self.tool_registry = ToolRegistry()

    async def run(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        执行ReAct循环
        """
        self.reset_iteration()
        self.add_memory("user", query)

        tools_desc = self._get_tools_description()
        prompt = self._build_react_prompt(query, tools_desc)

        final_answer = None
        tools_used = []

        while not self.increment_iteration():
            # 调用LLM生成Thought/Action
            response = await self.llm_service.generate(prompt)
            logger.debug(f"ReAct iteration {self.current_iteration}: {response[:200]}...")

            # 解析Thought和Action
            thought, action, action_input = self._parse_action(response)

            if thought:
                self.add_memory("assistant", f"Thought: {thought}")

            if action and action != "Final Answer":
                # 执行工具调用
                self.add_memory("assistant", f"Action: {action}\nAction Input: {action_input}")
                tools_used.append(action)

                try:
                    result = self.tool_registry.call_tool(action, **action_input)
                    observation = str(result)
                except Exception as e:
                    observation = f"Error: {str(e)}"

                self.add_memory("system", f"Observation: {observation}")
                prompt += f"\nThought: {thought}\nAction: {action}\nAction Input: {action_input}\nObservation: {observation}\n"
            else:
                # 生成最终答案
                final_answer = action_input or response
                self.add_memory("assistant", f"Final Answer: {final_answer}")
                break

        return {
            "answer": final_answer or "无法生成答案",
            "reasoning": self._extract_reasoning(),
            "tools_used": list(set(tools_used)),
            "iterations": self.current_iteration,
        }

    def _get_tools_description(self) -> str:
        """获取工具描述"""
        tools = self.tool_registry.list_tools()
        desc_parts = []
        for t in tools:
            desc_parts.append(
                f"- {t['name']}: {t['description']}\n  参数: {t['parameters']}"
            )
        return "\n".join(desc_parts)

    def _build_react_prompt(self, query: str, tools_desc: str) -> str:
        """构建ReAct提示词"""
        return f"""你是一个金融智能助手，可以使用以下工具来回答问题：

{tools_desc}

请按照以下格式思考并行动：
Question: 用户的问题
Thought: 思考下一步该怎么做
Action: 要使用的工具名称（或"Final Answer"如果可以直接回答）
Action Input: 工具参数（JSON格式）
Observation: 工具返回的结果
... (可以重复 Thought/Action/Action Input/Observation)
Thought: 我现在知道最终答案了
Action: Final Answer
Action Input: 最终答案内容

开始！

Question: {query}
Thought:"""

    def _parse_action(self, text: str) -> tuple:
        """解析Thought和Action"""
        thought = ""
        action = ""
        action_input = ""

        # 提取Thought
        thought_match = re.search(r"Thought:\s*(.+?)(?=\nAction:|$)", text, re.DOTALL)
        if thought_match:
            thought = thought_match.group(1).strip()

        # 提取Action
        action_match = re.search(r"Action:\s*(.+?)(?=\nAction Input:|$)", text, re.DOTALL)
        if action_match:
            action = action_match.group(1).strip()

        # 提取Action Input
        input_match = re.search(r"Action Input:\s*(.+?)(?=\nObservation:|$)", text, re.DOTALL)
        if input_match:
            action_input = input_match.group(1).strip()
            # 尝试解析JSON
            try:
                import json
                parsed = json.loads(action_input)
                action_input = parsed
            except:
                pass

        return thought, action, action_input

    def _extract_reasoning(self) -> str:
        """提取推理过程"""
        reasoning_steps = []
        for mem in self.memory:
            if mem["role"] == "assistant" and mem["content"].startswith("Thought:"):
                reasoning_steps.append(mem["content"])
        return "\n".join(reasoning_steps)

    async def run_stream(self, query: str, context: Optional[Dict[str, Any]] = None):
        """流式执行"""
        result = await self.run(query, context)
        yield result["answer"]
