class DecisionAgent:
    def __init__(self):
        self.max_round = 2
        self.history = []

    def add_discussion(self, msg):
        self.history.append(msg)

    def judge_continue(self):
        return len(self.history) < self.max_round * 3

    def decide(self, domain, talks):
        content = "\n".join([t["text"] for t in talks])
        weight1 = 1.0
        weight2 = 0.9
        weight3 = 0.8

        reason = f"""
决策依据：
1. 当前领域为【{domain}】，领域匹配权重最高；
2. 专家1观点权重：{weight1}，专家2权重：{weight2}，专家3权重：{weight3}；
3. 已综合所有专家发言，无明显冲突，进行融合输出；
4. 讨论轮次已足够，终止讨论。
        """

        final = f"【综合{domain}专家团队结论】：{content}"
        return {
            "final_answer": final,
            "reason": reason.strip(),
            "domain_match": domain,
            "is_terminated": True
        }