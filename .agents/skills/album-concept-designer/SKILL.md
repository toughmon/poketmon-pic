---
name: album-concept-designer
description: >-
  실물 사진 인화용 고밀도 포켓몬 크리스마스 스냅 화보(컷당 8~15마리 다양한 포켓몬 군상 배치, 크리스마스 명소 연출,
  홀리데이 3D/2.5D CG 및 고선명 일러스트 화풍, 인화 안전 여백) 프롬프트를 설계하는 스킬.
---

# Album Concept Designer (Photo Print Snapshot Edition)

스토리북(동화책 줄거리·캡션)을 만들지 않는다. 사진관 인화지에 뽑아 앨범에 꽂았을 때 한 장 한 장 보는 재미가 가득한 **고밀도 다중 포켓몬 크리스마스 스냅 화보(`storyboard.json`)**를 설계한다.

## 필수 참조 리소스
1. [style-presets.md](./references/style-presets.md) — 사진 인화용 고선명 화풍(`홀리데이 3D/2.5D 렌더링 화보`, `고밀도 애니메이션 타운 키비주얼` 등)
2. [pokemon-visual-dict.md](./references/pokemon-visual-dict.md) — 1~9세대 포켓몬 외형 시각 묘사 사전
3. [christmas-motifs.md](./references/christmas-motifs.md) — 크리스마스 명소 로케이션 뱅크 및 전경·중경·배경·상공 다중 레이어 배치 공식
4. [tcg-card-guide.md](./references/tcg-card-guide.md) — **세로형 포켓몬 홀로카드(TCG) 제작 시 필수 로드** (11종 실제 그래픽 에너지 아이콘, 6대 홀로카드 종류 프리셋, 상·하단 UI 패널을 고려한 세로 원화 구도 규칙)
5. `./assets/reference_samples/ref_01.jpg` ~ `ref_06.jpg` — 목표 시각 밀도·조명·화풍 레퍼런스 샘플 6종

## 핵심 설계 원리

### 1. 구성 모드 분기: 단독 주역(`solo`) vs 군상 화보(`ensemble`)
- **`cast_mode: "solo"` (단독 주역 모드)**:
  - 특정 포켓몬 N마리(예: "메가진화 포켓몬 10마리")를 각각 주인공으로 그릴 때는 컷당 **단 1마리의 포켓몬만** 배치한다(`len(pokemons) == 1`).
  - 다른 포켓몬을 배경·전경에 끼워 넣지 않는다. 프롬프트에 `SOLO CHARACTER SCENE: Feature ONLY a single {Pokemon} in the entire frame. Strictly NO other Pokemon, NO background creatures, NO companions, NO crowd.`를 반드시 포함한다.
- **`cast_mode: "ensemble"` (고밀도 군상 모드)**:
  - 매 사진마다 **장소와 구도를 완전히 다르게** 설정하고 **8~14마리의 포켓몬**을 공간 레이어별로 분산 배치한다:
    - **전경(Foreground, 3~5마리)**: 카메라 가까이에서 눈사람 만들기, 스케이트, 선물 교환, 모닥불 마시멜로 굽기, 쿠키 먹기 등 핵심 액션 수행
    - **중경 좌/우(Midground Left/Right, 3~5마리)**: 나무 가판대 음료 서빙, 베이커리 구경, 식탁 만찬, 대형 포켓몬(라프라스·잠만보·마기라스·맘모꾸리·눈설왕 등) 중심점 역할
    - **배경/상공(Background/Sky, 2~4마리)**: 트리 꼭대기 별/전구 장식 비행 포켓몬(뮤·지라치·파비코리·플라이곤 등), 언덕 썰매, 지붕/가로등 위 포켓몬

