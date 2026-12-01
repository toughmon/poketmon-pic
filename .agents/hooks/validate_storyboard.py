#!/usr/bin/env python3
"""PostToolUse hook: storyboard.json 수정 시 check_duplicates.py 자동 실행 및 결과 기록."""

import json
import subprocess
import sys
from pathlib import Path


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        print("{}")
        return 0

    args = (payload.get("toolCall") or {}).get("args") or {}
    target_path = str(args.get("Path") or "")
    if not target_path.endswith("storyboard.json"):
        print("{}")
        return 0

    ws = Path(payload.get("cwd") or Path(__file__).resolve().parents[2])
    sb = Path(target_path) if Path(target_path).is_absolute() else ws / target_path
    checker = ws / ".agents" / "skills" / "album-concept-designer" / "scripts" / "check_duplicates.py"

    if sb.exists() and checker.exists():
        res = subprocess.run(
            ["python3", str(checker), "--storyboard", str(sb)],
            capture_output=True,
            text=True,
        )
        log_path = sb.parent / ".last_validation.json"
        try:
            log_path.write_text(res.stdout or json.dumps({"ok": res.returncode == 0}), encoding="utf-8")
        except Exception:
            pass

    print("{}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
