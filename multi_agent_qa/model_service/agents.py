import requests
import numpy as np
from .agent_base import BaseAgent
from sklearn.ensemble import GradientBoostingRegressor
import joblib
import os
import threading  # 只新增这一个导入


# ==========================
# 本地Ollama模型
# ==========================
def local_llm(system_prompt, user_question):
    try:
        resp = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2:1.5b",
                "prompt": f"{system_prompt}\n用户问题：{user_question}\n请专业、简洁、准确回答：",
                "stream": False
            },
            timeout=120
        )
        return resp.json()["response"].strip()
    except Exception as e:
        return "请确保 Ollama 已启动并运行 qwen2:1.5b 模型"


# ==========================
# BRT 决策模型（全局可用）
# ==========================
class BRTWeightModel:
    def __init__(self):
        self.model = None
        self.model_path = "brt_weight_model.pkl"
        self.load_or_train()

    def load_or_train(self):
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
        else:
            X = np.array([
                [0.95, 0.9, 0.9], [0.8, 0.85, 0.8], [0.7, 0.7, 0.75],
                [0.6, 0.6, 0.6], [0.5, 0.5, 0.5], [0.98, 0.95, 0.97]
            ])
            y = np.array([0.9, 0.75, 0.65, 0.5, 0.4, 0.95])
            self.model = GradientBoostingRegressor(n_estimators=100, max_depth=3)
            self.model.fit(X, y)
            joblib.dump(self.model, self.model_path)

    def predict_weight(self, features):
        score = self.model.predict([features])[0]
        return max(0.1, min(1.0, score))


# 全局初始化
brt_model = BRTWeightModel()


# ==========================
# 【新增】多领域专家调度工具函数
# ==========================
def get_expert_list(domain: str):
    if domain == "金融":
        return [FinanceExpert1(), FinanceExpert2(), FinanceExpert3()]
    if domain == "体育":
        return [SportsExpert1(), SportsExpert2(), SportsExpert3()]
    if domain == "医疗":
        return [MedicalExpert1(), MedicalExpert2(), MedicalExpert3()]
    if domain == "营养":
        return [NutritionExpert1(), NutritionExpert2(), NutritionExpert3()]
    if domain == "法律":
        return [LawExpert1(), LawExpert2(), LawExpert3()]
    if domain == "教育":
        return [EducationExpert1(), EducationExpert2(), EducationExpert3()]
    if domain == "数学":
        return [MathExpert1(), MathExpert2(), MathExpert3()]
    return []


