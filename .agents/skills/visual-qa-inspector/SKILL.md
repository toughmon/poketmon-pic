---
name: visual-qa-inspector
description: >-
  생성된 포켓몬 크리스마스 이미지를 멀티모달로 직접 확인하고 포켓몬 외형, 크리스마스 컨셉, 앨범 화풍 통일성,
  실물 사진 인화 재단 안전 여백(Bleed Safety), 픽셀·DPI 규격을 교차 검수하는 QA 스킬.
---

# Visual QA Inspector

생성된 이미지가 실물 사진 인화용 앨범에 수록되기에 충분한 시각적·기술적 품질을 갖췄는지 엄격히 검증한다. 파일 존재 여부만 확인하는 것을 금지하며, 반드시 **시각적 직접 확인(`read_file`)**과 **기술 규격 스크립트 검증(`process_image.py --verify`)**을 병행한다.

## 검수 절차

1. **명세 로드**: `_workspace/01_storyboard/storyboard.json`을 읽어 의도된 `style_anchor`, 등장 포켓몬 목록, 장면 연출, 목표 픽셀 치수를 파악한다.
2. **기술 규격 정량 검증**:
   ```powershell
   python C:\project\poketmon-pic\.agents\skills\image-render-pipeline\scripts\process_image.py `
     --verify --input "C:\project\poketmon-pic\_workspace\02_images\processed\page_01_v1.png" `
     --width 1800 --height 1200 --dpi 300 `
     --source "C:\project\poketmon-pic\_workspace\02_images\raw\page_01_v1.jpg"
   ```
   `warnings`에 업스케일 경고가 있으면 불합격 사유는 아니지만 `issues`에 실효 DPI를 기록한다.
3. **멀티모달 시각 검수**:
   - `read_file` 도구로 모든 `processed/page_{NN}_v{V}.png` 파일을 직접 읽어들인다.
   - 상세 판정 기준표인 [qa-checklist.md](./references/qa-checklist.md)의 5대 항목에 따라 채점한다.
4. **합격/재생성 판정 및 리포트 작성**:
   - 전 항목 통과 시 `passed: true`로 기록하고 `approved_image_path`를 확정한다.
   - 치명 결함 발견 시(현재 버전이 `v2` 이하인 경우) `passed: false`로 기록하고 결함을 교정할 구체적인 영문 `revision_prompt`를 작성한다.

## 출력 스키마 (`_workspace/03_qa/qa_report.json`)

```json
{
  "album_slug": "pokemon-christmas-photo-prints",
  "overall_passed": true,
  "style_consistency_note": "전 5컷 모두 홀리데이 3D/2.5D CG 셰이딩과 황금빛 전구 조명 톤이 일관되게 유지됨.",
  "pages": [
    {
      "page_id": 1,
      "inspected_version": 1,
      "passed": true,
      "approved_image_path": "C:/project/poketmon-pic/_workspace/02_images/processed/page_01_v1.png",
      "scores": {
        "pokemon_accuracy": 5,
        "christmas_concept": 5,
        "style_consistency": 5,
        "print_bleed_safety": 5,
        "technical_spec": 5
      },
      "issues": [],
      "revision_prompt": null
    }
  ]
}
```
