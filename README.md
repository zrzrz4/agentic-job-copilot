# Agentic Job Copilot

面向 AI Agent / 大模型应用岗位的作品集项目：一个可评测、可追踪、带人类审批门的岗位匹配与投递决策 Agent。

## 为什么做这个项目

2026 年最吃香的 Agent 项目不是单纯聊天机器人，而是能落到业务流程里的 Agentic RAG / Tool Calling / MCP / Observability 项目。企业更关心：

- Agent 能不能基于可靠上下文做判断
- 能不能调用工具并留下审计记录
- 能不能评测效果，而不是只靠 demo 感觉
- 对外发送、投递、修改数据前能不能有人类审批

本项目把这些能力落到求职场景：读取岗位 JD 和候选人项目经历，检索相关知识，解析岗位标签，计算匹配度，生成沟通话术，并把最终投递动作放入人工审批门。

## 项目能力

- RAG 检索：使用本地 TF-IDF 检索岗位/Agent 知识库，返回 Top-K 上下文。
- JD 解析：抽取 Agent、RAG、Workflow、Tool Calling、MCP、Observability 等岗位能力标签。
- 简历匹配：基于候选人技能、项目证据和岗位 must-have 计算匹配分。
- Tool Calling：通过工具注册表调用薪资检查、风险词检查、沟通话术生成。
- Human Approval Gate：Agent 只生成建议和草稿，最终行动需要人工确认。
- Trace：输出每一步的检索、解析、匹配、工具调用、审批状态。
- Eval：内置评测集，计算标签准确率、Top-K 召回、P95 延迟和人工时间节省。

## 架构

```mermaid
flowchart LR
    A["User Query / Job ID"] --> B["Retriever"]
    B --> C["JD Parser Agent"]
    C --> D["Resume Matcher Agent"]
    D --> E["Tool Registry"]
    E --> F["Salary Gate"]
    E --> G["Risk Gate"]
    E --> H["Outreach Generator"]
    H --> I["Human Approval Gate"]
    I --> J["Trace + Decision"]
```

## 目录结构

```text
agentic_job_copilot/
  data/
    resume_profile.json
    job_posts.json
    knowledge_base.json
    eval_cases.json
  src/
    agents.py
    retriever.py
    tools.py
    evaluate.py
    demo.py
  reports/
    eval_report.json
  README.md
```

## 快速运行

项目只使用 Python 标准库，无需安装依赖。

```bash
python src/demo.py
```

运行评测：

```bash
python src/evaluate.py --no-write
```

在普通本地环境也可以写入评测报告：

```bash
python src/evaluate.py
```

## 当前评测结果

评测口径：本地构造的 `5 个岗位 + 5 条知识库 + 5 条评测 Case`。这些指标用于作品集说明和简历展示，不冒充线上生产数据。

| 指标 | 结果 | 说明 |
| --- | ---: | --- |
| 问答/解析准确率 | 75.48% | 使用岗位关键能力标签 F1 作为可复现代理指标 |
| Top-K 召回率 | 80.00% | 评测 Case 的相关知识文档是否进入 Top-3 |
| P95 响应延迟 | 0.17 ms | 本地规则与 TF-IDF 工作流延迟 |
| 人工处理时间节省 | 85.2% | 5 个 Case 从人工 100 分钟降到 Agent 辅助 14.8 分钟 |

## Demo 输出示例

```json
{
  "job_id": "job_001",
  "title": "AI Agent 开发工程师",
  "match_score": 91,
  "decision": "recommend_apply",
  "tags": ["agent", "chatbi", "rag", "retrieval", "tool_calling", "workflow"],
  "trace": [
    {"step": "retrieve_context"},
    {"step": "parse_jd"},
    {"step": "match_resume"},
    {"step": "tool_checks"},
    {"step": "approval_gate"}
  ]
}
```

## 可以如何升级成真实生产版

- 将 `TfidfRetriever` 替换为 Embedding + Milvus / pgvector / Elasticsearch hybrid search。
- 将规则 JD Parser 替换为 LLM 结构化抽取，并保留规则作为 fallback。
- 增加 LangGraph 状态机，实现可中断、可重试、可回放的 Agent Workflow。
- 增加 MCP Server，把岗位搜索、简历读取、邮件/IM 草稿、日历提醒封装为标准工具。
- 接入 OpenTelemetry / Arize Phoenix / LangSmith 类追踪系统，记录每次检索、工具调用、成本和失败原因。
- 增加审批队列 UI，做到“Agent 准备，人类确认，再执行”。

## 简历写法

可把本项目写成：

> Agentic Job Copilot：面向 AI Agent 岗位求职场景，独立开发可评测、可追踪、带人类审批门的岗位匹配 Agent。系统包含 RAG 检索、JD 能力标签解析、简历证据匹配、Tool Calling、薪资/风险规则检查、沟通话术生成和 Trace 记录。在自建 5 条评测 Case 上，Top-K 召回率 80.00%，关键标签 F1 75.48%，P95 延迟 0.17ms，模拟人工处理时间从 100 分钟降至 14.8 分钟，节省 85.2%。

