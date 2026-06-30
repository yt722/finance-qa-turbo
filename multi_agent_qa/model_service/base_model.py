# model_service/base_model.py
from abc import ABC, abstractmethod
from utils.logger import logger


class BaseModel(ABC):
    """所有模型的基类（抽象类），规定模型必须实现「加载」和「推理」方法"""
    def __init__(self, model_path):
        self.model_path = model_path
        self.model = None
        self.load_model()

    @abstractmethod
    def load_model(self):
        """抽象方法：加载模型（子类必须实现）"""
        pass

    @abstractmethod
    def predict(self, input_data):
        """抽象方法：模型推理（子类必须实现）"""
        pass


class ModelLoadError(Exception):
    """模型加载失败时抛出的异常"""
    pass


class ModelPredictError(Exception):
    """模型推理失败时抛出的异常"""
    pass