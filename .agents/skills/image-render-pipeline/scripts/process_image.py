#!/usr/bin/env python3
"""
포켓몬 크리스마스 앨범 — 실물 사진 인화 규격 후처리 및 검증 스크립트
- 배경은 화면 끝(100% Full-bleed)까지 선명하게 유지하는 cover 리사이즈(기본값)
- 인위적인 블러 테두리나 액자 패딩을 절대 추가하지 않음
- 무손실 PNG 포맷 및 300 DPI 인화 메타데이터 기록
- --verify 모드로 생성 결과물의 픽셀 치수·비율·DPI 정합성 검증
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Dict, Tuple

from PIL import Image, ImageOps

# 300 DPI 기준 실물 사진 인화 표준 프리셋 (가로x세로 픽셀)
PRINT_PRESETS: Dict[str, Tuple[int, int]] = {
    "6x4": (1800, 1200),   # 가로형 4x6 인치 인화 (3:2)
    "4x6": (1200, 1800),   # 세로형 4x6 인치 인화 (2:3)
    "3:2": (1800, 1200),
    "2:3": (1200, 1800),
    "7x5": (2100, 1500),   # 가로형 5x7 인치 인화 (7:5)
    "5x7": (1500, 2100),   # 세로형 5x7 인치 인화 (5:7)
    "1:1": (1500, 1500),   # 정방형 5x5 인치 인화 (1:1)
    "5x5": (1500, 1500),
    "4:3": (1600, 1200),   # 가로형 디지털/포토북 (4:3)
    "3:4": (1200, 1600),   # 세로형 포토카드/미니 인화 (3:4)
    "16:9": (1920, 1080),  # 와이드 앨범/월페이퍼 (16:9)
}


def resolve_dimensions(preset: str | None, width: int | None, height: int | None) -> Tuple[int, int]:
    if width and height:
        if width <= 0 or height <= 0:
            raise ValueError("가로(width)와 세로(height)는 양수여야 합니다.")
        return width, height
    if preset:
        key = preset.strip().lower()
        if key not in PRINT_PRESETS:
            supported = ", ".join(PRINT_PRESETS.keys())
            raise ValueError(f"지원하지 않는 프리셋입니다: {preset} (지원 목록: {supported})")
        return PRINT_PRESETS[key]
    raise ValueError("--width/--height 또는 --preset 중 하나를 반드시 지정해야 합니다.")


def simplify_ratio(w: int, h: int) -> str:
    g = math.gcd(w, h)
    return f"{w // g}:{h // g}"


def read_dpi(img: Image.Image) -> Tuple[float, float] | None:
    dpi = img.info.get("dpi")
    if isinstance(dpi, tuple) and len(dpi) == 2:
        return round(float(dpi[0]), 1), round(float(dpi[1]), 1)
    return None


def verify_image(
    input_path: Path,
    target_w: int | None,
    target_h: int | None,
    target_dpi: int,
) -> dict:
    if not input_path.exists():
        return {"valid": False, "error": f"파일이 존재하지 않습니다: {input_path}"}

    try:
        with Image.open(input_path) as img:
            img.verify()
        with Image.open(input_path) as img:
            actual_w, actual_h = img.size
            fmt = img.format
            mode = img.mode
            dpi_info = read_dpi(img)
    except Exception as exc:
        return {"valid": False, "error": f"이미지 손상 또는 읽기 실패: {exc}"}

    checks = {
        "format_is_png": fmt == "PNG",
        "dimensions_match": True if (not target_w or not target_h) else (actual_w == target_w and actual_h == target_h),
        "dpi_match": False,
    }

    if dpi_info is not None:
        checks["dpi_match"] = (
            abs(dpi_info[0] - target_dpi) <= 2.0 and abs(dpi_info[1] - target_dpi) <= 2.0
        )

    all_passed = all(checks.values())
    print_inch = (
        f"{round(actual_w / target_dpi, 2)}x{round(actual_h / target_dpi, 2)} in"
        if target_dpi > 0
        else None
    )

    return {
        "valid": all_passed,
        "path": str(input_path.resolve()),
        "format": fmt,
        "color_mode": mode,
        "actual_width": actual_w,
        "actual_height": actual_h,
        "aspect_ratio": simplify_ratio(actual_w, actual_h),
        "dpi": dpi_info,
        "estimated_print_size": print_inch,
        "file_size_bytes": input_path.stat().st_size,
        "checks": checks,
    }


def process_image(
    input_path: Path,
    output_path: Path,
    target_w: int,
    target_h: int,
    target_dpi: int = 300,
    mode: str = "cover",
) -> dict:
    if not input_path.exists():
        raise FileNotFoundError(f"입력 이미지를 찾을 수 없습니다: {input_path}")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(input_path) as raw_img:
        img = ImageOps.exif_transpose(raw_img)
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")

        src_w, src_h = img.size

        if (src_w, src_h) == (target_w, target_h):
            processed = img.copy()
        elif mode == "cover":
            processed = ImageOps.fit(
                img,
                (target_w, target_h),
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.5),
            )
        else:
            raise ValueError(f"지원하지 않는 리사이즈 모드입니다: {mode} (인화용 이미지는 cover 모드를 사용합니다)")

        processed.save(
            output_path,
            format="PNG",
            dpi=(target_dpi, target_dpi),
            compress_level=6,
        )

    result = verify_image(output_path, target_w, target_h, target_dpi)
    result["source_width"] = src_w
    result["source_height"] = src_h
    result["resize_mode"] = mode
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="실물 사진 인화용 이미지 규격화 및 검증 도구")
    parser.add_argument("--input", required=True, help="입력 원시 이미지 경로 (또는 검증 대상 경로)")
    parser.add_argument("--output", help="출력 PNG 경로 (--verify 단독 실행 시 생략 가능)")
    parser.add_argument("--preset", help="인화 프리셋 (6x4, 4x6, 7x5, 5x7, 1:1, 4:3, 3:4, 16:9)")
    parser.add_argument("--width", type=int, help="목표 가로 픽셀")
    parser.add_argument("--height", type=int, help="목표 세로 픽셀")
    parser.add_argument("--dpi", type=int, default=300, help="목표 인화 DPI (기본값: 300)")
    parser.add_argument(
        "--mode",
        choices=["cover"],
        default="cover",
        help="비율 조정 방식: cover(화면 끝까지 선명한 원본 배경을 유지하는 중앙 리사이즈)",
    )
    parser.add_argument("--verify", action="store_true", help="변환 없이 규격 정합성만 검증")

    args = parser.parse_args()
    input_path = Path(args.input)

    try:
        target_w, target_h = (None, None)
        if args.preset or (args.width and args.height):
            target_w, target_h = resolve_dimensions(args.preset, args.width, args.height)

        if args.verify:
            report = verify_image(input_path, target_w, target_h, args.dpi)
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0 if report.get("valid") else 1

        if not args.output:
            raise ValueError("변환 모드에서는 --output 경로를 지정해야 합니다.")
        if not target_w or not target_h:
            raise ValueError("변환 모드에서는 --preset 또는 --width/--height를 지정해야 합니다.")

        report = process_image(
            input_path=input_path,
            output_path=Path(args.output),
            target_w=target_w,
            target_h=target_h,
            target_dpi=args.dpi,
            mode=args.mode,
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report.get("valid") else 1

    except Exception as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
