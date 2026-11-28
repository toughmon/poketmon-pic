---
name: christmas-album-builder
description: >-
  검수 통과한 포켓몬 크리스마스 무손실 원본 이미지들을 실물 사진 인화용 폴더(originals/)로 정리하고,
  스토리북 텍스트 없이 원본 사진만 큼직하게 직접 노출하는 인화 전용 웹 갤러리(index.html)를 생성하는 스킬.
---

# Christmas Photo Print Gallery Builder

스토리북(동화책 페이지 넘기기·줄거리 캡션) 형식을 사용하지 않는다. 사진 인화소에 업로드할 **300 DPI 무손실 원본 폴더(`originals/`)**를 정리하고, 브라우저에서 모든 사진 원본을 압축/축소 없이 직관적으로 확인·확대·다운로드할 수 있는 **순수 사진 인화 갤러리(`index.html`)**를 빌드한다.

## 실행 절차

```powershell
python C:\project\poketmon-pic\.agents\skills\christmas-album-builder\scripts\build_album.py `
  --storyboard "C:\project\poketmon-pic\_workspace\01_storyboard\storyboard.json" `
  --qa-report "C:\project\poketmon-pic\_workspace\03_qa\qa_report.json" `
  --output-root "C:\project\poketmon-pic\output"
```

### 기존 앨범 폴더 처리
빌드는 임시 폴더(`output/.{album_slug}.__building/`)에서 끝낸 뒤 최종 위치로 교체한다. 그래서 컷이 빠지거나 슬러그가 바뀌어도 이전 빌드의 PNG가 `originals/`에 남지 않는다.
- **기본(새 앨범)**: `output/{album_slug}/`가 이미 있으면 덮어쓰지 않고 `output/{album_slug}_prev_{YYYYMMDD-HHMMSS}/`로 백업한다. 결과 JSON의 `backup_of_previous_album`에 경로가 찍히면 사용자에게 알린다. 다른 컨셉 앨범이 같은 슬러그를 쓰다 기존 앨범을 잃는 사고를 막기 위해서다.
- **`--replace`(같은 앨범 재빌드)**: 부분 재생성·갤러리 재빌드처럼 같은 앨범을 다시 만들 때만 붙인다. 백업 없이 기존 폴더를 교체한다.
- 새 앨범은 가능하면 기존 `output/` 폴더와 겹치지 않는 `album_slug`를 정한다.

### 공유 안전
`index.html`과 `print_manifest.json`에는 원본의 상대경로(`./originals/...`)만 기록하고 로컬 절대경로는 넣지 않는다. 폴더째 인화소나 지인에게 보내도 PC 경로가 드러나지 않는다.

## 웹 갤러리(`index.html`) 핵심 사양
1. **원본 파일 직접 노출**: `./originals/{NN}_{slug}.png` 무손실 원본을 직접 렌더링한다.
2. **군더더기 없는 포토 시트 레이아웃**: 소설식 캡션이나 책장 넘기기 없이, 열자마자 전체 인화용 사진들을 시원하게 보여주며 **`[1열 크게 보기]` / `[2열 인화 시트 보기]`** 전환을 지원한다.
3. **인화 검수 도구 내장**: **`[인화 재단 안전선(4% Bleed) 표시]`** 토글 및 클릭 시 **1:1 실제 원본 픽셀 확대 라이트박스**, 개별 원본 PNG 즉시 저장 버튼을 제공한다.
