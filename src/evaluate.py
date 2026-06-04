import argparse
import json
import statistics
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))

from agents import JobCopilot


def precision(expected: set[str], actual: set[str]) -> float:
    if not actual:
        return 0.0
    return len(expected & actual) / len(actual)


def recall(expected: set[str], actual: set[str]) -> float:
    if not expected:
        return 1.0
    return len(expected & actual) / len(expected)


def f1(expected: set[str], actual: set[str]) -> float:
    p = precision(expected, actual)
    r = recall(expected, actual)
    if p + r == 0:
        return 0.0
    return 2 * p * r / (p + r)


def percentile_95(values: list[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = max(0, round(0.95 * (len(ordered) - 1)))
    return ordered[index]


def run_eval(write_report: bool = True) -> dict:
    root = Path(__file__).resolve().parents[1]
    data_dir = root / "data"
    reports_dir = root / "reports"
    reports_dir.mkdir(exist_ok=True)

    copilot = JobCopilot(data_dir)
    cases = json.loads((data_dir / "eval_cases.json").read_text(encoding="utf-8"))

    rows = []
    for case in cases:
        result = copilot.analyze_job(case["job_id"], query=case["query"])
        retrieved_ids = [doc["id"] for doc in result["trace"][0]["payload"]["docs"]]
        expected_docs = set(case["relevant_doc_ids"])
        expected_tags = set(case["expected_tags"])
        actual_tags = set(result["tags"])
        top_k_recall = len(expected_docs & set(retrieved_ids)) / len(expected_docs)
        tag_f1 = f1(expected_tags, actual_tags)
        rows.append({
            "case_id": case["id"],
            "job_id": case["job_id"],
            "retrieved_ids": retrieved_ids,
            "expected_doc_ids": sorted(expected_docs),
            "top_k_recall": round(top_k_recall, 4),
            "expected_tags": sorted(expected_tags),
            "actual_tags": sorted(actual_tags),
            "tag_f1": round(tag_f1, 4),
            "match_score": result["match_score"],
            "decision": result["decision"],
            "latency_ms": result["latency_ms"],
            "baseline_minutes": case["baseline_minutes"],
            "agent_minutes": case["agent_minutes"]
        })

    top_k_recall_avg = statistics.mean(row["top_k_recall"] for row in rows)
    answer_accuracy = statistics.mean(row["tag_f1"] for row in rows)
    latencies = [row["latency_ms"] for row in rows]
    baseline_minutes = sum(row["baseline_minutes"] for row in rows)
    agent_minutes = sum(row["agent_minutes"] for row in rows)
    time_saved = (baseline_minutes - agent_minutes) / baseline_minutes

    summary = {
        "dataset": "5 个岗位 + 5 条知识库 + 5 条评测 Case",
        "answer_accuracy_tag_f1": round(answer_accuracy, 4),
        "top_k_recall": round(top_k_recall_avg, 4),
        "p95_latency_ms": round(percentile_95(latencies), 2),
        "manual_time_saved": round(time_saved, 4),
        "manual_time_saved_percent": round(time_saved * 100, 1),
        "baseline_minutes_total": round(baseline_minutes, 1),
        "agent_minutes_total": round(agent_minutes, 1),
        "cases": rows
    }

    if write_report:
        (reports_dir / "eval_report.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-write", action="store_true", help="Print metrics without writing reports/eval_report.json")
    args = parser.parse_args()
    print(json.dumps(run_eval(write_report=not args.no_write), ensure_ascii=False, indent=2))
