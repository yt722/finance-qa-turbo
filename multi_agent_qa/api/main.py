from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from model_service.agents import (
    FinanceExpert1, FinanceExpert2, FinanceExpert3,
    SportsExpert1, SportsExpert2, SportsExpert3,
    MedicalExpert1, MedicalExpert2, MedicalExpert3,
    NutritionExpert1, NutritionExpert2, NutritionExpert3,
    LawExpert1, LawExpert2, LawExpert3,
    EducationExpert1, EducationExpert2, EducationExpert3,
    MathExpert1, MathExpert2, MathExpert3,
    brt_model
)
import requests
import threading

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QuestionRequest(BaseModel):
    question: str

# ==========================================
# 多领域识别（稳定版）
# ==========================================
def ai_classify_domains(question: str) -> list:
    q = question.lower()
    matched = set()

    if any(k in q for k in ["健身", "运动", "练", "训练", "胸肌", "卧推", "俯卧撑", "体能"]):
        matched.add("体育")
    if any(k in q for k in ["吃", "营养", "饮食", "蛋白质", "鸡胸", "喝奶", "补钙"]):
        matched.add("营养")
    if any(k in q for k in ["感冒", "发烧", "痛", "医生", "病", "健康", "康复", "颈椎", "腰"]):
        matched.add("医疗")
    if any(k in q for k in ["股票", "基金", "理财", "投资"]):
        matched.add("金融")
    if any(k in q for k in ["合同", "法律", "工资"]):
        matched.add("法律")
    if any(k in q for k in ["学习", "考试", "教育"]):
        matched.add("教育")
    if any(k in q for k in ["数学", "函数", "计算"]):
        matched.add("数学")

    if matched:
        return list(matched)[:2]

    prompt = f"""
你是专业领域分类助手。
请分类用户问题，可以返回多个类别，用逗号分隔，只能返回：金融、体育、医疗、营养、法律、教育、数学
不要返回任何多余内容！

用户问题：{question}
分类结果：
    """.strip()

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2:1.5b",
                "prompt": prompt,
                "stream": False,
                "temperature": 0.0,
                "max_tokens": 30,
            },
            timeout=15
        )
        res = response.json()["response"].strip()
        domain_list = [d.strip() for d in res.split("，") if d.strip()]

        valid_domains = {"金融", "体育", "医疗", "营养", "法律", "教育", "数学"}
        final_domains = [d for d in domain_list if d in valid_domains]
        final_domains = list(dict.fromkeys(final_domains))[:2]

        if not final_domains:
            return ["医疗"]
        return final_domains

    except:
        return ["医疗"]

# ==========================================
# 单领域识别（保留）
# ==========================================
def ai_classify_domain(question: str) -> str:
    prompt = f"""
你是专业领域分类助手。
请严格分类用户问题，只能返回以下一个类别名称，不要返回任何其他文字：
金融、体育、医疗、营养、法律、教育、数学

用户问题：{question}
分类结果：
    """.strip()

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2:1.5b",
                "prompt": prompt,
                "stream": False,
                "temperature": 0.0,
                "max_tokens": 10,
                "stop": ["\n", " ", "。", "，"]
            },
            timeout=15
        )
        res = response.json()["response"].strip()

        if "医疗" in res: return "医疗"
        if "金融" in res: return "金融"
        if "体育" in res: return "体育"
        if "营养" in res: return "营养"
        if "法律" in res: return "法律"
        if "教育" in res: return "教育"
        if "数学" in res: return "数学"

        question = question.lower()
        if any(k in question for k in ["感冒", "发烧", "痛", "医生", "病", "健康", "康复", "颈椎", "腰"]):
            return "医疗"
        if any(k in question for k in ["股票", "基金", "理财", "投资", "资产", "风险"]):
            return "金融"
        if any(k in question for k in ["健身", "运动", "跑步", "体能"]):
            return "体育"
        if any(k in question for k in ["吃", "营养", "补钙", "减肥", "饮食"]):
            return "营养"
        if any(k in question for k in ["合同", "法律", "工资", "诈骗"]):
            return "法律"
        if any(k in question for k in ["学习", "考试", "孩子", "教育", "英语"]):
            return "教育"
        if any(k in question for k in ["数学", "函数", "计算", "概率"]):
            return "数学"

        return "医疗"
    except:
        return "医疗"

