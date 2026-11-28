# 하네스: 포켓몬 크리스마스 사진 인화 앨범 제작 (Pokemon Christmas Photo Print Harness)

**목표:** 사용자가 지정한 컨셉을 바탕으로 매 장마다 다양한 포켓몬들이 크리스마스 명소를 가득 채운 **고밀도 사진 인화용 스냅 화보**를 기획하고, 프롬프트 확인 단계에서 **비율(인화 규격)**과 **이미지 스타일 유형**을 입력받아 무손실 원본 세트와 순수 원본 노출 웹 갤러리를 제작한다.

**트리거:** 포켓몬 크리스마스 사진/이미지 생성, 인화용 앨범 제작, 컨셉/사이즈별 화보 생성 요청뿐만 아니라, 특정 사진 수정·재생성, 비율/스타일 변경, 웹 갤러리 재빌드, 이미지 생성 엔진(내장 ↔ 외부 API) 전환 요청 시 반드시 `pokemon-album-orchestrator` 스킬을 활성화하여 처리하라. 단순 질문은 직접 응답 가능하다.

**기본 실행 원칙:**
- **스토리북 형식 배제**: 소수 캐릭터 반복 서사나 줄거리 캡션을 넣지 않고, 각 이미지를 독립된 한 장의 풍성한 **크리스마스 포켓몬 군상 스냅 사진(컷당 8~15마리 다양한 세대 포켓몬 배치)**으로 제작한다.
- **프롬프트 확인 게이트 (비율 & 스타일 유형 입력)**: 이미지 렌더링 실행 직전에 컷별 프롬프트 구성을 브리핑하고, `ask_question`으로 **비율(인화 규격)**과 **이미지 스타일 유형(홀리데이 3D CG, 애니메이션, 페인팅 아트워크, 흑백 레트로, 클레이 디오라마, 픽셀 레트로 등)**을 확인받아 확정된 스타일 앵커와 비율로 생성한다.
- **실물 인화 무손실 보존**: `300 DPI` 무손실 `PNG` 원본을 보존하며 웹 갤러리(`index.html`)에서 썸네일 축소 없이 원본을 직접 노출한다.

**변경 이력:**
| 날짜 | 변경 내용 | 대상 | 사유 |
| :--- | :--- | :--- | :--- |
| 2026-11-27 | 초기 하네스 구축 (Antigravity 네이티브 구조) | 전체 (`AGENTS.md`, `.agents/agents/*`, `.agents/skills/*`) | 내장 `image-generator` 우선 적용 및 실물 인화 대비 원본 노출 웹앨범 사양 반영 |
| 2026-11-28 | 스토리북 방식 폐기 → 고밀도 다중 포켓몬 스냅 화보 및 순수 인화 갤러리로 개편 | 에이전트 정의, `album-concept-designer`, `christmas-album-builder` | 사용자 레퍼런스 이미지 6종 피드백 반영 |
| 2026-11-28 | 프롬프트 확인 단계 신설 및 비율·6대 이미지 스타일 유형 선택 게이트 도입 | `AGENTS.md`, `pokemon-album-orchestrator`, `style-presets.md` | 프롬프트 확인 시 비율과 스타일 유형(애니메이션, 아트워크, 흑백레트로 등)을 입력받도록 워크플로우 개선 |
| 2026-11-28 | 한 이미지 내 동일 포켓몬 중복 금지 규칙 및 자동 점검 스크립트 추가 | `album-concept-designer`(SKILL·사전·`check_duplicates.py`), `qa-checklist.md`, `art-director`, `visual-qa` | 한 장에 같은 포켓몬이 여러 마리 나오지 않도록 해달라는 사용자 요청 |
| 2026-11-28 | 인화 재단 안전 영역(가장자리 4%) 내 포켓몬 배치 구도 규칙 추가 (배경은 100% 정상 풀블리드 유지, 후처리 블러 패딩 금지) | `album-concept-designer`, `image-render-pipeline`, `visual-qa-inspector`, `art-director`, `visual-qa` | 배경은 화면 끝까지 정상적으로 그리고 포켓몬들만 인화 재단선(4%) 안으로 배치되도록 스킬 수정 요청 |
| 2026-11-29 | 세로형 포켓몬 홀로카드(TCG) 6대 홀로 종류 프리셋 및 11종 실제 그래픽 속성 에너지 아이콘 렌더러·스킬 추가 | `render_tcg_card.py`, `tcg-card-guide.md`, `album-concept-designer`, `image-render-pipeline`, `visual-qa-inspector`, 에이전트 3종 | 세로형 포켓몬 카드 제작 시 속성 표시를 실제 그래픽 아이콘으로 하고 홀로카드 종류를 다양화해 달라는 사용자 요청 |
| 2026-11-28 | 업스케일·실효 DPI 경고, `contain` 블러 배경(흰 테두리 제거), 외부 API 비율 크롭 구도 지시 추가 | `process_image.py`, `gemini_api.py`, `image-render-pipeline`(SKILL·`provider-guide.md`), `visual-qa-inspector` | 하네스 검수: "300 DPI 무손실" 표기와 실제 해상도 차이, 크롭 잘림 위험 |
| 2026-11-28 | 갤러리 빌드를 임시 폴더 후 교체 방식으로 변경(잔여 파일 제거), 슬러그 충돌 시 자동 백업·`--replace` 도입, 로컬 절대경로·`caption`/`director_note`/`page_type` 필드 및 스토리북 문구 제거 | `build_album.py`, `christmas-album-builder`, `album-publisher`, `qa-checklist.md`, `visual-qa-inspector` | 하네스 검수: 이전 버전 잔재와 재빌드 동작 문제 |
| 2026-11-28 | 오케스트레이터에 실행 모드, 데이터 흐름, 실행 유형 판별, 에러 핸들링, 테스트 시나리오 추가 | `pokemon-album-orchestrator` | 하네스 검수: 오케스트레이터 구성 누락 |
