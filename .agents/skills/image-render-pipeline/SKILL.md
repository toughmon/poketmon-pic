---
name: image-render-pipeline
description: >-
  스토리보드 프롬프트로 포켓몬 크리스마스 이미지를 생성하고, 실물 사진 인화에 적합한 정확한 해상도·종횡비·300DPI
  무손실 PNG로 후처리하는 스킬. 배경은 화면 끝(100%)까지 선명하게 그리되 포켓몬들만 인화 재단 안전 영역(가장자리 4% 안쪽)에
  배치하도록 생성 단계에서 제어하며, 내장 image-generator 및 추후 외부 API 전환을 지원한다.
---

# Image Render Pipeline

`storyboard.json`에 정의된 각 장면을 렌더링하고, 인화소 입고 기준(정확한 픽셀 규격, 종횡비, 300 DPI 메타데이터, 무손실 PNG)을 충족하도록 후처리한다.

## 핵심 원칙: 정상 풀블리드 배경 + 포켓몬만 인화 안전 영역 내 배치

- **후처리 블러/테두리 패딩 절대 금지**: 인화 영역 바깥을 블러 처리하거나 단색 여백을 덧대는 인위적 패딩을 절대 하지 않는다. 배경(밤하늘, 눈밭, 나무, 건물, 조명)은 이미지 사방 끝(100% 캔버스 경계)까지 정상적이고 선명하게 그려져야 한다.
- **생성 구도로 포켓몬 위치 제어**: 이미지 생성(`image-generator`) 시 배경은 화면 끝까지 넓게 펼쳐지되, **모든 포켓몬 캐릭터(귀 끝, 꼬리 끝, 날개, 머리 장식 포함)만 화면 중앙 안전 영역(상하좌우 가장자리 6~8% 안쪽)에 모여 배치**되도록 프롬프트와 생성 검수로 제어한다.

## 1단계: 이미지 생성 프로바이더 호출

`request_spec.json`의 `provider` 필드를 확인한다 (기본값: `"builtin"`). 프로바이더 변경 시에는 [provider-guide.md](./references/provider-guide.md)를 참조한다.

### 기본 모드 (`provider: "builtin"` — 내장 `image-generator` 서브에이전트)

**호출 템플릿:**
```text
TypeName: "image-generator"
Role: "Page {page_id} Illustrator"
Prompt: |
  Generate a single high-resolution illustration:
  Target Aspect Ratio: {aspect_ratio} ({target_width}x{target_height})
  Art Style Anchor: {style_anchor}
  Scene Description: {generation_prompt}
  Constraints: {negative_constraints}

  CRITICAL COMPOSITION RULE FOR PHOTO PRINTING:
  - The background environment (night sky, snow ground, trees, cabin walls, market roofs) MUST extend normally and sharply all the way to the 4 edges of the frame (100% full-bleed, NO blurred border, NO artificial frame or padding).
  - However, position ALL Pokemon characters (including their ear tips, tails, wings, and hats) comfortably inward within the central 85-90% safe zone so that at least 6-8% of normal crisp background scenery surrounds the outer group on the top, bottom, left, and right edges. No Pokemon may touch or be cut off by the outer 4% photo print trim line.
```

---

## 2단계: 실물 인화 규격 후처리 (`process_image.py` 및 세로형 포켓몬 카드 `render_tcg_card.py`)

일반 가로/세로 화보는 `process_image.py`로 목표 픽셀 해상도와 `300 DPI` 무손실 `PNG`로 변환한다.

```powershell
python C:\project\poketmon-pic\.agents\skills\image-render-pipeline\scripts\process_image.py `
  --input "C:\project\poketmon-pic\_workspace\02_images\raw\page_01_v1.jpg" `
  --output "C:\project\poketmon-pic\_workspace\02_images\processed\page_01_v1.png" `
  --preset 6x4 --dpi 300 --mode cover
```

### 세로형 포켓몬 홀로카드(TCG) 합성 (`render_tcg_card.py`)
포켓몬 카드 컨셉 요청 시에는 텍스트/프레임 없이 생성된 세로형 풀블리드 원화에 [render_tcg_card.py](./scripts/render_tcg_card.py)를 실행하여 가장자리 4% 인화 재단 안전선 안쪽에 **6종 홀로카드 프레임·포일 이펙트(`--holo-type`)**, **11종 실제 그래픽 속성 에너지 아이콘(한글 글자 표기 금지)**, 이름, HP, 기술명, 능력 수치를 300 DPI로 합성한다:

```powershell
python C:\project\poketmon-pic\.agents\skills\image-render-pipeline\scripts\render_tcg_card.py `
  --input "C:\project\poketmon-pic\_workspace\02_images\raw\page_01_v1.jpg" `
  --output "C:\project\poketmon-pic\_workspace\02_images\processed\page_01_v1.png" `
  --holo-type royal-gold-sar --width 1200 --height 1800 --dpi 300
```
지원 홀로카드 종류(`--holo-type`): `royal-gold-sar`(로열 골드 SAR), `rainbow-hyper`(레인보우 하이퍼 HR), `cyber-ex-silver`(플래티넘 실버 테라 ex), `obsidian-gold-ur`(옵시디언 블랙&골드 UR), `crimson-vmax`(크림슨 플레어 VMAX), `vintage-cosmos`(빈티지 코스모스 홀로).
