from typing import Dict, Callable, Any, List
from dataclasses import dataclass
from loguru import logger


@dataclass
class Tool:
    name: str
    description: str
    func: Callable
    parameters: Dict[str, Any]
    required_params: List[str]


class ToolRegistry:
    """工具注册中心，管理所有金融工具"""

    _instance = None
    _tools: Dict[str, Tool] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def register(cls, name: str, description: str, func: Callable,
                 parameters: Dict[str, Any] = None, required_params: List[str] = None):
        """注册工具"""
        cls._tools[name] = Tool(
            name=name,
            description=description,
            func=func,
            parameters=parameters or {},
            required_params=required_params or [],
        )
        logger.info(f"Tool registered: {name}")

    @classmethod
    def get_tool(cls, name: str) -> Tool:
        """获取工具"""
        if name not in cls._tools:
            raise ValueError(f"Tool not found: {name}")
        return cls._tools[name]

    @classmethod
    def list_tools(cls) -> List[Dict[str, Any]]:
        """列出所有工具"""
        return [
            {
                "name": t.name,
                "description": t.description,
                "parameters": t.parameters,
                "required_params": t.required_params,
            }
            for t in cls._tools.values()
        ]

    @classmethod
    def call_tool(cls, name: str, **kwargs) -> Any:
        """调用工具"""
        tool = cls.get_tool(name)
        # 验证必需参数
        for param in tool.required_params:
            if param not in kwargs:
                raise ValueError(f"Missing required parameter: {param}")
        return tool.func(**kwargs)

    @classmethod
    def register_default_tools(cls):
        """注册默认金融工具"""
        from app.tools import finance_tools
        finance_tools.register_all()
