#!/usr/bin/env python3
"""
포켓몬 크리스마스 앨범 — 실물 인화용 원본 패키징 및 웹앨범(index.html) 빌드 스크립트
- QA 채택 이미지를 재인코딩 없이 그대로 output/{album_slug}/originals/ 에 번호순 복사
- 원본 파일을 직접 참조하는 반응형 웹앨범(index.html) 생성
- 실물 사진 인화 매니페스트(print_manifest.json) 및 인화 안내서(README.md) 생성
- 임시 폴더에 빌드를 끝낸 뒤 교체하므로 이전 빌드의 잔여 파일이 남지 않는다
- 같은 album_slug 앨범이 이미 있으면 기본적으로 {slug}_prev_{시각}/ 으로 백업 후 교체
  (같은 앨범을 다시 빌드할 때만 --replace 로 백업 없이 교체)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict

from PIL import Image


def safe_slug(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9가-힣_-]+", "-", value.strip()).strip("-")
    return cleaned or "page"


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_approved_images(
    storyboard: dict,
    qa_report_path: Path | None,
    images_dir: Path | None,
) -> Dict[int, Path]:
    mapping: Dict[int, Path] = {}

    if qa_report_path and qa_report_path.exists():
        qa_data = json.loads(qa_report_path.read_text(encoding="utf-8"))
        for item in qa_data.get("pages", []):
            pid = int(item["page_id"])
            img_path = item.get("approved_image_path")
            if img_path and Path(img_path).exists():
                mapping[pid] = Path(img_path)

    if images_dir and images_dir.exists():
        for page in storyboard.get("pages", []):
            pid = int(page["page_id"])
            if pid in mapping:
                continue
            candidates = sorted(images_dir.glob(f"page_{pid:02d}_v*.png"))
            if candidates:
                mapping[pid] = candidates[-1]

    return mapping


def swap_into_place(build_dir: Path, album_dir: Path, replace: bool) -> Path | None:
    """완성된 임시 빌드 폴더를 최종 위치로 옮긴다. 기존 앨범은 백업(기본)하거나 교체(--replace)한다."""
    backup_dir: Path | None = None
    if album_dir.exists():
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        parked = album_dir.with_name(f"{album_dir.name}_prev_{stamp}")
        album_dir.rename(parked)
        if replace:
            shutil.rmtree(parked)
        else:
            backup_dir = parked
    build_dir.rename(album_dir)
    return backup_dir


def build_album(
    storyboard_path: Path,
    qa_report_path: Path | None,
    images_dir: Path | None,
    output_root: Path,
    template_path: Path,
    replace: bool = False,
) -> dict:
    storyboard = json.loads(storyboard_path.read_text(encoding="utf-8"))
    album_slug = safe_slug(storyboard.get("album_slug", "pokemon-christmas-photo-prints"))
    album_dir = output_root / album_slug

    # 임시 폴더에 전부 만든 뒤 마지막에 교체한다. 기존 앨범 폴더를 원본 소스로 참조하는 경우에도
    # 빌드 도중에 소스가 지워지지 않는다.
    build_dir = output_root / f".{album_slug}.__building"
    if build_dir.exists():
        shutil.rmtree(build_dir)
    originals_dir = build_dir / "originals"
    originals_dir.mkdir(parents=True)

    approved_map = resolve_approved_images(storyboard, qa_report_path, images_dir)
    if not approved_map:
        raise RuntimeError("패키징할 승인 이미지 파일을 하나도 찾지 못했습니다.")

    print_spec = storyboard.get("print_spec", {})
    default_dpi = int(print_spec.get("dpi", 300))

    album_pages = []
    missing_pages = []

    for page in storyboard.get("pages", []):
        pid = int(page["page_id"])
        src_path = approved_map.get(pid)
        if not src_path or not src_path.exists():
            missing_pages.append(pid)
            continue

        page_slug = safe_slug(page.get("slug") or page.get("title") or f"photo-{pid:02d}")
        dest_name = f"{pid:02d}_{page_slug}.png"
        dest_path = originals_dir / dest_name

        # 무손실 원본 그대로 복사 (재인코딩 없음)
        shutil.copy2(src_path, dest_path)

        with Image.open(dest_path) as img:
            w, h = img.size
            dpi_tuple = img.info.get("dpi")
            dpi_val = round(float(dpi_tuple[0])) if dpi_tuple else default_dpi

        size_bytes = dest_path.stat().st_size
        album_pages.append(
            {
                "page_id": pid,
                "title": page.get("title", f"사진 {pid}"),
                "pokemons": page.get("pokemons", []),
                "file_name": dest_name,
                # 갤러리·매니페스트를 공유해도 로컬 경로가 드러나지 않도록 상대경로만 기록한다
                "original_rel_path": f"./originals/{dest_name}",
                "width": w,
                "height": h,
                "dpi": dpi_val,
                "file_size_bytes": size_bytes,
                "file_size_mb": round(size_bytes / (1024 * 1024), 2),
                "sha256": sha256_of(dest_path),
            }
        )

    web_payload = {
        "album_title": storyboard.get("album_title", "포켓몬 크리스마스 인화 스냅 컬렉션"),
        "album_subtitle": storyboard.get("album_subtitle", ""),
        "album_slug": album_slug,
        "style_name": storyboard.get("style_name", "공식 홀리데이 3D/2.5D CG 화보"),
        "print_spec": print_spec,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "pages": album_pages,
        "missing_pages": missing_pages,
    }

    # HTML 내 </script> 탈출 안전 처리 후 템플릿 치환
    template_html = template_path.read_text(encoding="utf-8")
    safe_json = json.dumps(web_payload, ensure_ascii=False).replace("</", "<\\/")
    rendered_html = template_html.replace("__ALBUM_DATA_JSON__", safe_json)

    index_path = build_dir / "index.html"
    index_path.write_text(rendered_html, encoding="utf-8")

    manifest_path = build_dir / "print_manifest.json"
    manifest_path.write_text(json.dumps(web_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    readme_lines = [f"# {web_payload['album_title']}", ""]
    if web_payload["album_subtitle"]:
        readme_lines += [f"> {web_payload['album_subtitle']}", ""]
    readme_lines += [
        "## 앨범 및 인화 사양 요약",
        f"- **화풍**: {web_payload['style_name']}",
        f"- **인화 권장 규격**: {print_spec.get('print_size_inch', '지정 비율')} ({print_spec.get('aspect_ratio', '-')})",
        f"- **원본 해상도**: {print_spec.get('target_width')}×{print_spec.get('target_height')} px ({default_dpi} DPI 메타데이터 PNG, 후처리 이후 재압축 없음)",
        f"- **수록 사진 수**: 총 {len(album_pages)}장",
        f"- **웹앨범 열기**: `index.html`을 브라우저에서 열면 리사이즈 없는 원본 화질과 인화 재단 안전선을 바로 확인할 수 있습니다.",
        "",
        "## 실물 사진 인화 팁",
        "1. 사진 인화 사이트 업로드 시 반드시 `originals/` 폴더 안의 원본 `.png` 파일들을 그대로 업로드하세요.",
        "2. 인화지 선택: 홀리데이 3D CG·애니메이션 화풍은 **유광(글로시)**에서 색이 선명하게 살아나고, 페인팅 아트워크·흑백 레트로·클레이 디오라마 화풍은 **무광(매트/러스터)**에서 반사 없이 질감이 잘 보입니다.",
        "3. 인화 주문 옵션에서 **'페이퍼 풀(이미지 비율 유지·여백 없음)'**을 선택하기 전, `index.html` 상단의 **[인화 재단 안전선 표시]** 버튼으로 가장자리 잘림이 없는지 한 번 더 점검하세요.",
        "",
        "## 수록 사진 목록",
    ]
    for p in album_pages:
        readme_lines.append(
            f"- **{p['file_name']}** — *{p['title']}* ({p['width']}×{p['height']}px, {p['dpi']} DPI)"
        )
    if missing_pages:
        readme_lines.extend(
            [
                "",
                "## 미포함 사진 안내",
                f"- 생성 보류 사진 번호: {missing_pages} (해당 번호만 부분 재생성 요청 가능)",
            ]
        )

    readme_path = build_dir / "README.md"
    readme_path.write_text("\n".join(readme_lines) + "\n", encoding="utf-8")

    # 링크 무결성 검증 (교체 전에 임시 폴더에서 확인)
    for p in album_pages:
        rel_target = build_dir / p["original_rel_path"]
        if not rel_target.exists() or rel_target.stat().st_size == 0:
            raise RuntimeError(f"원본 파일 링크 무결성 오류: {rel_target}")

    backup_dir = swap_into_place(build_dir, album_dir, replace)
    originals_dir = album_dir / "originals"
    index_path = album_dir / "index.html"
    manifest_path = album_dir / "print_manifest.json"
    readme_path = album_dir / "README.md"

    return {
        "success": True,
        "backup_of_previous_album": str(backup_dir.resolve()) if backup_dir else None,
        "album_dir": str(album_dir.resolve()),
        "index_html": str(index_path.resolve()),
        "originals_dir": str(originals_dir.resolve()),
        "manifest_path": str(manifest_path.resolve()),
        "readme_path": str(readme_path.resolve()),
        "page_count": len(album_pages),
        "missing_pages": missing_pages,
    }


def main() -> int:
    default_template = Path(__file__).resolve().parent.parent / "assets" / "album-template.html"

    parser = argparse.ArgumentParser(description="포켓몬 크리스마스 실물 인화 원본 패키징 및 웹앨범 빌더")
    parser.add_argument("--storyboard", required=True, help="storyboard.json 경로")
    parser.add_argument("--qa-report", help="qa_report.json 경로")
    parser.add_argument("--images-dir", help="QA 리포트 생략 시 참조할 processed 이미지 폴더")
    parser.add_argument("--output-root", required=True, help="출력 루트 디렉토리 (예: C:/project/poketmon-pic/output)")
    parser.add_argument("--template", default=str(default_template), help="웹앨범 HTML 템플릿 경로")
    parser.add_argument(
        "--replace",
        action="store_true",
        help="같은 앨범을 다시 빌드할 때 기존 output/{album_slug}/ 를 백업 없이 교체 (기본: _prev_{시각} 으로 백업)",
    )

    args = parser.parse_args()
    try:
        result = build_album(
            storyboard_path=Path(args.storyboard),
            qa_report_path=Path(args.qa_report) if args.qa_report else None,
            images_dir=Path(args.images_dir) if args.images_dir else None,
            output_root=Path(args.output_root),
            template_path=Path(args.template),
            replace=args.replace,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"success": False, "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
