#!/usr/bin/env python3
"""PreToolUse hook: build_album.py 실행 전 storyboard 및 QA 루프 완료 여부를 검증한다."""

import json
import subprocess
import sys
from pathlib import Path


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        print(json.dumps({"decision": "allow"}))
        return 0

    args = (payload.get("toolCall") or {}).get("args") or {}
    cmd = str(args.get("CommandLine") or "")
    if "build_album.py" not in cmd or "--help" in cmd:
        print(json.dumps({"decision": "allow"}))
        return 0

    ws = Path(payload.get("cwd") or Path(__file__).resolve().parents[2])
    sb = ws / "_workspace" / "01_storyboard" / "storyboard.json"
    checker = ws / ".agents" / "skills" / "album-concept-designer" / "scripts" / "check_duplicates.py"
    qa_report = ws / "_workspace" / "03_qa" / "qa_report.json"

    if sb.exists() and checker.exists():
        res = subprocess.run(
            ["python3", str(checker), "--storyboard", str(sb)],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            print(json.dumps({
                "decision": "deny",
                "reason": f"storyboard.json 검증 실패(중복 또는 단독 모드 위반): {res.stdout.strip()}",
            }, ensure_ascii=False))
            return 0

    if not qa_report.exists():
        print(json.dumps({
            "decision": "deny",
            "reason": "QA 검수 리포트(_workspace/03_qa/qa_report.json)가 없습니다. 비주얼 QA를 먼저 완료하세요.",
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
                "decision": "deny",
                "reason": f"QA 불합격 컷({pending_retry})이 재시도 한도(v3) 전에 남아 있습니다. 재생성 후 QA를 통과하세요.",
            }, ensure_ascii=False))
            return 0
    except Exception as exc:
        print(json.dumps({
            "decision": "deny",
            "reason": f"qa_report.json 파싱 실패: {exc}",
        }, ensure_ascii=False))
        return 0

    print(json.dumps({"decision": "allow"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
