from dataclasses import dataclass
from typing import Callable, Any


@dataclass
class ToolCall:
    name: str
    args: dict
    result: Any


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, Callable[..., Any]] = {}

    def register(self, name: str, func: Callable[..., Any]) -> None:
        self._tools[name] = func

    def call(self, name: str, **kwargs) -> ToolCall:
        if name not in self._tools:
            raise KeyError(f"Tool not registered: {name}")
        result = self._tools[name](**kwargs)
        return ToolCall(name=name, args=kwargs, result=result)


def salary_gate(job: dict, min_salary_k: int) -> dict:
    low, high = job.get("salary_k", [0, 0])
    passed = high >= min_salary_k
    return {
        "passed": passed,
        "reason": "薪资达标" if passed else f"薪资上限 {high}K 低于期望 {min_salary_k}K",
        "salary_range": f"{low}-{high}K"
    }


def keyword_risk_gate(job: dict, avoid_keywords: list[str]) -> dict:
    text = f"{job.get('title', '')} {job.get('description', '')} {job.get('company', '')}"
    hits = [keyword for keyword in avoid_keywords if keyword in text]
    return {
        "passed": not hits,
        "hits": hits,
        "reason": "未命中风险词" if not hits else "命中风险词：" + "、".join(hits)
    }


def build_outreach(job: dict, matched_evidence: list[str]) -> str:
    evidence = "；".join(matched_evidence[:2]) if matched_evidence else "我有相关自动化和 AI 应用开发经验"
    return (
        f"您好，我关注到贵司的「{job['title']}」岗位。"
        f"我做过与岗位相关的项目：{evidence}。"
        "我对 Agent 工作流、工具调用、RAG/岗位匹配和工程化落地很感兴趣，"
        "希望有机会进一步沟通，谢谢。"
    )
