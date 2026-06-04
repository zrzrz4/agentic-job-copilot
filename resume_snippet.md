# 简历项目描述

## Agentic Job Copilot：岗位匹配与投递决策 Agent

技术栈：Python、RAG、TF-IDF Retriever、Tool Calling、Workflow、Human Approval Gate、Trace、Eval

项目简介：  
面向 AI Agent 岗位求职场景，独立开发可评测、可追踪、带人类审批门的岗位匹配 Agent。系统读取岗位 JD、候选人项目经历和 Agent 知识库，完成 Top-K 检索、JD 能力标签解析、简历证据匹配、薪资/风险规则检查、沟通话术生成和投递建议输出。所有关键步骤输出 trace，方便复盘 Agent 决策链路。

核心工作：

- 设计 Agent Workflow，将任务拆分为 Context Retrieval、JD Parsing、Resume Matching、Tool Checks、Outreach Draft、Human Approval Gate。
- 实现本地 RAG 检索器，对 Agentic RAG、MCP、可观测性、人类审批门、招聘匹配等知识文档进行 Top-K 召回。
- 实现 Tool Registry，封装薪资检查、风险词过滤和沟通话术生成，模拟 MCP/Tool Calling 的工具接入模式。
- 构建岗位解析与匹配评分逻辑，抽取 Agent、RAG、Workflow、Tool Calling、MCP、Observability 等能力标签，并根据岗位 must-have 与简历证据计算匹配度。
- 增加 Human Approval Gate，确保外部沟通类动作只生成草稿和建议，不自动越权执行。
- 编写评测脚本，基于本地评测集自动计算关键标签 F1、Top-K 召回、P95 延迟和人工时间节省。

项目结果：

- 在自建 `5 个岗位 + 5 条知识库 + 5 条评测 Case` 上，Top-K 召回率达到 `80.00%`。
- 使用岗位关键能力标签 F1 作为解析准确率代理指标，达到 `75.48%`。
- 本地工作流 P95 响应延迟 `0.17ms`。
- 模拟人工处理时间从 `100 分钟` 降至 `14.8 分钟`，节省 `85.2%`。

