import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))

from agents import JobCopilot


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    copilot = JobCopilot(root / "data")
    result = copilot.analyze_job("job_001", query="我想投 AI Agent 开发工程师，帮我判断匹配度并生成沟通话术")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
