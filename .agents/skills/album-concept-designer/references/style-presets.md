# 사진 인화용 6대 이미지 스타일 유형 프리셋 (Photo Print Style Presets)

프롬프트 확인 단계에서 사용자가 선택한 **이미지 스타일 유형**에 맞춰 `storyboard.json`의 `style_anchor`와 모든 페이지 생성 프롬프트 선두에 주입할 표준 프리셋이다.

---

## 1. 공식 홀리데이 3D/2.5D CG 화보 (`holiday-3d-cg`)
입체적인 캐릭터 셰이딩, 반짝이는 꼬마전구 보케(Bokeh), 보송보송한 눈 질감이 살아나는 포켓몬 공식 홀리데이 프로모션 CG 화풍이다. (`ref_01~04, 06` 스타일)
- **Style Anchor**:
  `Vibrant official Pokemon holiday promotional 3D/2.5D CG illustration, smooth tactile character shading with crisp rim lighting, high-definition details, glowing warm golden Christmas string lights and rich festive bokeh contrasting with deep winter night blue tones, soft sparkling snow texture, lively wide-angle ensemble holiday snapshot, sharp focus across all characters.`

## 2. 극장판 페스티브 애니메이션 (`festive-anime`)
선명하고 깔끔한 애니메이션 셀화 외곽선과 밀도 높은 겨울 배경 작화, 따뜻한 창가·가로등 빛 번짐이 어우러지는 극장판 키비주얼 화풍이다. (`ref_05` 스타일)
- **Style Anchor**:
  `High-budget official Pokemon movie festive anime key visual illustration, crisp clean cel-shaded character linework with rich luminous painted winter backgrounds, sparkling falling snow, warm glowing shop windows and Christmas tree lights, vibrant saturated colors, bustling joyful crowd scene, crystal-clear expressive faces.`

## 3. 시그니처 페인팅 아트워크 (`painterly-artwork`)
포켓몬 카드(TCG 스페셜 아트 레어) 일러스트처럼 풍부한 과슈·아크릴·오일파스텔 붓터치와 깊이 있는 색채 대비가 돋보이는 예술적 원화 화풍이다. 무광(매트) 인화지에 특히 잘 어울린다.
- **Style Anchor**:
  `Masterpiece Pokemon Trading Card Game Special Illustration Rare (SAR) painterly artwork style, rich expressive gouache and acrylic brushstrokes, warm atmospheric holiday lighting, intricate hand-painted background storytelling, lush color harmony, artistic gallery-grade illustration.`

## 4. 흑백·빈티지 레트로 포토 (`retro-monochrome`)
1950~60년대 클래식 흑백 은염 필름 스냅 사진 및 빈티지 매거진 인쇄 질감으로, 섬세한 명암 대비(Silver Gelatin Contrast)와 은은한 필름 그레인, 포근한 레트로 할리데이 감성을 담는다.
- **Style Anchor**:
  `Nostalgic 1950s vintage monochrome black-and-white silver gelatin holiday photograph and classic retro engraved storybook illustration aesthetic, rich tonal range from velvety charcoal blacks to crisp snowy whites, subtle analog film grain, dramatic warm-feeling fairy light glow highlights, timeless retro Christmas press snapshot.`

## 5. 미니어처 클레이 & 펠트 디오라마 (`clay-diorama`)
정성껏 빚은 클레이 피규어와 양모 펠트 소품으로 꾸민 미니어처 크리스마스 마을 세트를 실제 카메라로 촬영한 듯한 아기자기한 입체 아트워크 화풍이다.
- **Style Anchor**:
  `Handcrafted stop-motion miniature diorama photography, smooth matte polymer clay Pokemon figures with needle-felted wool winter scarves and miniature wooden Christmas village props, warm miniature LED fairy lights, authentic macro studio lighting, charming tactile toy-craft aesthetic.`

## 6. 16비트 픽셀 레트로 (`pixel-retro`)
90년대 황금기 16~32비트 JRPG 도트 아티스트가 장인 정신으로 찍어낸 고밀도 와이드 픽셀 일러스트 화풍으로, 복고풍 인화 카드 제작에 매력적이다.
- **Style Anchor**:
  `intricate high-density 32-bit retro pixel art illustration, crisp clean pixel clusters without blur, vibrant dithering and glowing pixel fairy-light palette, nostalgic classic JRPG winter festival town panorama, lively expressive pixel Pokemon sprites.`

---

## 공통 인화 제약 문구 (Print Negative Constraints)
`Full-bleed edge-to-edge composition filling 100% of the canvas, wide pulled-back framing with a 10% character-free background margin along the top, bottom, left, and right edges so no Pokemon body part, ear tip, tail, wing, or tree star touches the outer 4% photo print trim line, no cut-off or half-cropped Pokemon at the left or right edges, no white border, no frame margin, no text, no watermark, no corner star or diamond icon, no deformed anatomy, no merged hybrid Pokemon.`
