#!/usr/bin/env python3
"""
외부 Gemini / Imagen REST API 이미지 생성 어댑터
- 내장 image-generator 쿼터 소진 시 또는 외부 고품질 API 전환 시 사용
- 추가 패키지 설치 없이 Python 표준 라이브러리만 사용 (환경변수 GEMINI_API_KEY 필요)
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

# Imagen이 직접 지원하는 비율
SUPPORTED_RATIOS = {"1:1": 1.0, "3:4": 3 / 4, "4:3": 4 / 3, "9:16": 9 / 16, "16:9": 16 / 9}


def parse_ratio(value: str) -> float:
    w, h = value.replace("x", ":").split(":")
    return float(w) / float(h)


def plan_aspect(aspect_ratio: str) -> dict:
    """목표 비율에 가장 가까운 API 비율을 고르고, process_image.py cover 크롭으로 잘려 나갈 축과 비율을 계산한다."""
    target = parse_ratio(aspect_ratio)
    api_ratio = min(SUPPORTED_RATIOS, key=lambda k: abs(SUPPORTED_RATIOS[k] - target))
    gen = SUPPORTED_RATIOS[api_ratio]
    if abs(gen - target) < 1e-6:
        return {"api_ratio": api_ratio, "crop_axis": None, "crop_fraction": 0.0}
    if gen < target:
        # 생성본이 목표보다 세로로 길다 → 위아래가 잘린다
        return {"api_ratio": api_ratio, "crop_axis": "vertical", "crop_fraction": round(1 - gen / target, 3)}
    # 생성본이 목표보다 가로로 길다 → 좌우가 잘린다
    return {"api_ratio": api_ratio, "crop_axis": "horizontal", "crop_fraction": round(1 - target / gen, 3)}


def crop_composition_hint(plan: dict) -> str:
    """후처리 크롭으로 잘릴 영역에 캐릭터가 걸리지 않도록 생성 단계에서 여백을 확보시키는 지시문."""
    if not plan["crop_axis"] or plan["crop_fraction"] < 0.02:
        return ""
    # 크롭은 양쪽으로 반씩 나뉘고, 그 안쪽에 인화 재단 4%가 다시 적용된다
    per_side = round(plan["crop_fraction"] / 2 * 100 + 4)
    if plan["crop_axis"] == "vertical":
        return (
            f" Composition note: the top {per_side}% and bottom {per_side}% of this image will be cropped away later. "
            "Fill those bands only with sky, snow, or floor; keep every Pokemon's head, ears, and tail fully inside the middle band."
        )
    return (
        f" Composition note: the left {per_side}% and right {per_side}% of this image will be cropped away later. "
        "Fill those bands only with background scenery; keep every Pokemon fully inside the central band."
    )


def generate_via_gemini_imagen(
    prompt: str,
    aspect_ratio: str,
    output_path: Path,
    model: str = "imagen-3.0-generate-002",
) -> dict:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY 환경 변수가 설정되어 있지 않습니다.")

    # 비지원 비율(3:2, 2:3, 7:5 등)은 가장 가까운 비율로 생성한 뒤 process_image.py가 cover 크롭한다.
    # 크롭으로 잘릴 띠에 캐릭터가 놓이지 않도록 프롬프트에 구도 여백 지시를 덧붙인다.
    plan = plan_aspect(aspect_ratio)
    api_ratio = plan["api_ratio"]
    final_prompt = prompt + crop_composition_hint(plan)

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:predict?key={api_key}"
    payload = {
        "instances": [{"prompt": final_prompt}],
        "parameters": {"sampleCount": 1, "aspectRatio": api_ratio},
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"API HTTP {exc.code} 오류: {detail}") from exc

    predictions = body.get("predictions") or []
    if not predictions or "bytesBase64Encoded" not in predictions[0]:
        raise RuntimeError(f"예상치 못한 API 응답: {body}")

    img_bytes = base64.b64decode(predictions[0]["bytesBase64Encoded"])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(img_bytes)
    return {
        "success": True,
        "path": str(output_path.resolve()),
        "api_ratio": api_ratio,
        "requested_ratio": aspect_ratio,
        "expected_crop_axis": plan["crop_axis"],
        "expected_crop_fraction": plan["crop_fraction"],
        "model": model,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Gemini Imagen 외부 API 어댑터")
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--aspect-ratio", default="3:2")
    parser.add_argument("--output", required=True)
    parser.add_argument("--model", default="imagen-3.0-generate-002")
    args = parser.parse_args()

    try:
        result = generate_via_gemini_imagen(
            prompt=args.prompt,
            aspect_ratio=args.aspect_ratio,
            output_path=Path(args.output),
            model=args.model,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"success": False, "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
