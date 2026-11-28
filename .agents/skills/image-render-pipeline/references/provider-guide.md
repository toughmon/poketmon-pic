# 이미지 생성 프로바이더 전환 가이드 (Provider Guide)

기본 프로바이더(`builtin`)의 화풍 표현력이나 해상도가 기대에 미치지 못해 사용자가 **"외부 API로 바꿔줘"** 또는 **"퀄리티 더 좋은 모델 연결해줘"**라고 요청할 경우, 에이전트 팀이나 오케스트레이터 구조를 뜯어고치지 않고 이 가이드에 따라 렌더러만 교체한다.

---

## 프로바이더 구조 비교

| `provider` 값 | 실행 주체 | 특징 | 필요 환경 변수 |
| :--- | :--- | :--- | :--- |
| `"builtin"` (기본) | Antigravity 내장 `image-generator` 서브에이전트 | 별도 설정 없이 즉시 병렬 생성 가능 | 없음 |
| `"gemini-imagen"` | Python 스크립트 (`google-genai` SDK / REST) | Imagen 최신 모델 고해상도 직접 호출 및 시드/비율 제어 | `GEMINI_API_KEY` |
| `"openai"` | Python 스크립트 (`gpt-image-1`) | 복잡한 다중 포켓몬 구도 및 소품 지시 이행력 우수 | `OPENAI_API_KEY` |
| `"comfyui"` | 로컬 ComfyUI HTTP API (`127.0.0.1:8188`) | 포켓몬 전용 LoRA 및 ControlNet 구도 고정 가능 | 로컬 서버 실행 |

---

## 외부 프로바이더 추가 절차

1. `.agents/skills/image-render-pipeline/scripts/providers/{provider_name}.py` 어댑터 스크립트를 작성한다.
2. 모든 어댑터 스크립트는 동일한 CLI 인터페이스를 수용하도록 통일한다:
   ```powershell
   python providers/{provider_name}.py --prompt "..." --aspect-ratio "3:2" --output ".../raw/page_01_v1.png"
   ```
3. 프로바이더가 목표 비율을 직접 지원하지 않으면 가장 가까운 비율로 생성하고, 이후 `process_image.py` cover 크롭으로 잘릴 띠(예: 3:2 요청 → 4:3 생성 → 위아래 약 11%)를 계산해 프롬프트에 "그 띠에는 배경만 두라"는 구도 지시를 덧붙인다. `gemini_api.py`의 `plan_aspect()` / `crop_composition_hint()`가 이 방식의 기준 구현이다.
4. 이후 단계(`process_image.py`를 통한 300 DPI 인화 규격 후처리 → `visual-qa` 검수 → `build_album.py` 웹앨범 조립)는 코드 수정 없이 100% 동일하게 동작한다.
