import os
from typing import Optional, Dict, Any
from loguru import logger

from app.core.config import settings


class ModelManager:
    """模型管理器：LoRA适配器加载、ONNX推理加速"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        self.base_model_path = settings.BASE_MODEL_PATH
        self.lora_model_path = settings.LORA_MODEL_PATH
        self.onnx_model_path = settings.ONNX_MODEL_PATH
        self.loaded_models: Dict[str, Any] = {}
        self.current_adapter = "default"

    def load_base_model(self) -> bool:
        """加载基础模型"""
        logger.info(f"Loading base model from {self.base_model_path}")
        # 模拟加载
        self.loaded_models["base"] = {"name": "qwen-7b", "status": "loaded"}
        return True

    def load_lora_adapter(self, adapter_name: str) -> bool:
        """加载LoRA适配器"""
        adapter_path = os.path.join(self.lora_model_path, adapter_name)
        logger.info(f"Loading LoRA adapter: {adapter_name}")

        adapters = {
            "research": "投研场景适配器",
            "trade": "交易场景适配器",
            "compliance": "合规风控适配器",
        }

        self.loaded_models[f"lora_{adapter_name}"] = {
            "name": adapter_name,
            "path": adapter_path,
            "description": adapters.get(adapter_name, "通用适配器"),
            "status": "loaded",
        }
        self.current_adapter = adapter_name
        return True

    def switch_adapter(self, scenario: str) -> str:
        """切换场景适配器"""
        adapter_map = {
            "research": "research",
            "trade": "trade",
            "compliance": "compliance",
        }
        adapter = adapter_map.get(scenario, "default")
        self.load_lora_adapter(adapter)
        return adapter

    def get_model_info(self) -> Dict[str, Any]:
        """获取当前模型信息"""
        return {
            "base_model": self.loaded_models.get("base", {}),
            "current_adapter": self.current_adapter,
            "loaded_adapters": [
                k for k in self.loaded_models.keys() if k.startswith("lora_")
            ],
            "quantization": "4bit",
            "inference_backend": "onnxruntime",
        }

    def unload_model(self, model_name: str):
        """卸载模型"""
        if model_name in self.loaded_models:
            del self.loaded_models[model_name]
            logger.info(f"Model unloaded: {model_name}")

    async def inference(self, prompt: str, adapter: str = None) -> str:
        """模型推理"""
        if adapter and adapter != self.current_adapter:
            self.load_lora_adapter(adapter)
        # 实际推理逻辑
        return f"[Model inference with adapter={self.current_adapter}]: {prompt[:50]}..."