### 2. 한 이미지 안에서 같은 포켓몬 중복 금지 (One Species per Image)
군상 화보는 "얼마나 다양한 포켓몬이 모였는가"가 보는 재미의 핵심이다. 같은 포켓몬이 두세 마리 나오면 캐스팅 수가 늘어도 실제 다양성은 줄고, 생성 모델이 복제된 몸통·겹친 실루엣 같은 아티팩트를 만들 확률도 높아진다. 그래서 다음 규칙을 지킨다.
- **한 장의 `pokemons` 목록에는 같은 종이 한 번만 들어간다.** 목록 길이 = 고유 종 수가 되도록 작성한다.
- **프롬프트에 복수 표현을 쓰지 않는다.** `two Jigglypuff`, `a pair of Wooloo`, `twin`, `several Snover`, `Pikachu and another Pikachu` 같은 수량 표현을 금지하고, 모든 포켓몬을 `a single Jigglypuff`처럼 단수로 한 번만 기술한다.
- **같은 종을 여러 구역에 재등장시키지 않는다.** 전경에 나온 포켓몬을 가판대·언덕·상공에 다시 배치하지 않는다. 자리를 더 채워야 하면 다른 종을 새로 캐스팅한다.
- **진화 계열은 서로 다른 종으로 취급한다.** 마릴과 마릴리, 미뇽과 신뇽처럼 진화 단계가 다르면 한 장에 함께 둘 수 있다. 단, 리전폼(예: 식스테일과 알로라 식스테일)이나 색이 다른 개체는 같은 종으로 보고 하나만 넣는다.
- **포켓몬 모양 소품은 예외로 하되 실물 포켓몬과 헷갈리지 않게 쓴다.** 피카츄 눈사람, 몬스터볼 오너먼트는 허용하지만 `snowman shaped like Pikachu (made of snow, not a real Pokemon)`처럼 소품임을 명시한다.
- **포켓몬이 아닌 일반 동물·사람 군중을 끼워 넣지 않는다.** 순록, 사람 행인 등을 넣으면 생성 모델이 이를 포켓몬과 섞기 쉽다.
- 매 장 프롬프트 말미에 `each Pokemon species appears exactly once in the scene, no duplicated or cloned Pokemon` 구문을 붙인다.
- 서로 다른 사진 사이의 재등장(예: 1번 사진과 3번 사진에 모두 딜리버드)은 허용한다. 다만 컬렉션 전체의 다양성을 위해 가능하면 줄인다.

### 3. 실물 사진 인화 재단 안전 영역 내 포켓몬 배치 (비대형 포켓몬 가장자리 배치 및 잘림 절대 금지)
실물 사진 인화 시 상하좌우 가장자리 4% 영역은 재단기(Trim/Bleed)에 의해 잘려 나간다. 배경(밤하늘, 눈밭, 나무, 가판대 지붕·기둥)은 화면 끝(100%)까지 정상적으로 그리되, **대형 포켓몬이 아닌 모든 일반·중소형 포켓몬(및 눈사람 등 캐릭터성 조형물)은 4% 재단선에 걸치거나 잘리지 않도록 반드시 안쪽 구역에 배치**한다.
- **좌우 가판대(Stall/Booth) 2마리 나란히 배치 금지**: 화면 양옆 가판대는 구조물 자체가 화면 가장자리에 걸친다. 가판대 안에 포켓몬 2마리를 나란히 넣으면(예: 가디안+엘풍, 푸린+삐삐) 바깥쪽 1마리가 무조건 4% 재단선에 잘린다. 따라서 **좌우 가판대 안에는 포켓몬을 최대 1마리만 중앙 방향 안쪽(`at the inner side of the counter closest to the center`)에 배치**하고, 가판대의 바깥쪽 절반(화면 끝 0~10% 구간)에는 선반·머그잔·나무 기둥만 둔다. 추가 포켓몬은 가판대 앞 중앙 마당이나 아이스링크 안쪽에 배치한다.
- **화면 좌우 맨 끝(0~8%, 92~100%) 캐릭터·눈사람 배치 금지**: 화면 맨 왼쪽이나 오른쪽 가장자리에 소형 포켓몬(코고미, 이브이, 에이팜, 눈쓰개 등)이나 눈사람을 세우지 않는다. 화면 양끝 8% 구간에는 잘려도 무방한 배경 환경(전나무, 가판대 나무 벽, 눈밭 바닥)만 배치한다.
- **대형 포켓몬 예외와 비대형 포켓몬 엄격 보호**: 배경/중경에 서 있는 초대형 랜드마크 포켓몬(예: 눈설왕 등)의 외곽 손끝 일부가 측면 경계에 닿는 정도만 예외로 허용하며, **그 외 모든 일반·중소형 포켓몬은 머리·귀 끝·꼬리 끝·날개·발끝까지 전신이 100% 인화 재단 안전선(가장자리 4%) 안쪽에 들어오도록 배치**한다.
- **필수 구도 지시문**: 모든 페이지 `generation_prompt`에 다음 구문을 반드시 포함한다:
  `Full-bleed crisp background extending normally to all four edges, while keeping all non-giant Pokemon (including their ears, tails, and wings) and snowmen strictly inward inside the central 85% print-safe zone. Never place more than one Pokemon side-by-side inside left/right edge stalls; keep the outer 8% left and right edges exclusively for background walls, shelves, pine trees, and snow so no Pokemon is clipped by the 4% photo print trim line.`

