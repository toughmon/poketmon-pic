#!/usr/bin/env python3
"""Stop hook: 생성된 이미지가 있는데 QA 루프가 미완료 상태면 종료를 막고 루프를 이어간다."""

import json
import sys
from pathlib import Path


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        print("{}")
        return 0

    if payload.get("continuationActive") is True:
        print("{}")
        return 0
    if payload.get("terminationReason") != "NO_TOOL_CALL":
        print("{}")
        return 0

    ws = Path(payload.get("cwd") or Path(__file__).resolve().parents[2])
    processed_dir = ws / "_workspace" / "02_images" / "processed"
    qa_report = ws / "_workspace" / "03_qa" / "qa_report.json"

    has_images = processed_dir.exists() and any(processed_dir.glob("page_*.png"))
    if not has_images:
        print("{}")
        return 0

    if not qa_report.exists():
        print(json.dumps({
            "decision": "continue",
            "reason": "생성된 이미지(_workspace/02_images/processed/)에 대한 비주얼 QA 검수(_workspace/03_qa/qa_report.json)가 아직 완료되지 않았습니다. QA 검수를 완료한 뒤 종료하세요.",
        }, ensure_ascii=False))
        return 0

    try:
        qa = json.loads(qa_report.read_text(encoding="utf-8"))
        pending_retry = [
            p.get("page_id")
            for p in qa.get("pages", [])
            if not p.get("passed") and int(p.get("inspected_version", 1)) < 3
        ]
        if pending_retry:
            print(json.dumps({
                "decision": "continue",
                "reason": f"QA 불합격 컷({pending_retry})이 재시도 한도(v3)에 도달하지 않았습니다. 해당 컷을 재생성·재검수한 뒤 종료하세요.",
            }, ensure_ascii=False))
            return 0
    except Exception:
        pass

    print("{}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
