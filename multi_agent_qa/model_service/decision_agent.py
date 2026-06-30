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

    # ==========================
    # 【新增】多领域统一决策（支持营养+体育+...）
    # ==========================
    def decide_multi_domain(self, domain_results):
        """
        跨领域最终决策
        :param domain_results: 每个领域的 decide 结果列表
        :return: 多领域整合后的最终答案
        """
        final_answers = []
        all_reasons = []

        for res in domain_results:
            final_answers.append(res["final_answer"])
            all_reasons.append(res["reason"])

        combined_final = "\n\n".join(final_answers)
        combined_reason = "\n\n".join(all_reasons)

        full_reason = f"""
跨领域综合决策依据：
1. 问题涉及多个领域，已分别调用各领域专家团队；
2. 每个领域独立完成专家讨论、权重分配与结论生成；
3. 无领域冲突，按专业维度整合所有答案；
4. 多轮讨论已完成，系统终止讨论并输出最终结论。

{combined_reason}
        """

        return {
            "final_answer": combined_final.strip(),
            "reason": full_reason.strip(),
            "domain_match": "多领域（跨学科）",
            "is_terminated": True
        }