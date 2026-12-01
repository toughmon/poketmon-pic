#!/usr/bin/env python3
"""
storyboard.json 포켓몬 중복 점검 스크립트
- 각 컷의 pokemons 목록 안에서 같은 종이 두 번 이상 나오는지 확인
- generation_prompt 안의 복수 수량 표현(two X, pair of, twin 등)을 탐지
- 문제가 없으면 종료 코드 0, 하나라도 있으면 1
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

# 리전폼·이로치 접두어를 떼어 같은 종으로 판정
FORM_PREFIXES = ("알로라 ", "가라르 ", "히스이 ", "팔데아 ", "이로치 ", "색違い ")

PLURAL_PATTERNS = [
    # 수량어 뒤에 소문자 형용사가 0~4개 끼어 있어도 포켓몬 이름(대문자 시작)까지 잡는다
    r"\b(?:two|three|four|five|several|multiple|many)(?!-)\s+(?:[a-z\-]+\s+){0,4}[A-Z][a-zA-Z'\-]+",
    r"\ba\s+pair\s+of\b",
    r"\btwins?\b",
    r"\bgroup\s+of\s+(?:[a-z\-]+\s+){0,3}[A-Z][a-zA-Z'\-]+",
    r"\b([A-Z][a-zA-Z'\-]+)\s+and\s+another\s+\1\b",
]


def base_species(name: str) -> str:
    n = name.strip()
    for p in FORM_PREFIXES:
        if n.startswith(p):
            return n[len(p):]
    return n


def main() -> int:
    parser = argparse.ArgumentParser(description="storyboard.json 포켓몬 중복 점검")
    parser.add_argument("--storyboard", required=True)
    args = parser.parse_args()

    data = json.loads(Path(args.storyboard).read_text(encoding="utf-8"))
    cast_mode = data.get("cast_mode", "ensemble")
    problems = []

    SOLO_FORBIDDEN_PHRASES = [
        r"\bsurrounded\s+by\b",
        r"\balongside\b",
        r"\bcheering\b",
        r"\bwatching\b",
        r"\bcompanions?\b",
        r"\bother\s+Pokemon\b",
    ]

    for page in data.get("pages", []):
        pid = page.get("page_id")
        names = page.get("pokemons", [])
        if cast_mode == "solo" and len(names) != 1:
            problems.append({
                "page_id": pid,
                "type": "solo_count_violation",
                "detail": f"cast_mode='solo' requires exactly 1 Pokemon, found {len(names)}: {names}",
            })
        counts = Counter(base_species(n) for n in names)
        dups = {k: v for k, v in counts.items() if v > 1}
        if dups:
            problems.append({"page_id": pid, "type": "list_duplicate", "detail": dups})

        prompt = page.get("generation_prompt", "") or ""
        hits = []
        for pat in PLURAL_PATTERNS:
            for m in re.finditer(pat, prompt):
                hits.append(m.group(0))
        if hits:
            problems.append({"page_id": pid, "type": "plural_in_prompt", "detail": sorted(set(hits))})

        if cast_mode == "solo":
            if "NO other Pokemon" not in prompt and "no other Pokemon" not in prompt:
                problems.append({
                    "page_id": pid,
                    "type": "solo_constraint_missing",
                    "detail": "cast_mode='solo' prompt must explicitly include 'NO other Pokemon'",
                })
            solo_hits = []
            for pat in SOLO_FORBIDDEN_PHRASES:
                for m in re.finditer(pat, prompt, flags=re.IGNORECASE):
                    # Allow inside negative phrases like "NO other Pokemon"
                    start = max(0, m.start() - 12)
                    prefix = prompt[start:m.start()].lower()
                    if "no " in prefix or "without " in prefix:
                        continue
                    solo_hits.append(m.group(0))
            if solo_hits:
                problems.append({
                    "page_id": pid,
                    "type": "solo_crowd_phrase",
                    "detail": sorted(set(solo_hits)),
                })

    print(json.dumps({"ok": not problems, "cast_mode": cast_mode, "problems": problems}, ensure_ascii=False, indent=2))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
