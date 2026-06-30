# model_service/expert_model.py
import os
import torch
from model_service.base_model import BaseModel, ModelLoadError, ModelPredictError
from utils.logger import logger
from config.config import CONFIG  # 导入全局配置


class ExpertModel(BaseModel):
    """领域专家模型（继承自BaseModel，实现具体的加载和推理逻辑）"""

    def __init__(self, domain: str):
        """
        初始化领域专家模型
        :param domain: 领域名称（如"金融"、"医疗"、"教育"）
        """
        # 从配置中获取该领域模型的路径
        self.domain = domain
        self.model_dir = CONFIG["model"]["expert_model_dir"]
        self.model_path = os.path.join(self.model_dir, f"{domain}_expert_model.pth")

        # 调用父类初始化（自动执行load_model）
        super().__init__(self.model_path)

    def load_model(self):
        """模拟加载领域专家模型（无需真实 .pth 文件）"""
        try:
            # 核心修改：不用加载真实.pth文件，直接用字符串模拟模型对象
            self.model = f"mock_{self.domain}_expert_model"  # 模拟模型实例
            logger.info(f"✅ 模拟{self.domain}专家模型加载成功（无真实文件）")

        except Exception as e:
            logger.error(f"❌ 领域{self.domain}的专家模型加载失败：{str(e)}")
            raise ModelLoadError(str(e))

    def predict(self, input_data: str) -> dict:
        """
        实现抽象方法：领域专家模型推理
        :param input_data: 用户输入的问题文本
        :return: 推理结果（字典格式，包含领域匹配度、回答等）
        """
        try:
            # 模拟推理逻辑（后续替换为你真实的模型推理代码）
            # 这里只是示例，你需要替换为自己的模型forward逻辑
            with torch.no_grad():  # 推理时禁用梯度计算，节省资源
                # 假设你的模型输入是文本，输出是领域匹配度+回答
                domain_score = 0.95  # 领域匹配度（示例值）
                expert_answer = f"【{self.domain}专家回答】：{input_data} 的专业解答..."  # 示例回答

            result = {
                "domain": self.domain,
                "domain_score": domain_score,
                "answer": expert_answer,
                "status": "success"
            }
            logger.info(f"✅ 领域{self.domain}专家模型推理成功：输入={input_data[:20]}...")
            return result

        except Exception as e:
            logger.error(f"❌ 领域{self.domain}专家模型推理失败：{str(e)}")
            raise ModelPredictError(str(e))


# 测试代码（可选，运行该文件时验证模型加载/推理）
if __name__ == "__main__":
    # 注意：测试前需确保data/expert_models/下有对应的模型文件（如"金融_expert_model.pth"）
    try:
        finance_expert = ExpertModel(domain="金融")
        result = finance_expert.predict("什么是股票基金？")
        print("推理结果：", result)
    except Exception as e:
        print("测试失败：", str(e))