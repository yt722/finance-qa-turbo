import os
import re
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass
from loguru import logger


@dataclass
class ResearchReport:
    """研报数据"""
    report_id: str
    title: str
    stock_code: str
    stock_name: str
    analyst: str
    institution: str
    publish_date: str
    rating: str
    target_price: Optional[float]
    current_price: Optional[float]
    upside_downside: Optional[float]
    summary: str
    key_points: List[str]
    risk_factors: List[str]
    industry: str
    pages: int


class ResearchReportService:
    """研报分析服务：支持研报上传、解析、关键信息提取、评级追踪"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self.reports_dir = "./data/research_reports"
        os.makedirs(self.reports_dir, exist_ok=True)
        self._reports: Dict[str, ResearchReport] = {}

    async def upload_report(self, file, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """上传研报"""
        content = await self._extract_content(file)
        report_id = hashlib.md5(content.encode()).hexdigest()[:12]

        # 解析研报内容
        parsed = await self._parse_report_content(content, metadata or {})
        parsed["report_id"] = report_id
        parsed["filename"] = getattr(file, "filename", "unknown")
        parsed["upload_time"] = datetime.now().isoformat()

        # 保存
        filepath = os.path.join(self.reports_dir, f"{report_id}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(parsed, f, ensure_ascii=False, indent=2)

        self._reports[report_id] = ResearchReport(**parsed)

        return {
            "report_id": report_id,
            "stock_code": parsed.get("stock_code"),
            "title": parsed.get("title"),
            "rating": parsed.get("rating"),
            "status": "uploaded",
        }

    async def _extract_content(self, file) -> str:
        """提取文件内容"""
        if hasattr(file, "read"):
            content = await file.read()
            if isinstance(content, bytes):
                content = content.decode("utf-8", errors="ignore")
            return content
        return str(file)

    async def _parse_report_content(self, content: str, metadata: Dict) -> Dict[str, Any]:
        """解析研报内容，提取关键信息"""
        # 提取标题
        title = metadata.get("title", self._extract_title(content))

        # 提取股票代码
        stock_code = metadata.get("stock_code", self._extract_stock_code(content))

        # 提取股票名称
        stock_name = metadata.get("stock_name", self._extract_stock_name(content))

        # 提取评级
        rating = metadata.get("rating", self._extract_rating(content))

        # 提取目标价
        target_price = metadata.get("target_price", self._extract_target_price(content))

        # 提取当前价格
        current_price = metadata.get("current_price", self._extract_current_price(content))

        # 计算涨跌幅空间
        upside_downside = None
        if target_price and current_price and current_price > 0:
            upside_downside = round((target_price - current_price) / current_price * 100, 2)

        # 提取分析师和机构
        analyst = metadata.get("analyst", self._extract_analyst(content))
        institution = metadata.get("institution", self._extract_institution(content))

        # 提取发布日期
        publish_date = metadata.get("publish_date", self._extract_date(content))

        # 提取摘要
        summary = metadata.get("summary", self._extract_summary(content))

        # 提取核心观点
        key_points = metadata.get("key_points", self._extract_key_points(content))

        # 提取风险提示
        risk_factors = metadata.get("risk_factors", self._extract_risk_factors(content))

        # 提取行业
        industry = metadata.get("industry", self._extract_industry(content))

        return {
            "report_id": "",
            "title": title,
            "stock_code": stock_code,
            "stock_name": stock_name,
            "analyst": analyst,
            "institution": institution,
            "publish_date": publish_date,
            "rating": rating,
            "target_price": target_price,
            "current_price": current_price,
            "upside_downside": upside_downside,
            "summary": summary,
            "key_points": key_points,
            "risk_factors": risk_factors,
            "industry": industry,
            "pages": metadata.get("pages", 0),
        }

    def _extract_title(self, content: str) -> str:
        """提取标题"""
        lines = content.split("\n")
        for line in lines[:20]:
            line = line.strip()
            if len(line) > 10 and len(line) < 100:
                return line
        return "未识别标题"

    def _extract_stock_code(self, content: str) -> str:
        """提取股票代码"""
        patterns = [
            r"(\d{6})\.?(SH|SZ|BJ)",
            r"股票代码[：:]\s*(\d{6})",
            r"[\(（](\d{6})[\)）]",
        ]
        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1)
        return ""

    def _extract_stock_name(self, content: str) -> str:
        """提取股票名称"""
        patterns = [
            r"([\u4e00-\u9fa5]{2,8})\s*[\(（]\d{6}[\)）]",
            r"公司名称[：:]\s*([\u4e00-\u9fa5]{2,8})",
        ]
        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1)
        return ""

    def _extract_rating(self, content: str) -> str:
        """提取投资评级"""
        ratings = ["买入", "增持", "中性", "减持", "卖出", "强烈推荐", "推荐", "审慎推荐"]
        for rating in ratings:
            if rating in content:
                return rating
        return "未评级"

    def _extract_target_price(self, content: str) -> Optional[float]:
        """提取目标价"""
        patterns = [
            r"目标价[：:]\s*(\d+\.?\d*)",
            r"目标价格[：:]\s*(\d+\.?\d*)",
            r"目标价.*?([\d\.]+)\s*元",
        ]
        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return float(match.group(1))
        return None

    def _extract_current_price(self, content: str) -> Optional[float]:
        """提取当前价格"""
        patterns = [
            r"当前价[：:]\s*(\d+\.?\d*)",
            r"收盘价[：:]\s*(\d+\.?\d*)",
            r"现价.*?([\d\.]+)\s*元",
        ]
        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return float(match.group(1))
        return None

    def _extract_analyst(self, content: str) -> str:
        """提取分析师"""
        patterns = [
            r"分析师[：:]\s*([^\n]{2,20})",
            r"研究员[：:]\s*([^\n]{2,20})",
        ]
        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1).strip()
        return ""

    def _extract_institution(self, content: str) -> str:
        """提取机构"""
        patterns = [
            r"([\u4e00-\u9fa5]{2,10}证券)",
            r"([\u4e00-\u9fa5]{2,10}研究所)",
            r"([\u4e00-\u9fa5]{2,10}券商)",
        ]
        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1)
        return ""

    def _extract_date(self, content: str) -> str:
        """提取日期"""
        patterns = [
            r"(\d{4}[年/-]\d{1,2}[月/-]\d{1,2}[日]?)",
            r"发布日期[：:]\s*(\d{4}[年/-]\d{1,2}[月/-]\d{1,2})",
        ]
        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1)
        return datetime.now().strftime("%Y-%m-%d")

    def _extract_summary(self, content: str) -> str:
        """提取摘要"""
        # 查找"摘要"、"核心观点"等关键词后的内容
        patterns = [
            r"摘要[：:](.*?)(?=\n\n|\n[^\n]{2,}|$)",
            r"核心观点[：:](.*?)(?=\n\n|\n[^\n]{2,}|$)",
            r"投资要点[：:](.*?)(?=\n\n|\n[^\n]{2,}|$)",
        ]
        for pattern in patterns:
            match = re.search(pattern, content, re.DOTALL)
            if match:
                summary = match.group(1).strip()
                if len(summary) > 20:
                    return summary[:500]
        return content[:300] if len(content) > 300 else content

    def _extract_key_points(self, content: str) -> List[str]:
        """提取核心观点"""
        points = []
        # 查找列表项
        list_patterns = [
            r"[\d①②③④⑤⑥⑦⑧⑨⑩]\.\s*([^\n]{10,200})",
            r"[•·-]\s*([^\n]{10,200})",
        ]
        for pattern in list_patterns:
            matches = re.findall(pattern, content)
            points.extend([m.strip() for m in matches[:5]])

        if not points:
            # 从摘要中提取句子
            sentences = re.split(r"[。；]", content[:800])
            points = [s.strip() + "。" for s in sentences if len(s.strip()) > 15][:5]

        return points[:5]

    def _extract_risk_factors(self, content: str) -> List[str]:
        """提取风险因素"""
        risks = []
        # 查找风险部分
        risk_section = re.search(r"风险[提示因素]*[：:](.*?)(?=\n\n|\Z)", content, re.DOTALL)
        if risk_section:
            risk_text = risk_section.group(1)
            sentences = re.split(r"[。；]", risk_text)
            risks = [s.strip() + "。" for s in sentences if len(s.strip()) > 10][:5]

        if not risks:
            default_risks = [
                "宏观经济波动风险",
                "行业竞争加剧风险",
                "政策监管变化风险",
                "公司经营不及预期风险",
            ]
            return default_risks

        return risks

    def _extract_industry(self, content: str) -> str:
        """提取行业"""
        patterns = [
            r"行业[：:]\s*([\u4e00-\u9fa5]{2,10})",
            r"所属行业[：:]\s*([\u4e00-\u9fa5]{2,10})",
        ]
        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1)
        return ""

    async def get_report(self, report_id: str) -> Optional[Dict]:
        """获取研报详情"""
        filepath = os.path.join(self.reports_dir, f"{report_id}.json")
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    async def list_reports(self, stock_code: str = None, institution: str = None,
                           rating: str = None, limit: int = 20) -> List[Dict]:
        """列出游报列表"""
        reports = []
        for filename in os.listdir(self.reports_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(self.reports_dir, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    report = json.load(f)

                if stock_code and report.get("stock_code") != stock_code:
                    continue
                if institution and institution not in report.get("institution", ""):
                    continue
                if rating and report.get("rating") != rating:
                    continue

                reports.append(report)

        # 按发布日期排序
        reports.sort(key=lambda x: x.get("publish_date", ""), reverse=True)
        return reports[:limit]

    async def analyze_ratings(self, stock_code: str) -> Dict[str, Any]:
        """分析某只股票的研报评级分布"""
        reports = await self.list_reports(stock_code=stock_code, limit=100)

        rating_distribution = {}
        target_prices = []
        institutions = set()
        latest_rating = None
        consensus_target = None

        for r in reports:
            rating = r.get("rating", "未评级")
            rating_distribution[rating] = rating_distribution.get(rating, 0) + 1

            if r.get("target_price"):
                target_prices.append(r["target_price"])

            if r.get("institution"):
                institutions.add(r["institution"])

            if not latest_rating:
                latest_rating = {
                    "rating": rating,
                    "institution": r.get("institution"),
                    "publish_date": r.get("publish_date"),
                    "target_price": r.get("target_price"),
                }

        if target_prices:
            consensus_target = round(sum(target_prices) / len(target_prices), 2)

        return {
            "stock_code": stock_code,
            "total_reports": len(reports),
            "rating_distribution": rating_distribution,
            "target_price_stats": {
                "avg": consensus_target,
                "min": min(target_prices) if target_prices else None,
                "max": max(target_prices) if target_prices else None,
            },
            "institutions": list(institutions),
            "latest_rating": latest_rating,
            "consensus": self._generate_consensus(rating_distribution, consensus_target),
        }

    def _generate_consensus(self, distribution: Dict, avg_target: float) -> str:
        """生成一致性预期"""
        total = sum(distribution.values())
        if total == 0:
            return "暂无研报覆盖"

        buy_count = distribution.get("买入", 0) + distribution.get("强烈推荐", 0) + distribution.get("推荐", 0)
        hold_count = distribution.get("增持", 0) + distribution.get("中性", 0) + distribution.get("审慎推荐", 0)
        sell_count = distribution.get("减持", 0) + distribution.get("卖出", 0)

        buy_pct = buy_count / total * 100

        if buy_pct >= 60:
            consensus = f"机构普遍看好，买入评级占比{buy_pct:.0f}%"
        elif buy_pct >= 40:
            consensus = f"机构观点偏积极，买入评级占比{buy_pct:.0f}%"
        elif sell_count > buy_count:
            consensus = "机构观点偏谨慎，看空比例较高"
        else:
            consensus = "机构观点分歧，建议关注后续业绩验证"

        if avg_target:
            consensus += f"，一致目标价{avg_target}元"

        return consensus

    async def compare_reports(self, report_ids: List[str]) -> Dict[str, Any]:
        """对比多篇研报"""
        reports = []
        for rid in report_ids:
            report = await self.get_report(rid)
            if report:
                reports.append(report)

        return {
            "reports": reports,
            "comparison": {
                "ratings": [{"id": r["report_id"], "rating": r["rating"]} for r in reports],
                "target_prices": [{"id": r["report_id"], "target": r.get("target_price")} for r in reports],
                "institutions": list(set(r.get("institution", "") for r in reports)),
            },
        }
