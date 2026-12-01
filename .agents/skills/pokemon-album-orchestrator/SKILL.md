---
name: pokemon-album-orchestrator
description: >-
  포켓몬 크리스마스 사진 인화용 이미지 생성 및 웹 갤러리 제작 에이전트 팀을 총괄 조율하는 오케스트레이터 스킬.
  컨셉과 등장 포켓몬을 바탕으로 고밀도 다중 포켓몬 크리스마스 스냅 화보 프롬프트를 기획한 뒤,
  프롬프트 확인 단계에서 비율(인화 규격)과 이미지 스타일 유형(애니메이션, 아트워크, 홀리데이 3D CG, 흑백 레트로 등)을 입력받아
  병렬 생성, 비주얼 QA, 순수 원본 노출 웹 갤러리(HTML) 빌드까지 수행한다.
  후속 작업: 특정 사진만 다시 생성, 재실행, 수정, 비율/스타일 변경, 갤러리 재빌드, 이미지 생성 엔진 변경 시에도 반드시 사용한다.
---

# Pokemon Christmas Photo Print Orchestrator

매 장마다 다양한 세대의 포켓몬들이 크리스마스 명소를 가득 채우는 **실물 사진 인화용 스냅 화보 세트**와 **순수 원본 노출 웹 갤러리(`index.html`)**를 제작하는 오케스트레이터 스킬이다.

## 실행 모드

**순차 파이프라인 + 생성 단계 팬아웃.** 각 단계의 산출물이 다음 단계의 입력이라 순서가 고정되고, 이미지 생성만 컷끼리 서로 독립이라 병렬로 돌린다.

| Phase | 담당 | 실행 방식 |
| :--- | :--- | :--- |
| 0~1 컨텍스트 확인·명세 | 오케스트레이터(메인) | 직접 수행 |
| 2 화보 기획 | `art-director` | 메인이 `.agents/agents/art-director.md` 역할로 수행 |
| 2.5 확인 게이트 | 오케스트레이터(메인) | `ask_question`으로 사용자 입력 |
| 3 생성·규격화 | `image-producer` | 내장 `image-generator` 서브에이전트를 컷별 **병렬** `invoke_subagent` → 메인이 `process_image.py` 실행 |
| 4 비주얼 QA | `visual-qa` | 메인이 `.agents/agents/visual-qa.md` 역할로 수행, 불합격 컷만 Phase 3로 되돌림 |
| 5 갤러리 빌드 | `album-publisher` | 메인이 `build_album.py` 실행 |

> Antigravity 환경에서 커스텀 에이전트 위임이 가능하면 Phase 2·4·5를 해당 에이전트에 위임해도 된다. 이때도 입력·출력은 아래 파일 경로를 그대로 따른다.

## 데이터 흐름 (파일 기반)

| 단계 | 읽는 파일 | 쓰는 파일 |
| :--- | :--- | :--- |
| Phase 1 | 사용자 요청 | `_workspace/00_input/request_spec.json` |
| Phase 2 | `request_spec.json` | `_workspace/01_storyboard/storyboard.json` |
| Phase 2.5 | `storyboard.json` + 사용자 선택 | `request_spec.json`, `storyboard.json` 갱신 |
| Phase 3 | `storyboard.json`, (재생성 시) `qa_report.json`의 `revision_prompt` | `_workspace/02_images/raw/`, `processed/`, `generation_manifest.json` |
| Phase 4 | `storyboard.json`, `processed/*.png`, `generation_manifest.json` | `_workspace/03_qa/qa_report.json` |
| Phase 5 | `storyboard.json`, `qa_report.json` | `output/{album_slug}/` |

## 워크플로우

### Phase 0~1: 컨텍스트 확인 및 초기 명세 수립
- `_workspace/` 존재 여부와 사용자 요청을 보고 실행 유형을 정한다.
  - **초기 실행**: `_workspace/`가 없다 → 전체 Phase 진행.
  - **부분 수정**: `_workspace/`가 있고 특정 사진·비율·스타일·갤러리만 바꿔 달라는 요청 → 해당 Phase부터 해당 컷만 재실행한다 (예: "3번만 다시" → Phase 3~5, 3번 컷만. "갤러리만 다시" → Phase 5만).
  - **새 실행**: `_workspace/`가 있고 새 컨셉이 들어왔다 → 기존 폴더를 `_workspace_prev_{YYYYMMDD-HHMMSS}/`로 옮긴 뒤 초기 실행한다.
