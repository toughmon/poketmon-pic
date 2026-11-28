#!/usr/bin/env python3
"""
포켓몬 카드(Pokemon TCG Full-Art / Holographic Print Edition) 300 DPI 인화용 렌더러
1. 11종 실제 포켓몬 카드 속성 에너지 아이콘 (4x 슈퍼샘플링 입체 구체 + 그래픽 심볼 실루엣, 글자 표기 금지)
   - steel(강철), fighting(격투), fire(불꽃), grass(풀), water(물), lightning(번개),
     psychic(초), darkness(악), dragon(드래곤), fairy(페어리), colorless(무색)
2. 6종 홀로카드(Holographic Card) 등급·프레임·포일 이펙트 지원:
   - royal-gold-sar   : 로열 골드 SAR (황금 이중 베젤 + 대각선 프리즘 광선 + 골드 스타 스파클)
   - rainbow-hyper    : 레인보우 하이퍼 HR (무지갯빛 이리데슨트 홀로그램 프레임 + 프리즘 쉬머)
   - cyber-ex-silver  : 플래티넘 실버 테라 ex (은백·시안 크리스탈 샤드 홀로그램 프레임 + 다이아몬드 광택)
   - obsidian-gold-ur : 옵시디언 블랙 & 골드 UR (칠흑 오닉스 다크 프레임 + 24K 골드 엠보싱 포일)
   - crimson-vmax     : 크림슨 플레어 VMAX (진홍·마젠타 다이맥스 글로우 프레임 + 에너지 스파크)
   - vintage-cosmos   : 빈티지 코스모스 홀로 (클래식 옐로우 골드 프레임 + 은하수 원형·십자 코스모스 포일)
3. 실물 사진 인화 규칙 준수:
   - 배경 아트워크는 화면 끝(100% Full-bleed)까지 선명하게 유지 (블러 패딩 없음)
   - 카드 프레임, 이름, HP, 속성 아이콘, 기술명, 능력 수치는 모두 가장자리 4% 인화 재단 안전선 안쪽에 배치
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HOLO_PRESETS = {
    "royal-gold-sar": {
        "label": "로열 골드 SAR",
        "outer_border": (20, 26, 38, 215),
        "primary_frame": (246, 208, 116, 248),
        "secondary_frame": (255, 242, 195, 205),
        "panel_fill": (12, 19, 32, 192),
        "panel_border": (245, 206, 115, 232),
        "badge_fill": (218, 165, 58, 248),
        "badge_text": (18, 15, 10, 255),
        "accent_text": (255, 220, 125, 255),
        "foil_mode": "gold_prism",
    },
    "rainbow-hyper": {
        "label": "레인보우 하이퍼 HR",
        "outer_border": (28, 18, 42, 215),
        "primary_frame": (235, 195, 255, 248),
        "secondary_frame": (145, 245, 235, 225),
        "panel_fill": (18, 14, 34, 190),
        "panel_border": (225, 185, 255, 235),
        "badge_fill": (185, 95, 235, 245),
        "badge_text": (255, 255, 255, 255),
        "accent_text": (255, 210, 250, 255),
        "foil_mode": "rainbow_iridescent",
    },
    "cyber-ex-silver": {
        "label": "플래티넘 실버 테라 ex",
        "outer_border": (12, 24, 38, 220),
        "primary_frame": (215, 232, 248, 250),
        "secondary_frame": (95, 215, 255, 220),
        "panel_fill": (10, 20, 34, 194),
        "panel_border": (175, 225, 252, 235),
        "badge_fill": (52, 158, 218, 248),
        "badge_text": (255, 255, 255, 255),
        "accent_text": (150, 232, 255, 255),
        "foil_mode": "crystal_shard",
    },
    "obsidian-gold-ur": {
        "label": "옵시디언 블랙 & 골드 UR",
        "outer_border": (8, 8, 12, 240),
        "primary_frame": (32, 34, 42, 252),
        "secondary_frame": (242, 195, 85, 245),
        "panel_fill": (10, 10, 14, 212),
        "panel_border": (235, 188, 82, 238),
        "badge_fill": (28, 28, 34, 250),
        "badge_text": (250, 208, 105, 255),
        "accent_text": (252, 212, 108, 255),
        "foil_mode": "obsidian_gold",
    },
    "crimson-vmax": {
        "label": "크림슨 플레어 VMAX",
        "outer_border": (36, 10, 18, 225),
        "primary_frame": (238, 68, 84, 248),
        "secondary_frame": (255, 195, 115, 220),
        "panel_fill": (24, 10, 18, 196),
        "panel_border": (245, 95, 108, 235),
        "badge_fill": (210, 38, 56, 248),
        "badge_text": (255, 255, 255, 255),
        "accent_text": (255, 185, 145, 255),
        "foil_mode": "crimson_flare",
    },
    "vintage-cosmos": {
        "label": "빈티지 코스모스 홀로",
        "outer_border": (45, 34, 12, 220),
        "primary_frame": (242, 204, 74, 252),
        "secondary_frame": (255, 236, 155, 215),
        "panel_fill": (22, 24, 34, 195),
        "panel_border": (238, 198, 72, 235),
        "badge_fill": (232, 184, 48, 248),
        "badge_text": (22, 18, 10, 255),
        "accent_text": (255, 230, 128, 255),
        "foil_mode": "cosmos_dots",
    },
}


def load_korean_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            r"C:\Windows\Fonts\malgunbd.ttf",
            r"C:\Windows\Fonts\NanumGothicBold.ttf",
            r"C:\Windows\Fonts\gulim.ttc",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\malgun.ttf",
            r"C:\Windows\Fonts\NanumGothic.ttf",
            r"C:\Windows\Fonts\gulim.ttc",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def draw_text_with_outline(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    fill: tuple[int, int, int, int],
    outline_fill: tuple[int, int, int, int] = (10, 14, 22, 238),
    outline_px: int = 3,
    anchor: str | None = None,
) -> None:
    x, y = xy
    for dx in range(-outline_px, outline_px + 1):
        for dy in range(-outline_px, outline_px + 1):
            if dx * dx + dy * dy == 0 or dx * dx + dy * dy > outline_px * outline_px + 1:
                continue
            draw.text((x + dx, y + dy), text, font=font, fill=outline_fill, anchor=anchor)
    draw.text((x, y), text, font=font, fill=fill, anchor=anchor)


def make_energy_icon_image(kind: str, radius: int) -> Image.Image:
    """
    4x 슈퍼샘플링으로 실제 포켓몬 카드(TCG) 스타일의 입체 구체 + 속성 그래픽 심볼 아이콘을 생성한다.
    한글/영문 텍스트를 일절 쓰지 않고 순수 벡터 도형으로만 렌더링한다.
    """
    scale = 4
    r = radius * scale
    pad = 4 * scale
    size = (r + pad) * 2
    cx = cy = size // 2

    palettes = {
        "steel": ((196, 210, 224), (102, 118, 136)),
        "fighting": ((228, 116, 46), (138, 54, 16)),
        "fire": ((244, 72, 44), (156, 20, 12)),
        "grass": ((74, 192, 78), (24, 108, 32)),
        "water": ((56, 164, 242), (18, 82, 158)),
        "lightning": ((250, 212, 48), (178, 126, 12)),
        "psychic": ((184, 88, 224), (96, 28, 138)),
        "darkness": ((52, 76, 92), (18, 28, 38)),
        "dragon": ((214, 162, 48), (118, 78, 14)),
        "fairy": ((244, 116, 178), (154, 42, 98)),
        "colorless": ((238, 242, 248), (146, 154, 166)),
    }
    c_light, c_dark = palettes.get(kind, palettes["colorless"])

    # 1. 방사형 3D 구체 그라데이션 생성
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    # 좌상단 하이라이트 중심
    hx, hy = cx - 0.32 * r, cy - 0.32 * r
    hdist = np.clip(np.sqrt((xx - hx) ** 2 + (yy - hy) ** 2) / (1.45 * r), 0.0, 1.0)

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    for c in range(3):
        val = (1.0 - hdist) * min(255, c_light[c] + 35) + hdist * c_dark[c]
        rgba[:, :, c] = np.clip(val, 0, 255).astype(np.uint8)

    # 안티앨리어싱 원형 마스크
    alpha_orb = np.clip((r - dist) * 1.5, 0.0, 1.0) * 255.0
    rgba[:, :, 3] = alpha_orb.astype(np.uint8)

    img = Image.fromarray(rgba, mode="RGBA")
    d = ImageDraw.Draw(img)

    # 메탈릭 외곽 테두리 링 (골드/실버 베젤)
    d.ellipse([cx - r - 2 * scale, cy - r - 2 * scale, cx + r + 2 * scale, cy + r + 2 * scale], outline=(248, 214, 128, 245), width=2 * scale)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(22, 26, 34, 235), width=max(2, int(1.6 * scale)))
    # 상단 글로시 반사광 아크
    d.ellipse(
        [cx - int(0.62 * r), cy - int(0.78 * r), cx + int(0.38 * r), cy - int(0.18 * r)],
        fill=(255, 255, 255, 78),
    )

    sym_color = (250, 252, 255, 248) if kind == "darkness" else (20, 22, 28, 245)

    # 2. 속성별 실제 포켓몬 카드 심볼 벡터 도형 렌더링
    if kind == "steel":
        # 실제 TCG 강철(Metal) 에너지 심볼: 역삼각형 코어 + 3방향 메탈 플레이트와 외곽 아크
        pts_outer = [
            (cx, cy + int(0.68 * r)),
            (cx - int(0.64 * r), cy - int(0.42 * r)),
            (cx + int(0.64 * r), cy - int(0.42 * r)),
        ]
        d.polygon(pts_outer, fill=sym_color)
        # 내부 역삼각형 컷아웃 + 중앙 코어 삼각형
        pts_inner = [
            (cx, cy + int(0.34 * r)),
            (cx - int(0.36 * r), cy - int(0.24 * r)),
            (cx + int(0.36 * r), cy - int(0.24 * r)),
        ]
        d.polygon(pts_inner, fill=(c_light[0], c_light[1], c_light[2], 255))
        pts_core = [
            (cx, cy + int(0.16 * r)),
            (cx - int(0.18 * r), cy - int(0.14 * r)),
            (cx + int(0.18 * r), cy - int(0.14 * r)),
        ]
        d.polygon(pts_core, fill=sym_color)
        # 3개 꼭짓점 기어 노치
        for ang in (-90, 30, 150):
            rad_a = math.radians(ang)
            nx = cx + int(math.cos(rad_a) * 0.62 * r)
            ny = cy - int(math.sin(rad_a) * 0.62 * r)
            nr = int(0.13 * r)
            d.ellipse([nx - nr, ny - nr, nx + nr, ny + nr], fill=sym_color)

    elif kind == "fighting":
        # 실제 TCG 격투(Fighting) 에너지 심볼: 4개 손가락 너클 + 엄지 + 주먹 손등 실루엣
        # 손등/손바닥 베이스
        d.rounded_rectangle(
            [cx - int(0.48 * r), cy - int(0.12 * r), cx + int(0.46 * r), cy + int(0.54 * r)],
            radius=int(0.18 * r),
            fill=sym_color,
        )
        # 위쪽 4개 쥔 손가락 마디(Knuckles)
        knuckle_x = [-0.36, -0.13, 0.10, 0.33]
        knuckle_h = [-0.46, -0.56, -0.52, -0.40]
        for kx, kh in zip(knuckle_x, knuckle_h):
            x0 = cx + int((kx - 0.11) * r)
            x1 = cx + int((kx + 0.11) * r)
            y0 = cy + int(kh * r)
            y1 = cy + int(0.05 * r)
            d.rounded_rectangle([x0, y0, x1, y1], radius=int(0.09 * r), fill=sym_color)
            # 손가락 사이 구분 홈
            d.line([(x0, y0 + int(0.06 * r)), (x0, cy + int(0.02 * r))], fill=(c_light[0], c_light[1], c_light[2], 235), width=max(2, int(0.05 * r)))
        # 가로지르는 엄지손가락 라인 하이라이트
        d.line(
            [(cx - int(0.38 * r), cy + int(0.06 * r)), (cx + int(0.24 * r), cy + int(0.02 * r))],
            fill=(c_light[0], c_light[1], c_light[2], 240),
            width=max(2, int(0.07 * r)),
        )

    elif kind == "fire":
        # 실제 TCG 불꽃(Fire) 에너지 심볼: 3갈래 역동적인 불꽃 실루엣 + 내부 컷아웃
        flame = [
            (cx, cy + int(0.64 * r)),
            (cx - int(0.48 * r), cy + int(0.36 * r)),
            (cx - int(0.58 * r), cy - int(0.08 * r)),
            (cx - int(0.38 * r), cy - int(0.46 * r)),
            (cx - int(0.22 * r), cy - int(0.14 * r)),
            (cx - int(0.02 * r), cy - int(0.68 * r)),
            (cx + int(0.18 * r), cy - int(0.22 * r)),
            (cx + int(0.44 * r), cy - int(0.48 * r)),
            (cx + int(0.58 * r), cy + int(0.02 * r)),
            (cx + int(0.44 * r), cy + int(0.42 * r)),
        ]
        d.polygon(flame, fill=sym_color)
        inner_flame = [
            (cx, cy + int(0.44 * r)),
            (cx - int(0.20 * r), cy + int(0.22 * r)),
            (cx - int(0.02 * r), cy - int(0.12 * r)),
            (cx + int(0.18 * r), cy + int(0.22 * r)),
        ]
        d.polygon(inner_flame, fill=(c_light[0], c_light[1], c_light[2], 255))

    elif kind == "grass":
        # 실제 TCG 풀(Grass) 에너지 심볼: 뾰족한 나뭇잎 + 대각선 잎맥 컷아웃
        leaf = [
            (cx - int(0.52 * r), cy + int(0.52 * r)),
            (cx - int(0.48 * r), cy - int(0.16 * r)),
            (cx - int(0.12 * r), cy - int(0.54 * r)),
            (cx + int(0.56 * r), cy - int(0.56 * r)),
            (cx + int(0.52 * r), cy + int(0.14 * r)),
            (cx + int(0.14 * r), cy + int(0.52 * r)),
        ]
        d.polygon(leaf, fill=sym_color)
        vein_color = (c_light[0], c_light[1], c_light[2], 255)
        d.line([(cx - int(0.54 * r), cy + int(0.54 * r)), (cx + int(0.32 * r), cy - int(0.32 * r))], fill=vein_color, width=max(2, int(0.09 * r)))
        d.line([(cx - int(0.10 * r), cy + int(0.10 * r)), (cx - int(0.32 * r), cy - int(0.14 * r))], fill=vein_color, width=max(2, int(0.07 * r)))
        d.line([(cx + int(0.08 * r), cy - int(0.08 * r)), (cx + int(0.32 * r), cy + int(0.12 * r))], fill=vein_color, width=max(2, int(0.07 * r)))

    elif kind == "water":
        # 물(Water) 에너지 심볼: 클래식 물방울 실루엣 + 초승달 하이라이트
        drop = [
            (cx, cy - int(0.66 * r)),
            (cx + int(0.46 * r), cy + int(0.04 * r)),
            (cx + int(0.48 * r), cy + int(0.32 * r)),
            (cx + int(0.26 * r), cy + int(0.58 * r)),
            (cx, cy + int(0.64 * r)),
            (cx - int(0.26 * r), cy + int(0.58 * r)),
            (cx - int(0.48 * r), cy + int(0.32 * r)),
            (cx - int(0.46 * r), cy + int(0.04 * r)),
        ]
        d.polygon(drop, fill=sym_color)
        d.arc(
            [cx - int(0.30 * r), cy - int(0.10 * r), cx + int(0.30 * r), cy + int(0.46 * r)],
            start=110, end=230,
            fill=(c_light[0], c_light[1], c_light[2], 255),
            width=max(2, int(0.09 * r)),
        )

    elif kind == "lightning":
        # 번개(Lightning) 에너지 심볼: 날카로운 지그재그 번개
        bolt = [
            (cx + int(0.16 * r), cy - int(0.68 * r)),
            (cx - int(0.46 * r), cy + int(0.06 * r)),
            (cx - int(0.04 * r), cy + int(0.06 * r)),
            (cx - int(0.22 * r), cy + int(0.68 * r)),
            (cx + int(0.48 * r), cy - int(0.08 * r)),
            (cx + int(0.06 * r), cy - int(0.08 * r)),
        ]
        d.polygon(bolt, fill=sym_color)

    elif kind == "psychic":
        # 초(Psychic) 에너지 심볼: 신비로운 눈(Eye) + 동공 링
        d.ellipse([cx - int(0.62 * r), cy - int(0.36 * r), cx + int(0.62 * r), cy + int(0.36 * r)], fill=sym_color)
        d.ellipse([cx - int(0.34 * r), cy - int(0.24 * r), cx + int(0.34 * r), cy + int(0.24 * r)], fill=(c_light[0], c_light[1], c_light[2], 255))
        d.ellipse([cx - int(0.18 * r), cy - int(0.18 * r), cx + int(0.18 * r), cy + int(0.18 * r)], fill=sym_color)

    elif kind == "darkness":
        # 악(Darkness) 에너지 심볼: 초승달 이클립스
        d.ellipse([cx - int(0.56 * r), cy - int(0.56 * r), cx + int(0.56 * r), cy + int(0.56 * r)], fill=sym_color)
        d.ellipse([cx - int(0.22 * r), cy - int(0.48 * r), cx + int(0.62 * r), cy + int(0.36 * r)], fill=(c_dark[0], c_dark[1], c_dark[2], 255))

    elif kind == "dragon":
        # 드래곤(Dragon) 에너지 심볼: 날개 달린 드래곤 발톱 문장
        wing = [
            (cx, cy - int(0.64 * r)),
            (cx + int(0.58 * r), cy - int(0.18 * r)),
            (cx + int(0.32 * r), cy + int(0.58 * r)),
            (cx, cy + int(0.24 * r)),
            (cx - int(0.32 * r), cy + int(0.58 * r)),
            (cx - int(0.58 * r), cy - int(0.18 * r)),
        ]
        d.polygon(wing, fill=sym_color)

    elif kind == "fairy":
        # 페어리(Fairy) 에너지 심볼: 나비/요정 날개 다이아몬드
        for sx in (-1, 1):
            w_pts = [
                (cx, cy),
                (cx + sx * int(0.58 * r), cy - int(0.48 * r)),
                (cx + sx * int(0.48 * r), cy + int(0.10 * r)),
                (cx + sx * int(0.36 * r), cy + int(0.52 * r)),
            ]
            d.polygon(w_pts, fill=sym_color)

    else:
        # 실제 TCG 무색(Colorless) 에너지 심볼: 6각 스타버스트(Six-Pointed Starburst)
        pts = []
        for i in range(12):
            ang = math.radians(i * 30 - 90)
            dist_p = 0.64 * r if i % 2 == 0 else 0.24 * r
            pts.append((cx + int(math.cos(ang) * dist_p), cy + int(math.sin(ang) * dist_p)))
        d.polygon(pts, fill=sym_color)
        cr = int(0.12 * r)
        d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(c_light[0], c_light[1], c_light[2], 255))

    final_size = (radius + 4) * 2
    return img.resize((final_size, final_size), resample=Image.Resampling.LANCZOS)


def paste_energy_icon(canvas: Image.Image, cx: int, cy: int, radius: int, kind: str) -> None:
    icon = make_energy_icon_image(kind, radius)
    w, h = icon.size
    canvas.alpha_composite(icon, dest=(cx - w // 2, cy - h // 2))


def apply_holographic_foil_layer(
    overlay: Image.Image,
    fx0: int,
    fy0: int,
    fx1: int,
    fy1: int,
    foil_mode: str,
) -> None:
    """선택된 홀로카드 종류(holo_type)에 맞춰 홀로그램 포일 패턴과 스파클 광택을 렌더링한다."""
    w, h = overlay.size
    foil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(foil)
    rng = np.random.default_rng(889)

    if foil_mode == "rainbow_iridescent":
        # 대각선 무지갯빛 프리즘 홀로 쉬머 밴드
        rainbow_cols = [
            (255, 95, 165, 26),
            (255, 195, 85, 26),
            (110, 245, 185, 26),
            (95, 195, 255, 26),
            (195, 120, 255, 26),
        ]
        for idx, col in enumerate(rainbow_cols):
            offset = -300 + idx * 360
            poly = [
                (offset, fy0),
                (offset + 210, fy0),
                (offset + 210 + 750, fy1),
                (offset + 750, fy1),
            ]
            d.polygon(poly, fill=col)

    elif foil_mode == "crystal_shard":
        # 테라 크리스탈 다이아몬드 샤드 홀로그램 조각
        for _ in range(28):
            sx = int(rng.integers(fx0 + 40, fx1 - 40))
            sy = int(rng.integers(fy0 + 120, fy1 - 120))
            sr = int(rng.integers(24, 68))
            ang = float(rng.uniform(0, math.pi))
            pts = [
                (sx + int(math.cos(ang + k * math.pi / 2) * (sr if k % 2 == 0 else sr * 0.55)),
                 sy + int(math.sin(ang + k * math.pi / 2) * (sr if k % 2 == 0 else sr * 0.55)))
                for k in range(4)
            ]
            d.polygon(pts, fill=(145, 235, 255, 24), outline=(220, 250, 255, 55))

    elif foil_mode == "cosmos_dots":
        # 클래식 구판 코스모스 홀로그램 원형 보케 & 십자 스타버스트
        cols = [(255, 215, 95, 42), (115, 235, 255, 38), (255, 135, 220, 38), (165, 255, 155, 36)]
        for i in range(42):
            cx = int(rng.integers(fx0 + 35, fx1 - 35))
            cy = int(rng.integers(fy0 + 95, fy1 - 95))
            cr = int(rng.integers(10, 34))
            c = cols[i % len(cols)]
            d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=c)

    elif foil_mode in ("gold_prism", "obsidian_gold", "crimson_flare"):
        # 대각선 홀로그램 광선 + 4각 스타 스파클
        beam_col = (255, 225, 135, 22) if foil_mode != "crimson_flare" else (255, 110, 135, 24)
        for offset in (-200, 320, 820):
            d.polygon(
                [(offset, fy0), (offset + 140, fy0), (offset + 760, fy1), (offset + 620, fy1)],
                fill=beam_col,
            )

    # 공통 홀로그램 4각 별빛(4-point Holo Sparkles)
    spark_col = (255, 248, 215, 185) if foil_mode != "cyber-ex-silver" else (210, 248, 255, 195)
    for _ in range(22):
        sx = int(rng.integers(fx0 + 45, fx1 - 45))
        sy = int(rng.integers(fy0 + 230, fy0 + 1020))
        sr = int(rng.integers(9, 20))
        pts = [
            (sx, sy - sr),
            (sx + max(2, sr // 4), sy - max(2, sr // 4)),
            (sx + sr, sy),
            (sx + max(2, sr // 4), sy + max(2, sr // 4)),
            (sx, sy + sr),
            (sx - max(2, sr // 4), sy + max(2, sr // 4)),
            (sx - sr, sy),
            (sx - max(2, sr // 4), sy - max(2, sr // 4)),
        ]
        d.polygon(pts, fill=spark_col)

    overlay.alpha_composite(foil)


DEFAULT_ZAMAZENTA_SPEC = {
    "holo_type": "royal-gold-sar",
    "stage_badge": "전설 · 방패왕",
    "card_name": "자마젠타 ex",
    "sub_title": "ZAMAZENTA · Crowned Shield  |  강철·격투 듀얼 마스터",
    "hp": 330,
    "types": ["steel", "fighting"],
    "stat_bar": "NO.0889 강자포켓몬  ·  키 2.9m / 몸무게 785.0kg   |   능력치  공격 130 · 방어 145 · 특방 145 · 스피드 128",
    "ability": {
        "name": "불굴의 방패  (Dauntless Shield)",
        "desc": "이 포켓몬이 배틀필드에 있는 한, 상대에게 받는 기술 데미지는 「-50」이 되며 특수 상태가 되지 않는다.",
    },
    "moves": [
        {
            "cost": ["steel", "steel", "colorless"],
            "name": "거수탄  (Behemoth Bash)",
            "damage": "240",
            "desc": "강철의 거대한 방패에 황금빛 파동을 둘러 돌격한다. 상대가 VMAX·ex라면 100 데미지를 추가한다.",
        },
        {
            "cost": ["steel", "steel", "fighting", "colorless"],
            "name": "왕자의 철벽진  (Royal Aegis)",
            "damage": "310",
            "highlight": True,
            "desc": "다음 상대의 차례에 이 포켓몬과 아군 전원이 받는 데미지를 「-100」 줄이고 반격 태세에 들어간다.",
        },
    ],
    "weakness": {"type": "fire", "value": "×2"},
    "resistance": {"type": "grass", "value": "-30"},
    "retreat_cost": ["colorless", "colorless", "colorless"],
    "rarity_code": "SAR  0889 / 1025  ★★★",
}


def render_tcg_card(
    input_path: Path,
    output_path: Path,
    card_spec: dict | None = None,
    holo_override: str | None = None,
    target_w: int = 1200,
    target_h: int = 1800,
    target_dpi: int = 300,
) -> dict:
    spec = dict(DEFAULT_ZAMAZENTA_SPEC)
    if card_spec:
        spec.update(card_spec)
    if holo_override:
        spec["holo_type"] = holo_override

    holo_key = spec.get("holo_type", "royal-gold-sar")
    if holo_key not in HOLO_PRESETS:
        raise ValueError(f"지원하지 않는 홀로카드 종류입니다: {holo_key} (지원 목록: {list(HOLO_PRESETS.keys())})")
    theme = HOLO_PRESETS[holo_key]

    with Image.open(input_path) as raw:
        base = ImageOps.exif_transpose(raw).convert("RGBA")
        base = ImageOps.fit(base, (target_w, target_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))

    overlay = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))

    # 4% 인화 재단 안전선(x=48..1152, y=72..1728) 안쪽인 x=68..1132, y=96..1704 에 모든 프레임과 텍스트 배치
    fx0, fy0, fx1, fy1 = 68, 96, target_w - 68, target_h - 96

    # 1. 홀로그램 포일 & 스파클 레이어
    apply_holographic_foil_layer(overlay, fx0, fy0, fx1, fy1, theme["foil_mode"])

    draw = ImageDraw.Draw(overlay)

    # 2. 홀로카드 등급별 이중 메탈릭 베젤 프레임
    draw.rounded_rectangle([fx0 - 6, fy0 - 6, fx1 + 6, fy1 + 6], radius=40, outline=theme["outer_border"], width=12)
    draw.rounded_rectangle([fx0, fy0, fx1, fy1], radius=36, outline=theme["primary_frame"], width=8)
    draw.rounded_rectangle([fx0 + 10, fy0 + 10, fx1 - 10, fy1 - 10], radius=30, outline=theme["secondary_frame"], width=3)

    # 코너 홀로그램 챔퍼 액센트
    for cx_corner, sx in ((fx0 + 18, 1), (fx1 - 18, -1)):
        for cy_corner, sy in ((fy0 + 18, 1), (fy1 - 18, -1)):
            draw.line([(cx_corner, cy_corner), (cx_corner + sx * 36, cy_corner)], fill=theme["secondary_frame"], width=4)
            draw.line([(cx_corner, cy_corner), (cx_corner, cy_corner + sy * 36)], fill=theme["secondary_frame"], width=4)

    # 폰트
    f_stage = load_korean_font(22, bold=True)
    f_name = load_korean_font(54, bold=True)
    f_sub = load_korean_font(20, bold=True)
    f_hp_lbl = load_korean_font(26, bold=True)
    f_hp_val = load_korean_font(56, bold=True)
    f_stat_bar = load_korean_font(20, bold=True)
    f_badge = load_korean_font(22, bold=True)
    f_move_name = load_korean_font(33, bold=True)
    f_move_dmg = load_korean_font(44, bold=True)
    f_desc = load_korean_font(19, bold=True)
    f_footer_lbl = load_korean_font(19, bold=True)
    f_footer_val = load_korean_font(21, bold=True)

    # 3. 상단 헤더 바
    draw.rounded_rectangle(
        [92, 118, 1108, 228],
        radius=22,
        fill=theme["panel_fill"],
        outline=theme["panel_border"],
        width=3,
    )
    draw.rounded_rectangle([112, 134, 248, 170], radius=14, fill=theme["badge_fill"], outline=theme["secondary_frame"], width=2)
    draw.text((180, 152), spec["stage_badge"], font=f_stage, fill=theme["badge_text"], anchor="mm")

    draw_text_with_outline(draw, (266, 158), spec["card_name"], f_name, fill=(255, 252, 242, 255), outline_px=4, anchor="lm")
    draw_text_with_outline(
        draw,
        (116, 203),
        f"{spec['sub_title']}  ·  [{theme['label']}]",
        f_sub,
        fill=(218, 232, 248, 245),
        outline_px=2,
        anchor="lm",
    )

    # 우측 HP + 실제 속성 그래픽 아이콘
    types = spec.get("types", ["steel"])
    icon_start_x = 1062 - (len(types) - 1) * 58
    hp_right_x = icon_start_x - 42
    draw_text_with_outline(draw, (hp_right_x - 115, 174), "HP", f_hp_lbl, fill=theme["accent_text"], outline_px=3, anchor="rm")
    draw_text_with_outline(draw, (hp_right_x, 168), str(spec["hp"]), f_hp_val, fill=(255, 250, 238, 255), outline_px=4, anchor="rm")
    for idx, t_kind in enumerate(types):
        paste_energy_icon(overlay, icon_start_x + idx * 58, 170, 24, t_kind)
    draw = ImageDraw.Draw(overlay)

    # 4. 중단 도감 정보 & 능력 수치 리본 바
    draw.rounded_rectangle(
        [96, 1142, 1104, 1194],
        radius=14,
        fill=theme["panel_fill"],
        outline=theme["panel_border"],
        width=2,
    )
    draw.text((600, 1168), spec["stat_bar"], font=f_stat_bar, fill=(248, 238, 210, 255), anchor="mm")

    # 5. 하단 특성 & 기술 홀로그램 패널
    draw.rounded_rectangle(
        [92, 1208, 1108, 1575],
        radius=22,
        fill=theme["panel_fill"],
        outline=theme["panel_border"],
        width=3,
    )

    ab = spec.get("ability")
    if ab:
        draw.rounded_rectangle([118, 1226, 214, 1264], radius=10, fill=(196, 42, 48, 248), outline=(255, 212, 212, 240), width=2)
        draw.text((166, 1245), "특 성", font=f_badge, fill=(255, 255, 255, 255), anchor="mm")
        draw_text_with_outline(draw, (232, 1245), ab["name"], f_move_name, fill=theme["accent_text"], outline_px=3, anchor="lm")
        draw.text((122, 1286), ab["desc"], font=f_desc, fill=(230, 236, 246, 255), anchor="lm")
        draw.line([(118, 1318), (1082, 1318)], fill=(theme["panel_border"][0], theme["panel_border"][1], theme["panel_border"][2], 115), width=2)

    move_y_positions = [1358, 1474]
    for m_idx, mv in enumerate(spec.get("moves", [])[:2]):
        cy = move_y_positions[m_idx]
        costs = mv.get("cost", ["colorless"])
        for c_idx, c_kind in enumerate(costs):
            paste_energy_icon(overlay, 138 + c_idx * 44, cy, 19, c_kind)
        draw = ImageDraw.Draw(overlay)
        name_x = 138 + len(costs) * 44 + 14
        name_col = (165, 228, 255, 255) if mv.get("highlight") else (255, 255, 255, 255)
        dmg_col = (165, 228, 255, 255) if mv.get("highlight") else theme["accent_text"]
        draw_text_with_outline(draw, (name_x, cy), mv["name"], f_move_name, fill=name_col, outline_px=3, anchor="lm")
        draw_text_with_outline(draw, (1076, cy - 2), str(mv["damage"]), f_move_dmg, fill=dmg_col, outline_px=3, anchor="rm")
        draw.text((122, cy + 44), mv["desc"], font=f_desc, fill=(230, 236, 246, 255), anchor="lm")
        if m_idx == 0:
            draw.line([(118, 1434), (1082, 1434)], fill=(theme["panel_border"][0], theme["panel_border"][1], theme["panel_border"][2], 115), width=2)

    # 6. 최하단 약점·저항력·후퇴(모두 실제 그래픽 아이콘!)·레어도 푸터 바
    draw.rounded_rectangle(
        [92, 1590, 1108, 1678],
        radius=16,
        fill=theme["panel_fill"],
        outline=theme["panel_border"],
        width=2,
    )
    wk = spec.get("weakness", {"type": "fire", "value": "×2"})
    draw.text((122, 1634), "약점", font=f_footer_lbl, fill=theme["accent_text"], anchor="lm")
    paste_energy_icon(overlay, 188, 1634, 16, wk["type"])
    draw = ImageDraw.Draw(overlay)
    draw.text((214, 1634), wk["value"], font=f_footer_val, fill=(255, 255, 255, 255), anchor="lm")

    rs = spec.get("resistance", {"type": "grass", "value": "-30"})
    draw.text((302, 1634), "저항력", font=f_footer_lbl, fill=theme["accent_text"], anchor="lm")
    paste_energy_icon(overlay, 386, 1634, 16, rs["type"])
    draw = ImageDraw.Draw(overlay)
    draw.text((412, 1634), rs["value"], font=f_footer_val, fill=(255, 255, 255, 255), anchor="lm")

    draw.text((502, 1634), "후퇴", font=f_footer_lbl, fill=theme["accent_text"], anchor="lm")
    for r_idx, r_kind in enumerate(spec.get("retreat_cost", ["colorless"])):
        paste_energy_icon(overlay, 568 + r_idx * 36, 1634, 15, r_kind)
    draw = ImageDraw.Draw(overlay)

    draw.text((1082, 1618), "Illus. Pokemon Print Harness", font=f_footer_lbl, fill=(195, 210, 228, 255), anchor="rm")
    draw.text((1082, 1650), spec["rarity_code"], font=f_footer_val, fill=theme["accent_text"], anchor="rm")

    composed = Image.alpha_composite(base, overlay).convert("RGB")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    composed.save(output_path, format="PNG", dpi=(target_dpi, target_dpi), compress_level=6)

    return {
        "valid": True,
        "output": str(output_path.resolve()),
        "holo_type": holo_key,
        "holo_label": theme["label"],
        "width": target_w,
        "height": target_h,
        "dpi": target_dpi,
        "safe_frame_box": [fx0, fy0, fx1, fy1],
        "bleed_4pct_box": [int(target_w * 0.04), int(target_h * 0.04), int(target_w * 0.96), int(target_h * 0.96)],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="포켓몬 홀로카드 300 DPI 인화용 오버레이 합성기")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--spec-json", help="카드 데이터 JSON 파일 경로 (생략 시 자마젠타 ex 기본 스펙)")
    parser.add_argument(
        "--holo-type",
        choices=list(HOLO_PRESETS.keys()),
        help="홀로카드 종류 (royal-gold-sar, rainbow-hyper, cyber-ex-silver, obsidian-gold-ur, crimson-vmax, vintage-cosmos)",
    )
    parser.add_argument("--width", type=int, default=1200)
    parser.add_argument("--height", type=int, default=1800)
    parser.add_argument("--dpi", type=int, default=300)
    args = parser.parse_args()

    spec_data = None
    if args.spec_json:
        spec_data = json.loads(Path(args.spec_json).read_text(encoding="utf-8"))

    res = render_tcg_card(
        input_path=Path(args.input),
        output_path=Path(args.output),
        card_spec=spec_data,
        holo_override=args.holo_type,
        target_w=args.width,
        target_h=args.height,
        target_dpi=args.dpi,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
