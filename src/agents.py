import json
import time
from pathlib import Path

from retriever import TfidfRetriever, tokenize
from tools import ToolRegistry, salary_gate, keyword_risk_gate, build_outreach


TAG_RULES = {
    "agent": ["agent", "智能体", "任务规划", "自主", "llm"],
    "rag": ["rag", "检索增强", "知识库", "问答"],
    "workflow": ["workflow", "工作流", "编排", "流程"],
    "tool_calling": ["tool", "工具调用", "function", "mcp", "外部系统"],
    "mcp": ["mcp", "连接器", "tools"],
    "observability": ["trace", "日志", "可观测", "审计", "回溯"],
    "approval": ["审批", "确认", "human", "人工"],
    "reliability": ["失败恢复", "异常", "稳定", "长期运行"],
    "retrieval": ["召回", "检索", "向量", "搜索"],
    "rerank": ["rerank", "重排", "排序"],
    "search": ["搜索", "相关性", "语义匹配"],
    "evaluation": ["评测", "准确率", "指标"],
    "backend": ["后端", "fastapi", "服务"],
    "chatbi": ["chatbi", "text2sql", "数据分析"],
    "fullstack": ["全栈", "前端", "界面"]
}


class Trace:
    def __init__(self):
        self.steps = []

    def add(self, name: str, payload: dict) -> None:
        self.steps.append({"step": name, "payload": payload})


class JobCopilot:
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.resume = self._load_json("resume_profile.json")
        self.jobs = self._load_json("job_posts.json")
        self.docs = self._load_json("knowledge_base.json")
        self.retriever = TfidfRetriever(self.docs)
        self.tools = ToolRegistry()
        self.tools.register("salary_gate", salary_gate)
        self.tools.register("keyword_risk_gate", keyword_risk_gate)
        self.tools.register("build_outreach", build_outreach)

    def _load_json(self, name: str):
        return json.loads((self.data_dir / name).read_text(encoding="utf-8"))

    @staticmethod
    def extract_tags(text: str) -> list[str]:
        lowered = (text or "").lower()
        tokens = set(tokenize(text))
        tags = []
        for tag, keywords in TAG_RULES.items():
            if any(keyword.lower() in lowered or keyword.lower() in tokens for keyword in keywords):
                tags.append(tag)
        return sorted(tags)

    def match_resume(self, job: dict) -> dict:
        resume_skills = {skill.lower() for skill in self.resume["skills"]}
        required = {skill.lower() for skill in job.get("requirements", [])}
        must_have = {skill.lower() for skill in job.get("must_have", [])}
        overlap = sorted(resume_skills & required)
        must_overlap = sorted(resume_skills & must_have)
        required_score = len(overlap) / max(len(required), 1)
        must_score = len(must_overlap) / max(len(must_have), 1)
        score = round((required_score * 0.55 + must_score * 0.45) * 100)
        evidence = []
        for project in self.resume["projects"]:
            project_text = " ".join([project["summary"], *project["evidence"], *project["tags"]]).lower()
            if any(skill in project_text for skill in overlap) or "workflow" in project_text:
                evidence.extend(project["evidence"])
        return {
            "score": score,
            "matched_skills": overlap,
            "matched_must_have": must_overlap,
            "evidence": evidence[:3]
        }

    def analyze_job(self, job_id: str, query: str | None = None) -> dict:
        started = time.perf_counter()
        trace = Trace()
        job = next(job for job in self.jobs if job["id"] == job_id)
        query_text = query or f"{job['title']} {job['description']}"

        retrieved = self.retriever.search(query_text, top_k=3)
        trace.add("retrieve_context", {"query": query_text, "docs": retrieved})

        extracted_tags = self.extract_tags(job["description"] + " " + " ".join(job["requirements"]))
        trace.add("parse_jd", {"job_id": job_id, "tags": extracted_tags})

        match = self.match_resume(job)
        trace.add("match_resume", match)

        salary_check = self.tools.call(
            "salary_gate",
            job=job,
            min_salary_k=self.resume["career_constraints"]["min_salary_k"]
        )
        risk_check = self.tools.call(
            "keyword_risk_gate",
            job=job,
            avoid_keywords=self.resume["career_constraints"]["avoid_keywords"]
        )
        trace.add("tool_checks", {"salary": salary_check.result, "risk": risk_check.result})

        should_apply = match["score"] >= 55 and salary_check.result["passed"] and risk_check.result["passed"]
        decision = "recommend_apply" if should_apply else "needs_review"
        outreach = self.tools.call("build_outreach", job=job, matched_evidence=match["evidence"]).result
        trace.add("approval_gate", {
            "decision": decision,
            "requires_human_approval": True,
            "draft_outreach": outreach
        })

        latency_ms = round((time.perf_counter() - started) * 1000, 2)
        return {
            "job_id": job_id,
            "title": job["title"],
            "company": job["company"],
            "tags": extracted_tags,
            "match_score": match["score"],
            "decision": decision,
            "draft_outreach": outreach,
            "latency_ms": latency_ms,
            "trace": trace.steps
        }
