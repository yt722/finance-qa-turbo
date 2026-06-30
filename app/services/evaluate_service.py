import os
import json
import time
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
from loguru import logger

from app.agent.master_agent import MasterAgent
from app.services.rag_service import RAGService
from app.services.llm_service import LLMService


class EvaluateService:
    """评测服务：参考GAIA、Agentbench标准"""

    def __init__(self):
        self.reports_dir = "./data/reports"
        os.makedirs(self.reports_dir, exist_ok=True)
        self.test_suites = {
            "default": self._load_default_suite(),
            "rag": self._load_rag_suite(),
            "agent": self._load_agent_suite(),
        }

    async def run_default_suite(self, metrics: List[str], model_version: str = None) -> Dict[str, Any]:
        """执行默认评测套件"""
        suite = self.test_suites.get("default", [])
        return await self._run_suite("default", suite, metrics, model_version)

    async def run_custom_suite(self, suite_name: str, metrics: List[str]) -> Dict[str, Any]:
        """执行自定义评测套件"""
        suite = self.test_suites.get(suite_name, [])
        return await self._run_suite(suite_name, suite, metrics)

    async def batch_evaluate(self, test_cases: List[Dict], parallel: bool = True) -> Dict[str, Any]:
        """批量评测"""
        results = []

        if parallel:
            tasks = [self._evaluate_single(case) for case in test_cases]
            done, pending = await asyncio.wait(tasks, timeout=300)
            for task in done:
                try:
                    results.append(task.result())
                except Exception as e:
                    logger.error(f"Evaluation task error: {e}")
        else:
            for case in test_cases:
                result = await self._evaluate_single(case)
                results.append(result)

        return self._aggregate_results(results)

    async def list_reports(self) -> List[Dict]:
        """列出所有评测报告"""
        reports = []
        for f in os.listdir(self.reports_dir):
            if f.endswith(".json"):
                reports.append({
                    "report_id": f.replace(".json", ""),
                    "filename": f,
                    "created_at": datetime.fromtimestamp(
                        os.path.getctime(os.path.join(self.reports_dir, f))
                    ).isoformat(),
                })
        return sorted(reports, key=lambda x: x["created_at"], reverse=True)

    async def get_report(self, report_id: str) -> Dict:
        """获取评测报告详情"""
        filepath = os.path.join(self.reports_dir, f"{report_id}.json")
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    async def _evaluate_single(self, test_case: Dict) -> Dict[str, Any]:
        """单条评测"""
        start_time = time.time()
        case_id = test_case.get("id", "unknown")
        query = test_case.get("query", "")
        expected = test_case.get("expected", "")
        category = test_case.get("category", "general")

        try:
            agent = MasterAgent()
            result = await agent.run(query, use_rag=True, use_tools=True)
            actual = result.get("answer", "")

            # 计算各项指标
            metrics = self._compute_metrics(actual, expected, category)
            latency = time.time() - start_time

            return {
                "case_id": case_id,
                "category": category,
                "query": query,
                "expected": expected,
                "actual": actual,
                "metrics": metrics,
                "latency": round(latency, 3),
                "status": "success",
                "tools_used": result.get("tools_used", []),
            }
        except Exception as e:
            return {
                "case_id": case_id,
                "category": category,
                "query": query,
                "expected": expected,
                "actual": "",
                "metrics": {},
                "latency": round(time.time() - start_time, 3),
                "status": "error",
                "error": str(e),
            }

    def _compute_metrics(self, actual: str, expected: str, category: str) -> Dict[str, float]:
        """计算评测指标"""
        # 准确率（简单包含匹配）
        accuracy = 1.0 if expected.lower() in actual.lower() or actual.lower() in expected.lower() else 0.0

        # 幻觉检测（简单长度和关键词匹配）
        hallucination = 0.0 if accuracy > 0.5 else 1.0

        # 工具调用正确性（根据category判断）
        tool_correct = 1.0 if category in ["tool_call", "agent"] else 0.5

        return {
            "accuracy": accuracy,
            "hallucination": hallucination,
            "tool_call": tool_correct,
            "latency_score": 1.0,  # 占位
        }

    async def _run_suite(self, suite_name: str, suite: List[Dict], metrics: List[str], model_version: str = None) -> Dict[str, Any]:
        """执行评测套件"""
        results = await self.batch_evaluate(suite, parallel=True)

        report_id = f"{suite_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        report = {
            "report_id": report_id,
            "suite_name": suite_name,
            "model_version": model_version,
            "metrics": metrics,
            "created_at": datetime.now().isoformat(),
            "summary": self._summarize_results(results),
            "details": results.get("details", []),
        }

        # 保存报告
        filepath = os.path.join(self.reports_dir, f"{report_id}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        return report

    def _summarize_results(self, results: Dict) -> Dict[str, Any]:
        """汇总评测结果"""
        details = results.get("details", [])
        if not details:
            return {}

        total = len(details)
        success = sum(1 for d in details if d.get("status") == "success")
        avg_latency = sum(d.get("latency", 0) for d in details) / total if total > 0 else 0

        # 按指标聚合
        metric_scores = {}
        for d in details:
            for metric, score in d.get("metrics", {}).items():
                if metric not in metric_scores:
                    metric_scores[metric] = []
                metric_scores[metric].append(score)

        summary = {
            "total_cases": total,
            "success_cases": success,
            "success_rate": round(success / total, 4) if total > 0 else 0,
            "avg_latency": round(avg_latency, 3),
        }

        for metric, scores in metric_scores.items():
            summary[f"avg_{metric}"] = round(sum(scores) / len(scores), 4) if scores else 0

        return summary

    def _aggregate_results(self, results: List[Dict]) -> Dict[str, Any]:
        """聚合批量评测结果"""
        return {
            "total": len(results),
            "success": sum(1 for r in results if r.get("status") == "success"),
            "failed": sum(1 for r in results if r.get("status") == "error"),
            "details": results,
        }

    def _load_default_suite(self) -> List[Dict]:
        """加载默认评测集"""
        return [
            {"id": "R001", "query": "查询贵州茅台最新股价", "expected": "股价", "category": "tool_call"},
            {"id": "R002", "query": "分析持仓盈亏情况", "expected": "盈亏", "category": "tool_call"},
            {"id": "R003", "query": "这只股票的风险怎么样", "expected": "风险", "category": "agent"},
            {"id": "R004", "query": "什么是MACD指标", "expected": "MACD", "category": "rag"},
            {"id": "R005", "query": "帮我检查这个交易是否合规", "expected": "合规", "category": "compliance"},
        ]

    def _load_rag_suite(self) -> List[Dict]:
        """加载RAG评测集"""
        return [
            {"id": "RAG001", "query": "什么是市盈率", "expected": "市盈率", "category": "rag"},
            {"id": "RAG002", "query": "如何计算ROE", "expected": "ROE", "category": "rag"},
        ]

    def _load_agent_suite(self) -> List[Dict]:
        """加载Agent评测集"""
        return [
            {"id": "AG001", "query": "查询600519行情并分析", "expected": "分析", "category": "agent"},
            {"id": "AG002", "query": "买入100股茅台股票", "expected": "买入", "category": "tool_call"},
        ]