- 사용자 요청 컨셉과 컷 수를 바탕으로 `_workspace/00_input/request_spec.json` 초안을 작성한다. 새 실행이면 `album_slug`는 기존 `output/` 하위 폴더와 겹치지 않게 정한다.

### Phase 2: 화보 기획 (`art-director`)
- 사용자 요청의 의도를 판별해 `cast_mode`(`"solo"` 또는 `"ensemble"`)를 정한다.
  - `"solo"`: 컷당 **오직 1마리의 주역 포켓몬만** 등장(다른 포켓몬·엑스트라 절대 금지).
  - `"ensemble"`: 각 사진마다 서로 다른 명소와 8~15마리의 다양한 세대 포켓몬 레이어(전경·중경·배경·상공) 구성을 설계한다.
- 위 명세를 반영해 `_workspace/01_storyboard/storyboard.json` 초안을 작성하고 `check_duplicates.py`로 검증한다.

### Phase 2.5: 프롬프트 확인 및 구성 모드·비율·스타일 유형 입력 게이트 (필수)
이미지 생성 비용과 쿼터를 아끼고 정확한 인화 결과물을 얻기 위해, **렌더링 실행 직전에 반드시 사용자에게 컷별 프롬프트 구성을 확인받으면서 `ask_question` 도구로 다음 세 항목을 입력받는다**:
1. **등장 포켓몬 구성 (`cast_mode`)**:
   - `단독 주역 (solo · 컷당 지정 포켓몬 1마리만 등장, 다른 포켓몬 없음)`
   - `군상 화보 (ensemble · 컷당 8~15마리 다양한 포켓몬 함께 등장)`
2. **비율 / 실물 인화 규격 (`process_image.py` 프리셋 연동)**:
   - `3:2 가로형 (6×4 인치 표준 사진 인화 · 1800×1200px)`
   - `4:3 가로형 (포토북/디지털 액자 · 1600×1200px)`
   - `1:1 정방형 (스퀘어 포토북 · 1500×1500px)`
   - `2:3 세로형 (4×6 인치 세로 인화 · 1200×1800px)`
   - `16:9 와이드 (파노라마 화보 · 1920×1080px)`
3. **이미지 스타일 유형 (`style-presets.md` 6대 프리셋 연동)**:
   - `공식 홀리데이 3D/2.5D CG 화보` (입체 라이팅·선명한 공식 프로모션 렌더링)
   - `극장판 페스티브 애니메이션` (선명한 셀화 라인과 화려한 겨울 야경 작화)
   - `시그니처 페인팅 아트워크` (포켓몬 카드 SAR 일러스트 감성의 풍부한 과슈·회화 원화)
   - `흑백·빈티지 레트로 포토` (클래식 흑백 필름 그레인·판화 명암과 고전 홀리데이 무드)
   - `미니어처 클레이 디오라마` (손으로 빚은 클레이·펠트 인형 세트장 촬영 감성)
   - `16비트 픽셀 레트로` (정교한 도트 그래픽 기반 레트로 아케이드 감성)

사용자의 선택이 완료되면 선택된 **`cast_mode`**, **비율**, **스타일 앵커(`style_anchor`)**를 `request_spec.json` 및 `storyboard.json`의 전 페이지에 즉시 반영한다(`solo`로 변경 시 보조 포켓몬을 모두 제거하고 단독 제약 문구를 주입한 뒤 `check_duplicates.py` 재검증).

### Phase 3: 병렬 이미지 생성 및 300 DPI 규격화
- 확정된 비율과 스타일 프롬프트로 내장 `image-generator` 서브에이전트를 병렬 호출한다 (`provider: "builtin"` 기본, 외부 API 선택 시 `providers/gemini_api.py` 실행).
- 생성 완료 즉시 `process_image.py`를 실행하여 선택된 정확한 픽셀 해상도와 `300 DPI` 무손실 `PNG`로 규격화한다.
- 결과 JSON의 `warnings`(업스케일 배율·실효 DPI)를 `generation_manifest.json`에 남긴다. 경고가 있는 컷은 최종 보고 때 사용자에게 알린다.

### Phase 4: 비주얼 QA 멀티모달 검수 (`visual-qa`)
- 생성 이미지를 직접 읽어 포켓몬 외형, 크리스마스 밀도, 선택한 스타일 통일성, 4% 인화 재단 안전 여백을 검증하고 불합격 컷만 재생성한다(최대 2회).

