# 金融智能问答风控系统

基于多Agent与LoRA微调的金融智能问答风控系统，支持投研分析、交易辅助、合规风控等场景的智能化服务。

## 项目架构

```
bishe/
├── app/
│   ├── main.py                 # FastAPI应用入口
│   ├── core/                   # 核心配置
│   │   ├── config.py           # 应用配置
│   │   └── events.py           # 生命周期事件
│   ├── api/v1/                 # API路由
│   │   ├── endpoints/
│   │   │   ├── chat.py         # 智能问答接口
│   │   │   ├── knowledge.py    # 知识库管理
│   │   │   ├── agent.py        # Agent调度
│   │   │   ├── evaluate.py     # 评测体系
│   │   │   └── health.py       # 健康检查
│   │   └── router.py
│   ├── agent/                  # 多Agent调度框架
│   │   ├── base_agent.py       # Agent基类
│   │   ├── master_agent.py     # 主规划Agent
│   │   ├── react_agent.py      # ReAct范式Agent
│   │   ├── sub_agents.py       # 领域子Agent
│   │   └── tool_registry.py    # 工具注册中心
│   ├── services/               # 业务服务
│   │   ├── llm_service.py      # 大模型服务
│   │   ├── rag_service.py      # RAG检索服务
│   │   ├── model_manager.py    # 模型管理器
│   │   ├── evaluate_service.py # 评测服务
│   │   └── vector_store.py     # 向量存储
│   ├── tools/                  # 金融工具
│   │   └── finance_tools.py    # 行情/持仓/风控等工具
│   ├── middleware/             # 中间件
│   │   ├── exception.py        # 异常处理
│   │   └── logging.py          # 请求日志
│   ├── schemas/                # 数据模型
│   │   └── response.py         # 统一响应
│   └── static/                 # 前端静态资源
│       └── index.html          # 问答交互页面
├── tests/                      # 测试用例
│   ├── test_chat.py            # 问答测试
│   ├── test_agent.py           # Agent测试
│   ├── test_rag.py             # RAG测试
│   ├── test_evaluate.py        # 评测测试
│   └── test_performance.py     # 性能测试
├── requirements.txt            # 依赖包
├── pytest.ini                 # Pytest配置
└── .env.example               # 环境变量示例
```

## 核心功能

### 1. 多Agent调度框架
- **主规划Agent**：智能任务拆解与子Agent并发调度
- **投研Agent**：行情分析、数据研究、财报解读
- **交易Agent**：持仓测算、交易计算、成本估算
- **合规Agent**：交易合规检查、风险预警
- **多模态Agent**：图文混合输入处理

### 2. ReAct + Function Calling
- Thought -> Action -> Observation 推理循环
- 动态工具选择与参数封装
- 支持7种金融工具：行情查询、持仓测算、风控校验、技术分析、财报解析、合规检查、舆情分析

### 3. RAG多路检索
- 向量检索 + 关键词检索多路召回
- BERT/CrossEncoder重排序
- 文本分片与知识库管理

### 4. LoRA微调
- 投研/交易/合规三套场景适配器
- 4bit量化离线推理
- ONNX Runtime推理加速

### 5. 评测体系
- 参考GAIA、Agentbench标准
- 准确率/幻觉/工具调用/延迟多维指标
- Pytest + Allure可视化报告

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填入数据库和API密钥
```

### 启动服务

```bash
python -m app.main
```

访问 http://localhost:8000 查看前端页面，
访问 http://localhost:8000/docs 查看API文档。

### 运行测试

```bash
# 运行全部测试
pytest

# 生成Allure报告
pytest --alluredir=./reports/allure-results
allure serve ./reports/allure-results

# 并发压测（需安装JMeter）
# jmeter -n -t jmeter/load_test.jmx -l results.jtl
```

## API接口

| 接口 | 方法 | 描述 |
|------|------|------|
| /api/v1/chat/query | POST | 智能问答 |
| /api/v1/chat/stream | POST | 流式问答 |
| /api/v1/knowledge/upload | POST | 上传文档 |
| /api/v1/knowledge/search | POST | 知识检索 |
| /api/v1/agent/run | POST | Agent执行 |
| /api/v1/agent/tools | GET | 工具列表 |
| /api/v1/evaluate/run | POST | 执行评测 |
| /api/v1/evaluate/batch | POST | 批量评测 |
| /api/v1/health/check | GET | 健康检查 |

## 技术栈

- **后端**：FastAPI + Python 3.11
- **大模型**：阿里云百炼 / OpenAI
- **Agent框架**：自研ReAct + Function Calling
- **RAG**：FAISS + BERT重排序
- **微调**：LoRA + PEFT + 4bit量化
- **测试**：Pytest + Allure + JMeter
- **部署**：Docker + Uvicorn

## 作者

喻跳 - 浙江工业大学 软件工程