# 【新增】多领域并行调用
def get_multi_domain_answers(domains: list, question: str, decision_maker):
    all_results = []
    threads = []
    lock = threading.Lock()

    def worker(domain):
        experts = get_expert_list(domain)
        ans_list = []
        for exp in experts:
            try:
                a = exp.run(question)
                ans_list.append(a)
            except:
                ans_list.append({"expert": exp.name, "text": "模型调用失败"})

        decision = decision_maker(question, ans_list, domain)
        with lock:
            all_results.append({
                "domain": domain,
                "experts": [e.name for e in experts],
                "answers": ans_list,
                "decision": decision
            })

    for d in domains:
        t = threading.Thread(target=worker, args=(d,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    return all_results


# ==========================
# 金融专家
# ==========================
class FinanceExpert1(BaseAgent):
    def __init__(self):
        super().__init__(name="投资分析师")

    def run(self, question):
        prompt = "你是专业投资分析师，精通A股、沪指、深指，回答专业准确"
        return {"expert": "投资分析师", "text": local_llm(prompt, question)}


class FinanceExpert2(BaseAgent):
    def __init__(self):
        super().__init__(name="风控专家")

    def run(self, question):
        prompt = "你是风险控制专家，擅长分析投资风险"
        return {"expert": "风控专家", "text": local_llm(prompt, question)}


class FinanceExpert3(BaseAgent):
    def __init__(self):
        super().__init__(name="资产配置师")

    def run(self, question):
        prompt = "你是资产配置规划师，擅长理财与投资规划"
        return {"expert": "资产配置师", "text": local_llm(prompt, question)}


# ==========================
# 体育专家
# ==========================
class SportsExpert1(BaseAgent):
    def __init__(self):
        super().__init__(name="健身教练")

    def run(self, question):
        prompt = "你是健身教练，回答运动、健身、燃脂问题"
        return {"expert": "健身教练", "text": local_llm(prompt, question)}


class SportsExpert2(BaseAgent):
    def __init__(self):
        super().__init__(name="运动营养师")

    def run(self, question):
        prompt = "你是运动营养师，擅长营养、恢复、代谢"
        return {"expert": "运动营养师", "text": local_llm(prompt, question)}


class SportsExpert3(BaseAgent):
    def __init__(self):
        super().__init__(name="体能训练师")

    def run(self, question):
        prompt = "你是体能训练师，擅长训练计划"
        return {"expert": "体能训练师", "text": local_llm(prompt, question)}


# ==========================
# 医疗专家
# ==========================
class MedicalExpert1(BaseAgent):
    def __init__(self):
        super().__init__(name="临床医生")

    def run(self, question):
        prompt = "你是临床医生，擅长健康、常见病建议"
        return {"expert": "临床医生", "text": local_llm(prompt, question)}


class MedicalExpert2(BaseAgent):
    def __init__(self):
        super().__init__(name="公卫专家")

    def run(self, question):
        prompt = "你是公共卫生专家，擅长预防保健"
        return {"expert": "公卫专家", "text": local_llm(prompt, question)}


class MedicalExpert3(BaseAgent):
    def __init__(self):
        super().__init__(name="康复医生")

    def run(self, question):
        prompt = "你是康复科医生，擅长恢复训练"
        return {"expert": "康复医生", "text": local_llm(prompt, question)}


# ==========================
# 营养专家
# ==========================
class NutritionExpert1(BaseAgent):
    def __init__(self):
        super().__init__(name="注册营养师")

    def run(self, question):
        prompt = "你是注册营养师，擅长膳食、营养、健康"
        return {"expert": "注册营养师", "text": local_llm(prompt, question)}


class NutritionExpert2(BaseAgent):
    def __init__(self):
        super().__init__(name="临床营养师")

    def run(self, question):
        prompt = "你是临床营养师，擅长调理营养"
        return {"expert": "临床营养师", "text": local_llm(prompt, question)}


class NutritionExpert3(BaseAgent):
    def __init__(self):
        super().__init__(name="运动营养师")

    def run(self, question):
        prompt = "你是运动营养师，擅长运动营养"
        return {"expert": "运动营养师", "text": local_llm(prompt, question)}


# ==========================
# 法律专家
# ==========================
class LawExpert1(BaseAgent):
    def __init__(self):
        super().__init__(name="执业律师")

    def run(self, question):
        prompt = "你是执业律师，擅长法律实务"
        return {"expert": "执业律师", "text": local_llm(prompt, question)}


class LawExpert2(BaseAgent):
    def __init__(self):
        super().__init__(name="企业法务")

    def run(self, question):
        prompt = "你是企业法律顾问，擅长合规风险"
        return {"expert": "企业法务", "text": local_llm(prompt, question)}


class LawExpert3(BaseAgent):
    def __init__(self):
        super().__init__(name="普法员")

    def run(self, question):
        prompt = "你是普法宣传员，通俗易懂"
        return {"expert": "普法员", "text": local_llm(prompt, question)}


# ==========================
# 教育专家
# ==========================
class EducationExpert1(BaseAgent):
    def __init__(self):
        super().__init__(name="教育研究员")

    def run(self, question):
        prompt = "你是教育研究员，擅长学习方法"
        return {"expert": "教育研究员", "text": local_llm(prompt, question)}


class EducationExpert2(BaseAgent):
    def __init__(self):
        super().__init__(name="特级教师")

    def run(self, question):
        prompt = "你是特级教师，擅长教学提升"
        return {"expert": "特级教师", "text": local_llm(prompt, question)}


class EducationExpert3(BaseAgent):
    def __init__(self):
        super().__init__(name="心理专家")

    def run(self, question):
        prompt = "你是学习心理专家，擅长心理与动机"
        return {"expert": "心理专家", "text": local_llm(prompt, question)}


# ==========================
# 数学专家
# ==========================
class MathExpert1(BaseAgent):
    def __init__(self):
        super().__init__(name="数学教授")

    def run(self, question):
        prompt = "你是数学教授，擅长理论与推导"
        return {"expert": "数学教授", "text": local_llm(prompt, question)}


class MathExpert2(BaseAgent):
    def __init__(self):
        super().__init__(name="竞赛教练")

    def run(self, question):
        prompt = "你是竞赛教练，擅长解题技巧"
        return {"expert": "竞赛教练", "text": local_llm(prompt, question)}


class MathExpert3(BaseAgent):
    def __init__(self):
        super().__init__(name="数学老师")

    def run(self, question):
        prompt = "你是中学数学老师，擅长基础教学"
        return {"expert": "数学老师", "text": local_llm(prompt, question)}