### Phase 5: 순수 원본 노출 인화 웹 갤러리 빌드 (`build_album.py`)
- `output/{album_slug}/originals/`에 무손실 원본을 정리하고 캡션 없는 인화 시트 갤러리(`index.html`)를 생성하여 보고한다.
- 새 앨범은 옵션 없이 실행한다. 같은 슬러그 폴더가 있으면 `_prev_{시각}`으로 자동 백업된다. 같은 앨범의 부분 재생성·갤러리 재빌드일 때만 `--replace`를 붙인다.
- 최종 보고에는 `index.html` 경로, 수록 컷 수, 누락 컷(`missing_pages`), 백업 경로(`backup_of_previous_album`), 업스케일 경고 컷을 포함한다.

## 에러 핸들링

핵심 원칙: 한 컷이 실패해도 전체를 멈추지 않는다. 1회 재시도 후에도 실패하면 그 컷을 빼고 진행하고, 빠진 컷은 보고서에 명시한다.

| 상황 | 처리 |
| :--- | :--- |
| `image-generator` 일시 오류·빈 결과 | 프롬프트 표현을 다듬어 1회 재시도. 재실패 시 `generation_manifest.json`에 사유를 기록하고 나머지 컷 진행 |
| 내장 생성 쿼터 소진 | 사용자에게 알리고 외부 프로바이더(`gemini_api.py`) 전환 여부를 묻는다. 묻지 않고 자동 전환하지 않는다 (비용 발생) |
| 외부 API 키 누락·HTTP 오류 | 오류 메시지를 그대로 보고하고 해당 컷은 미생성으로 둔다 |
| `process_image.py` 규격 검증 실패 (`valid: false`) | 같은 raw로 1회 재처리. 재실패 시 raw 파일이 손상된 것으로 보고 재생성 대상에 넣는다 |
| QA 불합격 | `revision_prompt`로 재생성 (최대 `v3`). 한도 도달 시 가장 나은 버전을 `approved_image_path`로 채택하고 남은 결함을 보고 |
| `build_album.py` 실패 | 임시 빌드 폴더만 남고 기존 앨범은 그대로 보존된다. 오류 메시지를 보고하고 원인(누락 파일 등)을 고친 뒤 재실행 |
| 사용자가 Phase 2.5에서 프롬프트 수정 요청 | Phase 2로 돌아가 해당 컷만 고친 뒤 다시 게이트를 연다. 게이트 통과 전에는 생성하지 않는다 |

## 테스트 시나리오

### 정상 흐름
1. 요청: "포켓몬 크리스마스 사진 5장 만들어줘"
2. Phase 0: `_workspace/` 없음 → 초기 실행. `album_slug`를 기존 `output/`과 겹치지 않게 정한다.
3. Phase 2: 5컷, 컷마다 서로 다른 명소와 8~15마리 캐스팅의 `storyboard.json`을 만든다.
4. Phase 2.5: 컷별 프롬프트를 브리핑하고 비율 `3:2`, 스타일 `홀리데이 3D CG`를 입력받는다.
5. Phase 3: 5컷 병렬 생성 → `processed/page_0N_v1.png` (1800×1200, 300 DPI).
6. Phase 4: 5컷 전부 합격 → `qa_report.json`.
7. Phase 5: `build_album.py` (옵션 없음) → `output/{slug}/index.html`. 경로, 5장 수록, 업스케일 경고 컷을 보고한다.

### 에러 흐름 A: 일부 컷 생성 실패
1. Phase 3에서 4번 컷이 재시도 후에도 생성 실패 → manifest에 사유를 기록하고 1·2·3·5번 진행.
2. Phase 5 결과의 `missing_pages: [4]`를 보고하고 "4번만 다시 생성" 후속 요청을 안내한다.
3. 후속 요청 시 Phase 0에서 부분 수정으로 판별 → 4번만 Phase 3~5 → `build_album.py --replace`.

### 에러 흐름 B: QA 불합격 반복
1. Phase 4에서 2번 컷이 안전 여백 2점으로 불합격 → `revision_prompt`로 `v2` 생성 → 다시 불합격 → `v3` 생성.
2. `v3`도 결함이 남음 → 재시도 한도 도달. v1~v3 중 가장 나은 버전을 채택하고 남은 결함을 보고서에 적는다.

### 에러 흐름 C: 슬러그 충돌
1. 새 컨셉인데 `album_slug`가 기존 `output/` 폴더와 같음 → `build_album.py`가 기존 폴더를 `{slug}_prev_{시각}`으로 백업한 뒤 빌드한다.
2. 결과의 `backup_of_previous_album` 경로를 사용자에게 알린다.