### 4. 카메라 앵글 및 액션 안무 다변화 (천편일률적인 좌우 마주 보기 구도 금지)
여러 장의 화보(특히 대결·액션 컨셉)를 기획할 때 모든 컷을 "왼쪽 포켓몬 vs 오른쪽 포켓몬이 옆모습으로 마주 서서 빔을 쏘는 횡스크롤 구도"로 똑같이 설계하는 것을 금지한다. 각 사진마다 아래 5가지 영화적 카메라 앵글과 액션 동작을 서로 다르게 배정한다:
1. **수면/지면 로우앵글 & 수직 급강하 (Low-Angle Vertical Dive vs Rising Surge)**: 아래에서 위를 올려다보는 시점으로, 아래에서 치솟는 포켓몬과 상공에서 대각선 아래로 급강하하며 타격하는 포켓몬의 수직 구도.
2. **등 뒤 오버더숄더 입체 원근 (Over-the-Shoulder Deep Foreshortened Perspective)**: 전경 포켓몬의 등·어깨 너머에서 바라보며, 상대 거대 포켓몬이 카메라 정면을 향해 입체적으로 돌진해 오는 깊이감 있는 구도.
3. **상공 하이앵글 조감도 & 나선 구도 (High-Angle Bird's-Eye Swirling Vortex)**: 높은 하늘에서 비스듬히 내려다보며 대지·파도·에너지가 나선형으로 맞물리고 포켓몬이 아치형으로 도약하는 조감 구도.
4. **초근접 물리 타격 교차 (Close-Quarters Mid-Impact Clash)**: 멀리서 광선만 쏘는 대신 화면 중앙에서 검·발톱·번개 주먹이 실제로 맞부딪쳐 원형 충격파와 스파크가 터지는 역동적인 근접 교차 구도.
5. **와이드 파노라마 전면 난투 (Wide Arena Multi-Layer Showdown)**: 전경과 중경 고저차가 있는 지형 위에서 여러 포켓몬이 입체적으로 맞붙는 구도.

## 저장 전 중복 자체 점검

`storyboard.json`을 저장한 직후 아래 스크립트로 점검한다. `pokemons` 목록 안의 중복과 프롬프트 안의 복수 표현을 함께 잡아낸다. 문제가 나오면 해당 컷의 캐스팅을 다른 종으로 바꾼 뒤 다시 실행한다.

```powershell
python C:\project\poketmon-pic\.agents\skills\album-concept-designer\scripts\check_duplicates.py `
  --storyboard "C:\project\poketmon-pic\_workspace\01_storyboard\storyboard.json"
```

## 출력 스키마 (`_workspace/01_storyboard/storyboard.json`)

스토리북 캡션 없이 아래 구조를 따른다:

```json
{
  "album_title": "포켓몬 크리스마스 윈터 스냅 컬렉션",
  "album_slug": "pokemon-christmas-photo-prints",
  "style_name": "공식 홀리데이 3D/2.5D 고선명 CG 화보",
  "style_anchor": "Vibrant official Pokemon holiday promotional 3D/2.5D CG illustration, smooth clean tactile character shading, crisp ultra-detailed rendering, glowing warm golden Christmas string lights and festive bokeh against deep winter night sky, sparkling snow, lively ensemble panorama.",
  "negative_constraints": "no white borders, no picture frames, no watermarks, no artist signatures, no deformed faces, no merged hybrid Pokemon, keep outermost 4% edge clear of character faces for photo print trimming.",
  "print_spec": {
    "target_width": 1800,
    "target_height": 1200,
    "aspect_ratio": "3:2",
    "print_size_inch": "6x4 in",
    "dpi": 300
  },
  "pages": [
    {
      "page_id": 1,
      "slug": "aurora-ice-rink-market",
      "title": "오로라 아이스링크 크리스마스 마켓",
      "reference_image": "C:/project/poketmon-pic/.agents/skills/album-concept-designer/assets/reference_samples/ref_01.jpg",
      "pokemons": ["라프라스", "피카츄", "루카리오", "고라파덕", "알로라 식스테일", "팬텀", "망나뇽", "가디안", "나몰빼미", "팽도리"],
      "target_width": 1800,
      "target_height": 1200,
      "aspect_ratio": "3:2",
      "generation_prompt": "..."
    }
  ]
}
```
