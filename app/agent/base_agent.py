from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import uuid
from datetime import datetime


class BaseAgent(ABC):
    """Agent基类，定义统一接口"""

    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.agent_id = str(uuid.uuid4())
        self.created_at = datetime.now()
        self.memory: List[Dict[str, Any]] = []
        self.max_iterations = 10
        self.current_iteration = 0

    @abstractmethod
    async def run(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """执行Agent任务"""
        pass

    def add_memory(self, role: str, content: str, metadata: Optional[Dict] = None):
        """添加记忆"""
        self.memory.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {},
        })

    def get_memory(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取最近记忆"""
        return self.memory[-limit:]

    def clear_memory(self):
        """清空记忆"""
        self.memory = []

    def reset_iteration(self):
        """重置迭代计数"""
        self.current_iteration = 0

    def increment_iteration(self) -> bool:
        """增加迭代计数，返回是否超出限制"""
        self.current_iteration += 1
        return self.current_iteration > self.max_iterations