# ==========================================
# 统一决策融合（最终版，结论不截断）
# ==========================================
def decision_maker(question, expert_answers, domain):

    def get_expert_features(question, answer_text):
        q_words = set(question.lower().split())
        a_words = set(answer_text.lower().split())
        overlap = len(q_words & a_words) / max(len(q_words), 1)
        length_score = min(1.0, len(answer_text) / 250)
        detail_score = 1.0 if len(answer_text) > 100 else 0.6
        return [overlap, length_score, detail_score]

    feat_list = []
    score_list = []
    for ans in expert_answers:
        feat = get_expert_features(question, ans["text"])
        feat_list.append(feat)
        score_list.append(brt_model.predict_weight(feat))

    total = sum(score_list)
    weight_list = [round(s / total, 2) for s in score_list]

    def score2level(s):
        if s >= 0.75: return "高"
        elif s >= 0.55: return "中等"
        else: "低"

    def get_reason(feat, level):
        if level == "高":
            return "关键词匹配度高，回答详细完整"
        elif level == "中等":
            return "与问题相关，但详细程度一般"
        else:
            return "回答较笼统，信息覆盖度不足"

    ranked = sorted(zip(expert_answers, weight_list), key=lambda x: x[1], reverse=True)
    main = ranked[0][0]
    sup1 = ranked[1][0] if len(ranked) > 1 else main
    sup2 = ranked[2][0] if len(ranked) > 2 else sup1

    # ======================
    # 【已修复】结论完整输出，不截断
    # ======================
    main_txt = main["text"].replace("\n", " ").replace("1.", "").replace("2.", "").replace("3.", "").replace("4.", "").strip()
    main_sum = main_txt  # 全文输出，不省略

    sup1_txt = sup1["text"].split("。")[0] + "。"
    sup2_txt = sup2["text"].split("。")[0] + "。"

    final_conclusion = (
        f"综合专家意见，核心观点为：{main_sum} "
        f"此外，{sup1_txt} "
        f"同时，{sup2_txt}"
    )

    match_str = ""
    for i, (ans, feat, w) in enumerate(zip(expert_answers, feat_list, weight_list)):
        level = score2level(brt_model.predict_weight(feat))
        match_str += f"专家{i+1}（{ans['expert']}）: {level}，原因：{get_reason(feat, level)}\n"

    weight_str = ""
    for i, (ans, w) in enumerate(zip(expert_answers, weight_list)):
        weight_str += f"专家{i+1}（{ans['expert']}）: {w}\n"

    output = f"""匹配度分析：
{match_str}
权重分配：
{weight_str}
最终结论：{final_conclusion}"""

    return output

# ==========================================
# 专家获取
# ==========================================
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

# ==========================================
# 多领域并行获取答案
# ==========================================
def get_multi_domain_answers(domains, question):
    all_answers = []
    threads = []
    lock = threading.Lock()

    def worker(d):
        exps = get_expert_list(d)
        ans = []
        for e in exps:
            try:
                ans.append(e.run(question))
            except:
                ans.append({"expert": e.name, "text": "服务异常"})
        with lock:
            all_answers.append({"domain": d, "answers": ans})

    for d in domains:
        t = threading.Thread(target=worker, args=(d,))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    return all_answers

# ==========================================
# 最终接口：统一综合结论（不分领域展示）
# ==========================================
@app.post("/api/discuss")
async def discuss(req: QuestionRequest):
    question = req.question.strip()
    domains = ai_classify_domains(question)
    multi_results = get_multi_domain_answers(domains, question)

    all_answers = []
    for r in multi_results:
        all_answers.extend(r["answers"])

    final = decision_maker(question, all_answers, " + ".join(domains))

    return {
        "success": True,
        "domain": " + ".join(domains),
        "recognized_domains": domains,
        "answers": all_answers,
        "final_decision": final
    }

@app.get("/")
def root():
    return {"status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)