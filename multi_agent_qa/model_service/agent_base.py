class BaseAgent:
    """所有智能体的基类"""

    def __init__(self, name: str):
        self.name = name
        self.role = "expert"

    def run(self, input_data: dict) -> dict:
        """核心推理方法（子类必须实现）"""
        raise NotImplementedError("子类必须实现run方法")