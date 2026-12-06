#!/usr/bin/env python3
"""
Generate modern, theme-aware (dark & light) animated winter SVGs
for Zach G.'s (@lildobber13) GitHub Profile README.

All animations use pure SVG + CSS @keyframes (no JS, no external fonts,
no foreignObject) so they render smoothly inside GitHub READMEs via <picture>.
"""

from __future__ import annotations

import html
import json
import math
import random
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config.json"
ASSETS_DIR = ROOT / "assets"

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', Helvetica, Arial, sans-serif"
FONT_MONO = "'Cascadia Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg_top": "#060e1a",
        "bg_mid": "#0c1b30",
        "bg_bot": "#132944",
        "card_bg": "#0b1727",
        "card_bg_2": "#102137",
        "glass_fill": "rgba(15, 31, 53, 0.62)",
        "glass_fill_solid": "#0e1f36",
        "glass_stroke": "rgba(186, 230, 253, 0.22)",
        "outer_stroke": "rgba(148, 197, 238, 0.24)",
        "pill_bg": "rgba(56, 189, 248, 0.12)",
        "pill_stroke": "rgba(125, 211, 252, 0.28)",
        "chip_bg": "rgba(255, 255, 255, 0.05)",
        "chip_stroke": "rgba(186, 230, 253, 0.16)",
        "text_primary": "#f1f5f9",
        "text_secondary": "#cbd5e1",
        "text_muted": "#94a3b8",
        "text_accent": "#7dd3fc",
        "snow_color": "#f8fafc",
        "snow_tint": "#bae6fd",
        "hill_back": "#0f243d",
        "hill_mid": "#153252",
        "hill_front": "#1c4066",
        "snow_cap": "rgba(224, 242, 254, 0.26)",
        "tree_color": "#091728",
        "tree_frost": "rgba(186, 230, 253, 0.35)",
        "skyline": "#081424",
        "window_glow": "#fde68a",
        "aurora_1": "#38bdf8",
        "aurora_2": "#2dd4bf",
        "aurora_3": "#818cf8",
        "aurora_opacity": "0.34",
        "star_opacity": "0.85",
        "divider_line": "#7dd3fc",
        "bar_track": "rgba(255, 255, 255, 0.08)",
        "shimmer": "rgba(255, 255, 255, 0.09)",
    },
    "light": {
        "bg_top": "#dceefa",
        "bg_mid": "#ebf5fc",
        "bg_bot": "#f7fbff",
        "card_bg": "#f4f9fe",
        "card_bg_2": "#ffffff",
        "glass_fill": "rgba(255, 255, 255, 0.76)",
        "glass_fill_solid": "#ffffff",
        "glass_stroke": "rgba(14, 116, 144, 0.16)",
        "outer_stroke": "rgba(2, 132, 199, 0.20)",
        "pill_bg": "rgba(2, 132, 199, 0.09)",
        "pill_stroke": "rgba(2, 132, 199, 0.22)",
        "chip_bg": "rgba(255, 255, 255, 0.82)",
        "chip_stroke": "rgba(14, 116, 144, 0.18)",
        "text_primary": "#0f172a",
        "text_secondary": "#334155",
        "text_muted": "#64748b",
        "text_accent": "#0284c7",
        "snow_color": "#ffffff",
        "snow_tint": "#7dd3fc",
        "hill_back": "#c3dff5",
        "hill_mid": "#d6ebfa",
        "hill_front": "#e9f5fe",
        "snow_cap": "rgba(255, 255, 255, 0.92)",
        "tree_color": "#6489a8",
        "tree_frost": "rgba(255, 255, 255, 0.85)",
        "skyline": "#8cb1cf",
        "window_glow": "#f59e0b",
        "aurora_1": "#38bdf8",
        "aurora_2": "#34d399",
        "aurora_3": "#818cf8",
        "aurora_opacity": "0.22",
        "star_opacity": "0.55",
        "divider_line": "#0284c7",
        "bar_track": "rgba(15, 23, 42, 0.08)",
        "shimmer": "rgba(255, 255, 255, 0.55)",
    },
}


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def approx_text_width(text: str, font_size: float, mono: bool = False) -> float:
    factor = 0.61 if mono else 0.54
    return len(text) * font_size * factor


def snow_keyframes_css(height: int) -> str:
    y_end = height + 24
    y25 = round(height * 0.25)
    y50 = round(height * 0.50)
    y75 = round(height * 0.75)
    return f"""
    @keyframes snowA {{
      0%   {{ transform: translate(0px, -18px); opacity: 0; }}
      10%  {{ opacity: 0.92; }}
      25%  {{ transform: translate(11px, {y25}px); }}
      50%  {{ transform: translate(-9px, {y50}px); }}
      75%  {{ transform: translate(13px, {y75}px); opacity: 0.88; }}
      100% {{ transform: translate(-4px, {y_end}px); opacity: 0; }}
    }}
    @keyframes snowB {{
      0%   {{ transform: translate(0px, -18px); opacity: 0; }}
      12%  {{ opacity: 0.72; }}
      30%  {{ transform: translate(-12px, {y25}px); }}
      55%  {{ transform: translate(10px, {y50}px); }}
      80%  {{ transform: translate(-8px, {y75}px); opacity: 0.68; }}
      100% {{ transform: translate(6px, {y_end}px); opacity: 0; }}
    }}
    @keyframes snowC {{
      0%   {{ transform: translate(0px, -14px); opacity: 0; }}
      15%  {{ opacity: 0.48; }}
      50%  {{ transform: translate(7px, {y50}px); }}
      85%  {{ opacity: 0.44; }}
      100% {{ transform: translate(-6px, {y_end}px); opacity: 0; }}
    }}
    """


def render_snow_particles(
    width: int,
    height: int,
    count: int,
    seed: int,
    theme_name: str,
    include_crystals: bool = False,
) -> str:
    rng = random.Random(seed)
    t = THEMES[theme_name]
    parts: list[str] = []

    for i in range(count):
        x = rng.uniform(14, width - 14)
        layer = i % 3  # 0 = far, 1 = mid, 2 = near
        if layer == 0:
            r = rng.uniform(1.0, 1.7)
            dur = rng.uniform(12.0, 18.0)
            anim = "snowC"
            color = t["snow_tint"]
        elif layer == 1:
            r = rng.uniform(1.6, 2.5)
            dur = rng.uniform(8.5, 13.0)
            anim = "snowB"
            color = t["snow_color"]
        else:
            r = rng.uniform(2.3, 3.6)
            dur = rng.uniform(6.0, 9.5)
            anim = "snowA"
            color = t["snow_color"]

        delay = -rng.uniform(0.0, dur)
        stroke = ' stroke="rgba(14,116,144,0.22)" stroke-width="0.6"' if theme_name == "light" and layer == 2 else ""
        parts.append(
            f'<circle cx="{x:.1f}" cy="0" r="{r:.2f}" fill="{color}"{stroke} '
            f'style="animation: {anim} {dur:.2f}s linear {delay:.2f}s infinite;" />'
        )

    if include_crystals:
        for j in range(6):
            cx = rng.uniform(40, width - 40)
            size = rng.uniform(4.2, 6.2)
            dur = rng.uniform(10.0, 15.0)
            delay = -rng.uniform(0.0, dur)
            col = t["snow_color"] if theme_name == "dark" else "#0284c7"
            op = "0.75" if theme_name == "dark" else "0.35"
            parts.append(
                f'<g style="animation: snowB {dur:.2f}s linear {delay:.2f}s infinite;">'
                f'<g transform="translate({cx:.1f}, 0)" stroke="{col}" stroke-opacity="{op}" stroke-width="1.1" stroke-linecap="round">'
                f'<line x1="0" y1="{-size:.1f}" x2="0" y2="{size:.1f}"/>'
                f'<line x1="{-size * 0.866:.1f}" y1="{-size * 0.5:.1f}" x2="{size * 0.866:.1f}" y2="{size * 0.5:.1f}"/>'
                f'<line x1="{-size * 0.866:.1f}" y1="{size * 0.5:.1f}" x2="{size * 0.866:.1f}" y2="{-size * 0.5:.1f}"/>'
                f"</g></g>"
            )

    return "\n    ".join(parts)


def render_icon(icon_name: str, color: str) -> str:
    icons = {
        "desktop": f"""
          <rect x="3" y="4" width="18" height="12" rx="2.2" fill="none" stroke="{color}" stroke-width="1.8"/>
          <line x1="3" y1="8.2" x2="21" y2="8.2" stroke="{color}" stroke-width="1.4" opacity="0.7"/>
          <circle cx="6" cy="6.1" r="0.8" fill="{color}"/>
          <circle cx="8.6" cy="6.1" r="0.8" fill="{color}"/>
          <path d="M8.5 20h7M12 16v4" stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>
        """,
        "linkedin": f"""
          <rect x="3.5" y="3.5" width="17" height="17" rx="3.2" fill="none" stroke="{color}" stroke-width="1.8"/>
          <circle cx="8.2" cy="8.2" r="1.2" fill="{color}"/>
          <path d="M8.2 11.2v5.4M12 16.6v-5.4m0 1.6c.6-1.1 1.7-1.7 2.8-1.7 1.6 0 2.5 1 2.5 2.9v2.6" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
        """,
        "instagram": f"""
          <rect x="3.5" y="3.5" width="17" height="17" rx="4.5" fill="none" stroke="{color}" stroke-width="1.8"/>
          <circle cx="12" cy="12" r="3.8" fill="none" stroke="{color}" stroke-width="1.8"/>
          <circle cx="17" cy="7" r="1.1" fill="{color}"/>
        """,
        "code": f"""
          <path d="M8.5 7.5L4 12l4.5 4.5M15.5 7.5L20 12l-4.5 4.5M13.5 5.5l-3 13" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
        """,
        "spark": f"""
          <path d="M12 3l1.9 5.6L19.5 10.5l-5.6 1.9L12 18l-1.9-5.6-5.6-1.9 5.6-1.9L12 3z" fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>
          <path d="M18.5 16.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8.8-2.2z" fill="{color}" opacity="0.85"/>
        """,
        "compass": f"""
          <circle cx="12" cy="12" r="8.5" fill="none" stroke="{color}" stroke-width="1.8"/>
          <polygon points="15.6,8.4 13.4,13.4 8.4,15.6 10.6,10.6" fill="none" stroke="{color}" stroke-width="1.7" stroke-linejoin="round"/>
          <circle cx="12" cy="12" r="1.1" fill="{color}"/>
        """,
        "bolt": f"""
          <path d="M13.2 3L5.8 13.2h5.4L10.8 21l7.4-10.2h-5.4L13.2 3z" fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>
        """,
        "terminal": f"""
          <rect x="3" y="4.5" width="18" height="15" rx="2.5" fill="none" stroke="{color}" stroke-width="1.8"/>
          <path d="M7.5 10l2.8 2.4-2.8 2.4M12.5 15h4" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
        """,
        "gamepad": f"""
          <path d="M6.8 8.5h10.4a3.8 3.8 0 0 1 3.7 4.4l-.6 3.5a2.6 2.6 0 0 1-4.5 1.2l-1.6-1.8H9.8l-1.6 1.8a2.6 2.6 0 0 1-4.5-1.2l-.6-3.5a3.8 3.8 0 0 1 3.7-4.4z" fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>
          <path d="M8 11.2v3.2M6.4 12.8h3.2" stroke="{color}" stroke-width="1.6" stroke-linecap="round"/>
          <circle cx="15.8" cy="12" r="1" fill="{color}"/>
          <circle cx="17.6" cy="13.7" r="1" fill="{color}"/>
        """,
        "grid": f"""
          <rect x="4" y="4" width="6.5" height="6.5" rx="1.6" fill="none" stroke="{color}" stroke-width="1.8"/>
          <rect x="13.5" y="4" width="6.5" height="6.5" rx="1.6" fill="none" stroke="{color}" stroke-width="1.8"/>
          <rect x="4" y="13.5" width="6.5" height="6.5" rx="1.6" fill="none" stroke="{color}" stroke-width="1.8"/>
          <rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.6" fill="none" stroke="{color}" stroke-width="1.8"/>
        """,
        "note": f"""
          <path d="M6 3.5h8.5L19 8v12.5a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 5 20.5v-15A2 2 0 0 1 6 3.5z" fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>
          <path d="M14 3.5V8.5h5M8.5 12.5h7M8.5 16h5" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
        """,
    }
    return icons.get(icon_name, icons["code"]).strip()


def pine_tree(x: float, base_y: float, scale: float, color: str, frost: str) -> str:
    return (
        f'<g transform="translate({x:.1f}, {base_y:.1f}) scale({scale:.2f})">'
        f'<polygon points="0,-54 -15,-28 -7,-28 -20,-4 -10,-4 -24,20 24,20 10,-4 20,-4 7,-28 15,-28" fill="{color}"/>'
        f'<polyline points="-9,-37 0,-54 9,-37" fill="none" stroke="{frost}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<polyline points="-13,-14 0,-32 13,-14" fill="none" stroke="{frost}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" opacity="0.7"/>'
        f"</g>"
    )


def build_hero(config: dict[str, Any], theme_name: str) -> str:
    w, h = 900, 340
    t = THEMES[theme_name]
    p = config["profile"]

    rng_stars = random.Random(42)
    stars_svg: list[str] = []
    for i in range(28):
        sx = rng_stars.uniform(22, w - 22)
        sy = rng_stars.uniform(16, 130)
        sr = rng_stars.uniform(0.7, 1.5)
        dur = rng_stars.uniform(2.6, 5.4)
        delay = -rng_stars.uniform(0.0, dur)
        col = "#e0f2fe" if theme_name == "dark" else "#38bdf8"
        stars_svg.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.2f}" fill="{col}" '
            f'style="animation: twinkle {dur:.2f}s ease-in-out {delay:.2f}s infinite;" />'
        )

    # Detroit-inspired subtle winter skyline (Renaissance Center cylindrical centerpiece + flanking towers)
    skyline_color = t["skyline"]
    win_color = t["window_glow"]
    win_op = "0.65" if theme_name == "dark" else "0.45"
    skyline_svg = f"""
    <g opacity="{"0.85" if theme_name == "dark" else "0.52"}">
      <rect x="330" y="266" width="18" height="58" rx="1" fill="{skyline_color}"/>
      <rect x="352" y="252" width="22" height="72" rx="1" fill="{skyline_color}"/>
      <rect x="378" y="274" width="16" height="50" rx="1" fill="{skyline_color}"/>
      <!-- Center tower cluster (RenCen inspired) -->
      <rect x="404" y="256" width="15" height="68" rx="3" fill="{skyline_color}"/>
      <rect x="421" y="232" width="26" height="92" rx="5" fill="{skyline_color}"/>
      <rect x="449" y="254" width="15" height="70" rx="3" fill="{skyline_color}"/>
      <rect x="470" y="262" width="24" height="62" rx="1" fill="{skyline_color}"/>
      <polygon points="498,324 498,256 516,244 516,324" fill="{skyline_color}"/>
      <rect x="522" y="268" width="20" height="56" rx="1" fill="{skyline_color}"/>
      <rect x="546" y="278" width="16" height="46" rx="1" fill="{skyline_color}"/>
      <!-- Subtle warm glowing windows -->
      <g fill="{win_color}" opacity="{win_op}">
        <rect x="427" y="242" width="3" height="2.2" rx="0.5"/>
        <rect x="434" y="242" width="3" height="2.2" rx="0.5"/>
        <rect x="427" y="251" width="3" height="2.2" rx="0.5"/>
        <rect x="438" y="258" width="3" height="2.2" rx="0.5"/>
        <rect x="429" y="268" width="4" height="2.2" rx="0.5"/>
        <rect x="409" y="266" width="2.5" height="2" rx="0.4"/>
        <rect x="454" y="264" width="2.5" height="2" rx="0.4"/>
        <rect x="358" y="264" width="3" height="2" rx="0.4"/>
        <rect x="478" y="274" width="3" height="2" rx="0.4"/>
        <rect x="504" y="260" width="3" height="2" rx="0.4"/>
      </g>
    </g>
    """

    trees_svg = "\n    ".join(
        [
            pine_tree(54, 310, 1.05, t["tree_color"], t["tree_frost"]),
            pine_tree(94, 318, 0.78, t["tree_color"], t["tree_frost"]),
            pine_tree(132, 322, 0.62, t["tree_color"], t["tree_frost"]),
            pine_tree(778, 322, 0.64, t["tree_color"], t["tree_frost"]),
            pine_tree(816, 316, 0.85, t["tree_color"], t["tree_frost"]),
            pine_tree(854, 310, 1.08, t["tree_color"], t["tree_frost"]),
        ]
    )

    # Hero tags row inside frosted glass panel
    tag_x = 76.0
    tags_svg: list[str] = []
    for tag in p["hero_tags"]:
        tw = round(approx_text_width(tag, 12.0, mono=True) + 26)
        tags_svg.append(
            f'<g transform="translate({tag_x:.0f}, 205)">'
            f'<rect width="{tw}" height="26" rx="13" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}" stroke-width="1"/>'
            f'<text x="{tw / 2:.1f}" y="17" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" '
            f'fill="{t["text_secondary"]}">{esc(tag)}</text>'
            f"</g>"
        )
        tag_x += tw + 9

    handle_text = f"@{p['handle']}"
    handle_w = round(approx_text_width(handle_text, 14.0, mono=True) + 24)
    name_w = round(approx_text_width(p["name"], 40.0) + 14)

    badge_left_w = round(len(p["badge_left"]) * (10.8 * 0.62 + 0.8) + 42)
    badge_right_w = round(len(p["badge_right"]) * (10.5 * 0.62 + 0.8) + 44)
    badge_right_x = 824 - badge_right_w

    snow_svg = render_snow_particles(w, h, count=54, seed=101, theme_name=theme_name, include_crystals=True)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(p['name'])} (@{esc(p['handle'])}) — Winter GitHub Profile Banner">
  <defs>
    <clipPath id="heroClip">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="20"/>
    </clipPath>
    <clipPath id="glassClip">
      <rect x="44" y="34" width="812" height="218" rx="16"/>
    </clipPath>
    <linearGradient id="skyGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="52%" stop-color="{t['bg_mid']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>
    <linearGradient id="auroraA" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['aurora_1']}" stop-opacity="0"/>
      <stop offset="30%" stop-color="{t['aurora_1']}" stop-opacity="0.9"/>
      <stop offset="65%" stop-color="{t['aurora_2']}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{t['aurora_3']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="auroraB" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['aurora_3']}" stop-opacity="0"/>
      <stop offset="38%" stop-color="{t['aurora_3']}" stop-opacity="0.8"/>
      <stop offset="72%" stop-color="{t['aurora_1']}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{t['aurora_2']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="glassBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['text_accent']}" stop-opacity="0.48"/>
      <stop offset="45%" stop-color="{t['snow_color']}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{t['aurora_3']}" stop-opacity="0.34"/>
    </linearGradient>
    <linearGradient id="shimmerGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['shimmer']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <filter id="auroraBlur" x="-20%" y="-40%" width="140%" height="180%">
      <feGaussianBlur stdDeviation="24"/>
    </filter>
  </defs>
  <style>
    {snow_keyframes_css(h)}
    @keyframes auroraDriftA {{
      0%, 100% {{ transform: translate(0px, 0px) scaleY(1); }}
      50% {{ transform: translate(26px, -8px) scaleY(1.12); }}
    }}
    @keyframes auroraDriftB {{
      0%, 100% {{ transform: translate(0px, 0px) scaleY(1); }}
      50% {{ transform: translate(-28px, 10px) scaleY(0.92); }}
    }}
    @keyframes twinkle {{
      0%, 100% {{ opacity: 0.15; }}
      50% {{ opacity: {t['star_opacity']}; }}
    }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    @keyframes glassSweep {{
      0% {{ transform: translateX(-280px); }}
      38%, 100% {{ transform: translateX(1080px); }}
    }}
  </style>

  <g clip-path="url(#heroClip)">
    <!-- Sky backdrop -->
    <rect width="{w}" height="{h}" fill="url(#skyGrad)"/>

    <!-- Twinkling winter stars -->
    <g>
      {"".join(stars_svg)}
    </g>

    <!-- Animated Aurora Borealis ribbons -->
    <g filter="url(#auroraBlur)" opacity="{t['aurora_opacity']}">
      <path d="M -60 95 Q 190 12, 430 78 T 960 44 L 960 142 Q 690 100, 440 148 T -60 155 Z"
            fill="url(#auroraA)" style="animation: auroraDriftA 11s ease-in-out infinite;"/>
      <path d="M -40 140 Q 250 68, 520 120 T 950 96 L 950 184 Q 680 154, 430 190 T -40 192 Z"
            fill="url(#auroraB)" style="animation: auroraDriftB 14s ease-in-out infinite;"/>
    </g>

    <!-- Distant snowy mountain ridges -->
    <path d="M 0 340 L 0 282 L 130 232 L 245 268 L 365 224 L 495 270 L 635 226 L 765 264 L 900 230 L 900 340 Z"
          fill="{t['hill_back']}"/>
    <path d="M 0 340 L 0 296 Q 210 264, 450 292 T 900 284 L 900 340 Z"
          fill="{t['hill_mid']}"/>

    <!-- Subtle Detroit skyline along horizon -->
    {skyline_svg}

    <!-- Frosted evergreens flanking left & right -->
    {trees_svg}

    <!-- Soft foreground snowdrift -->
    <path d="M 0 340 L 0 318 Q 220 298, 460 318 T 900 312 L 900 340 Z" fill="{t['hill_front']}"/>
    <path d="M 0 318 Q 220 298, 460 318 T 900 312" fill="none" stroke="{t['snow_cap']}" stroke-width="2"/>

    <!-- Frosted Glass Hero Panel -->
    <rect x="44" y="34" width="812" height="218" rx="16" fill="{t['glass_fill']}" stroke="url(#glassBorder)" stroke-width="1.3"/>
    <!-- Animated frost sheen sweep -->
    <g clip-path="url(#glassClip)">
      <polygon points="0,34 150,34 65,252 -85,252" fill="url(#shimmerGrad)" style="animation: glassSweep 9.5s ease-in-out infinite;"/>
    </g>

    <!-- Top status badges inside glass -->
    <g transform="translate(76, 56)">
      <rect width="{badge_left_w}" height="25" rx="12.5" fill="{t['pill_bg']}" stroke="{t['pill_stroke']}" stroke-width="1"/>
      <circle cx="15" cy="12.5" r="4" fill="#38bdf8" style="animation: pulseDot 2.4s ease-in-out infinite;"/>
      <text x="27" y="16.5" font-family="{FONT_MONO}" font-size="10.8" font-weight="600" letter-spacing="0.8" fill="{t['text_accent']}">{esc(p['badge_left'])}</text>
    </g>

    <g transform="translate({badge_right_x}, 56)">
      <rect width="{badge_right_w}" height="25" rx="12.5" fill="{t['chip_bg']}" stroke="{t['chip_stroke']}" stroke-width="1"/>
      <g transform="translate(17, 12.5)" stroke="{t['text_accent']}" stroke-width="1.2" stroke-linecap="round">
        <line x1="0" y1="-5" x2="0" y2="5"/>
        <line x1="-4.3" y1="-2.5" x2="4.3" y2="2.5"/>
        <line x1="-4.3" y1="2.5" x2="4.3" y2="-2.5"/>
      </g>
      <text x="31" y="16.5" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="0.8" fill="{t['text_secondary']}">{esc(p['badge_right'])}</text>
    </g>

    <!-- Name + Handle -->
    <text x="76" y="132" font-family="{FONT_SANS}" font-size="40" font-weight="800" letter-spacing="-0.8" fill="{t['text_primary']}">{esc(p['name'])}</text>
    <g transform="translate({76 + name_w}, 105)">
      <rect width="{handle_w}" height="30" rx="9" fill="{t['pill_bg']}" stroke="{t['pill_stroke']}" stroke-width="1"/>
      <text x="{handle_w / 2:.1f}" y="20" text-anchor="middle" font-family="{FONT_MONO}" font-size="13.5" font-weight="600" fill="{t['text_accent']}">{esc(handle_text)}</text>
    </g>

    <!-- Bio lines -->
    <text x="76" y="164" font-family="{FONT_SANS}" font-size="15.2" font-weight="500" fill="{t['text_secondary']}">{esc(p['bio_line_1'])}</text>
    <text x="76" y="187" font-family="{FONT_SANS}" font-size="14.5" font-weight="400" fill="{t['text_muted']}">{esc(p['bio_line_2'])}</text>

    <!-- Interest / stack micro-chips -->
    {"".join(tags_svg)}

    <!-- Multi-layer parallax falling snow over entire hero -->
    <g>
      {snow_svg}
    </g>
  </g>

  <!-- Crisp outer frosted border -->
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="none" stroke="{t['outer_stroke']}" stroke-width="1.5"/>
</svg>
"""


def build_link_card(link: dict[str, Any], index: int, theme_name: str) -> str:
    w, h = 428, 88
    t = THEMES[theme_name]
    accent = link["accent"]
    snow_svg = render_snow_particles(w, h, count=12, seed=210 + index * 17, theme_name=theme_name)
    icon_svg = render_icon(link["icon"], accent)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(link['title'])} — {esc(link['subtitle'])}">
  <defs>
    <clipPath id="linkClip">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="15"/>
    </clipPath>
    <linearGradient id="linkBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['card_bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg_2']}"/>
    </linearGradient>
    <radialGradient id="linkGlow" cx="12%" cy="18%" r="60%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{"0.24" if theme_name == "dark" else "0.14"}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    {snow_keyframes_css(h)}
  </style>

  <g clip-path="url(#linkClip)">
    <rect width="{w}" height="{h}" fill="url(#linkBg)"/>
    <rect width="{w}" height="{h}" fill="url(#linkGlow)"/>

    <!-- Left icy accent bar -->
    <rect x="0" y="16" width="3.5" height="56" rx="2" fill="{accent}"/>

    <!-- Icon glass tile -->
    <rect x="20" y="20" width="48" height="48" rx="13" fill="{t['chip_bg']}" stroke="{accent}" stroke-opacity="0.35" stroke-width="1.2"/>
    <g transform="translate(32, 32)">
      {icon_svg}
    </g>

    <!-- Title & Subtitle -->
    <text x="82" y="40" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="{t['text_primary']}">{esc(link['title'])}</text>
    <text x="82" y="60" font-family="{FONT_SANS}" font-size="12.5" font-weight="400" fill="{t['text_muted']}">{esc(link['subtitle'])}</text>

    <!-- Subtle top-right external arrow -->
    <path d="M398 24h8v8M406 24l-8.5 8.5" fill="none" stroke="{t['text_muted']}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" opacity="0.8"/>

    <!-- Micro snowfall -->
    <g>
      {snow_svg}
    </g>
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="15" fill="none" stroke="{t['outer_stroke']}" stroke-width="1.3"/>
</svg>
"""


def build_divider(theme_name: str) -> str:
    w, h = 900, 38
    t = THEMES[theme_name]
    snow_svg = render_snow_particles(w, h, count=14, seed=333, theme_name=theme_name)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="presentation">
  <defs>
    <linearGradient id="divLeft" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['divider_line']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t['divider_line']}" stop-opacity="0.45"/>
    </linearGradient>
    <linearGradient id="divRight" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['divider_line']}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t['divider_line']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    {snow_keyframes_css(h)}
    @keyframes flakePulse {{
      0%, 100% {{ opacity: 0.55; }}
      50% {{ opacity: 1; }}
    }}
  </style>

  <line x1="20" y1="19" x2="424" y2="19" stroke="url(#divLeft)" stroke-width="1.2"/>
  <line x1="476" y1="19" x2="880" y2="19" stroke="url(#divRight)" stroke-width="1.2"/>

  <!-- Center crystal snowflake -->
  <g transform="translate(450, 19)" stroke="{t['text_accent']}" stroke-width="1.3" stroke-linecap="round" style="animation: flakePulse 4s ease-in-out infinite;">
    <line x1="0" y1="-9" x2="0" y2="9"/>
    <line x1="-7.8" y1="-4.5" x2="7.8" y2="4.5"/>
    <line x1="-7.8" y1="4.5" x2="7.8" y2="-4.5"/>
    <circle cx="0" cy="0" r="2" fill="{t['text_accent']}"/>
  </g>

  <g>{snow_svg}</g>
</svg>
"""


def build_project_card(proj: dict[str, Any], index: int, theme_name: str) -> str:
    w, h = 428, 146
    t = THEMES[theme_name]
    accent = proj["accent"]
    snow_svg = render_snow_particles(w, h, count=11, seed=400 + index * 29, theme_name=theme_name)
    icon_svg = render_icon(proj["icon"], accent)

    tag_w = round(approx_text_width(proj["tag"], 11.0, mono=True) + 26)
    tag_x = w - 20 - tag_w

    name_size = 16.2 if len(proj["name"]) > 15 else 18
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(proj['name'])} — {esc(proj['tag'])}">
  <defs>
    <clipPath id="projClip">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16"/>
    </clipPath>
    <linearGradient id="projBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['card_bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg_2']}"/>
    </linearGradient>
    <radialGradient id="projGlow" cx="92%" cy="8%" r="60%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{"0.22" if theme_name == "dark" else "0.14"}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="topFrost" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.65"/>
      <stop offset="55%" stop-color="{t['snow_color']}" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    {snow_keyframes_css(h)}
  </style>

  <g clip-path="url(#projClip)">
    <rect width="{w}" height="{h}" fill="url(#projBg)"/>
    <rect width="{w}" height="{h}" fill="url(#projGlow)"/>
    <rect x="0" y="0" width="{w}" height="2.4" fill="url(#topFrost)"/>

    <!-- Icon + Project Name -->
    <rect x="20" y="20" width="38" height="38" rx="10" fill="{t['chip_bg']}" stroke="{accent}" stroke-opacity="0.36" stroke-width="1.1"/>
    <g transform="translate(27, 27)">
      {icon_svg}
    </g>
    <text x="70" y="45" font-family="{FONT_SANS}" font-size="{name_size}" font-weight="700" letter-spacing="-0.2" fill="{t['text_primary']}">{esc(proj['name'])}</text>

    <!-- Language / Category Pill -->
    <g transform="translate({tag_x}, 27)">
      <rect width="{tag_w}" height="24" rx="12" fill="{t['chip_bg']}" stroke="{t['chip_stroke']}" stroke-width="1"/>
      <circle cx="11" cy="12" r="3.5" fill="{accent}"/>
      <text x="20" y="15.8" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t['text_secondary']}">{esc(proj['tag'])}</text>
    </g>

    <!-- Description -->
    <text x="22" y="82" font-family="{FONT_SANS}" font-size="13.2" fill="{t['text_secondary']}">{esc(proj['desc_1'])}</text>
    <text x="22" y="101" font-family="{FONT_SANS}" font-size="13.2" fill="{t['text_muted']}">{esc(proj['desc_2'])}</text>

    <!-- Footer path -->
    <line x1="22" y1="115" x2="{w - 22}" y2="115" stroke="{t['glass_stroke']}" stroke-width="0.9"/>
    <text x="22" y="133" font-family="{FONT_MONO}" font-size="11.2" fill="{t['text_accent']}">{esc(proj['footer'])}</text>
    <text x="{w - 22}" y="133" text-anchor="end" font-family="{FONT_MONO}" font-size="11.2" fill="{t['text_muted']}">Open ↗</text>

    <!-- Subtle falling snow inside card -->
    <g>{snow_svg}</g>
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="16" fill="none" stroke="{t['outer_stroke']}" stroke-width="1.3"/>
</svg>
"""


def build_stack_card(config: dict[str, Any], theme_name: str) -> str:
    w, h = 900, 158
    t = THEMES[theme_name]
    stack = config["stack"]
    snow_svg = render_snow_particles(w, h, count=18, seed=555, theme_name=theme_name)

    def render_row(items: list[dict[str, str]], y: int) -> str:
        x = 28.0
        out: list[str] = []
        for item in items:
            lbl = item["label"]
            col = item["color"]
            pw = round(approx_text_width(lbl, 13.0) + 42)
            out.append(
                f'<g transform="translate({x:.0f}, {y})">'
                f'<rect width="{pw}" height="34" rx="17" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}" stroke-width="1.1"/>'
                f'<circle cx="15" cy="17" r="4.2" fill="{col}"/>'
                f'<text x="27" y="21.5" font-family="{FONT_SANS}" font-size="13" font-weight="600" fill="{t["text_primary"]}">{esc(lbl)}</text>'
                f"</g>"
            )
            x += pw + 12
        return "\n      ".join(out)

    row1 = render_row(stack["row_1"], 58)
    row2 = render_row(stack["row_2"], 104)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Curiosity Stack and Toolbox">
  <defs>
    <clipPath id="stackClip">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18"/>
    </clipPath>
    <linearGradient id="stackBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['card_bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg_2']}"/>
    </linearGradient>
    <radialGradient id="stackGlow" cx="85%" cy="15%" r="55%">
      <stop offset="0%" stop-color="{t['aurora_2']}" stop-opacity="{"0.16" if theme_name == "dark" else "0.12"}"/>
      <stop offset="100%" stop-color="{t['aurora_2']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    {snow_keyframes_css(h)}
  </style>

  <g clip-path="url(#stackClip)">
    <rect width="{w}" height="{h}" fill="url(#stackBg)"/>
    <rect width="{w}" height="{h}" fill="url(#stackGlow)"/>

    <text x="28" y="34" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.4" fill="{t['text_accent']}">CURIOSITY STACK  //  WHAT I BUILD WITH</text>
    <text x="872" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t['text_muted']}">"yeah, I'll figure it out"</text>

    <g>{row1}</g>
    <g>{row2}</g>

    <g>{snow_svg}</g>
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="none" stroke="{t['outer_stroke']}" stroke-width="1.3"/>
</svg>
"""


def build_stats_card(stats: dict[str, Any], theme_name: str) -> str:
    w, h = 900, 174
    t = THEMES[theme_name]
    snow_svg = render_snow_particles(w, h, count=20, seed=777, theme_name=theme_name)

    metrics = [
        ("PUBLIC REPOS", str(stats.get("public_repos", 0)), "#38bdf8"),
        ("TOTAL STARS", str(stats.get("total_stars", 0)), "#fbbf24"),
        ("FOLLOWERS", str(stats.get("followers", 0)), "#34d399"),
    ]

    tiles_svg: list[str] = []
    for idx, (label, val, col) in enumerate(metrics):
        tx = 28 + idx * 142
        tiles_svg.append(
            f'<g transform="translate({tx}, 52)">'
            f'<rect width="128" height="94" rx="14" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}" stroke-width="1.1"/>'
            f'<circle cx="18" cy="22" r="4" fill="{col}"/>'
            f'<text x="29" y="26" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="0.8" fill="{t["text_muted"]}">{esc(label)}</text>'
            f'<text x="18" y="72" font-family="{FONT_SANS}" font-size="34" font-weight="800" fill="{t["text_primary"]}">{esc(val)}</text>'
            f"</g>"
        )

    # Top Languages glass panel on the right
    langs = stats.get("languages", [])[:4]
    total_pct = sum(float(l.get("pct", 0)) for l in langs) or 100.0
    bar_x = 0.0
    bar_total_w = 374.0
    bar_segs: list[str] = []
    legend_items: list[str] = []

    for i, lang in enumerate(langs):
        pct = float(lang.get("pct", 0))
        seg_w = max(8.0, (pct / total_pct) * bar_total_w)
        col = lang.get("color", "#38bdf8")
        bar_segs.append(
            f'<rect x="{bar_x:.1f}" y="0" width="{seg_w:.1f}" height="10" fill="{col}"/>'
        )
        bar_x += seg_w

        col_idx = i % 2
        row_idx = i // 2
        lx = col_idx * 192
        ly = 56 + row_idx * 20
        legend_items.append(
            f'<g transform="translate({lx}, {ly})">'
            f'<circle cx="5" cy="-4" r="4" fill="{col}"/>'
            f'<text x="16" y="0" font-family="{FONT_SANS}" font-size="12.2" font-weight="600" fill="{t["text_primary"]}">{esc(lang["name"])}</text>'
            f'<text x="172" y="0" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" fill="{t["text_muted"]}">{pct:.0f}%</text>'
            f"</g>"
        )

    updated = stats.get("updated_label", "Synced via GitHub Actions")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="GitHub Winter Telemetry">
  <defs>
    <clipPath id="statsClip">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18"/>
    </clipPath>
    <clipPath id="langBarClip">
      <rect x="0" y="0" width="374" height="10" rx="5"/>
    </clipPath>
    <linearGradient id="statsBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['card_bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg_2']}"/>
    </linearGradient>
    <radialGradient id="statsGlow" cx="12%" cy="85%" r="55%">
      <stop offset="0%" stop-color="{t['aurora_1']}" stop-opacity="{"0.16" if theme_name == "dark" else "0.11"}"/>
      <stop offset="100%" stop-color="{t['aurora_1']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    {snow_keyframes_css(h)}
  </style>

  <g clip-path="url(#statsClip)">
    <rect width="{w}" height="{h}" fill="url(#statsBg)"/>
    <rect width="{w}" height="{h}" fill="url(#statsGlow)"/>

    <text x="28" y="34" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.4" fill="{t['text_accent']}">WINTER TELEMETRY  //  GITHUB SNAPSHOT</text>
    <text x="872" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="10.8" fill="{t['text_muted']}">{esc(updated)}</text>

    <!-- Metric Tiles -->
    {"".join(tiles_svg)}

    <!-- Top Languages Card -->
    <g transform="translate(454, 52)">
      <rect width="418" height="94" rx="14" fill="{t['chip_bg']}" stroke="{t['chip_stroke']}" stroke-width="1.1"/>
      <text x="22" y="21" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" letter-spacing="0.9" fill="{t['text_muted']}">TOP LANGUAGES</text>
      <g transform="translate(22, 30)">
        <rect width="374" height="10" rx="5" fill="{t['bar_track']}"/>
        <g clip-path="url(#langBarClip)">
          {"".join(bar_segs)}
        </g>
      </g>
      <g transform="translate(22, 6)">
        {"".join(legend_items)}
      </g>
    </g>

    <g>{snow_svg}</g>
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="none" stroke="{t['outer_stroke']}" stroke-width="1.3"/>
</svg>
"""


def build_footer(config: dict[str, Any], theme_name: str) -> str:
    w, h = 900, 126
    t = THEMES[theme_name]
    p = config["profile"]
    snow_svg = render_snow_particles(w, h, count=26, seed=909, theme_name=theme_name)

    trees = "\n    ".join(
        [
            pine_tree(44, 108, 0.72, t["tree_color"], t["tree_frost"]),
            pine_tree(78, 114, 0.54, t["tree_color"], t["tree_frost"]),
            pine_tree(822, 114, 0.56, t["tree_color"], t["tree_frost"]),
            pine_tree(858, 108, 0.74, t["tree_color"], t["tree_frost"]),
        ]
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Winter Footer">
  <defs>
    <clipPath id="footClip">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18"/>
    </clipPath>
    <linearGradient id="footSky" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>
    <radialGradient id="footAurora" cx="50%" cy="0%" r="75%">
      <stop offset="0%" stop-color="{t['aurora_1']}" stop-opacity="{"0.26" if theme_name == "dark" else "0.18"}"/>
      <stop offset="55%" stop-color="{t['aurora_2']}" stop-opacity="{"0.10" if theme_name == "dark" else "0.08"}"/>
      <stop offset="100%" stop-color="{t['aurora_3']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    {snow_keyframes_css(h)}
  </style>

  <g clip-path="url(#footClip)">
    <rect width="{w}" height="{h}" fill="url(#footSky)"/>
    <rect width="{w}" height="{h}" fill="url(#footAurora)"/>

    <!-- Rolling snowy hills -->
    <path d="M 0 126 L 0 92 Q 210 68, 450 92 T 900 86 L 900 126 Z" fill="{t['hill_mid']}"/>
    {trees}
    <path d="M 0 126 L 0 104 Q 240 88, 460 106 T 900 100 L 900 126 Z" fill="{t['hill_front']}"/>
    <path d="M 0 104 Q 240 88, 460 106 T 900 100" fill="none" stroke="{t['snow_cap']}" stroke-width="1.8"/>

    <!-- Center cozy sign-off -->
    <text x="450" y="50" text-anchor="middle" font-family="{FONT_SANS}" font-size="19" font-weight="700" letter-spacing="-0.2" fill="{t['text_primary']}">{esc(p['footer_title'])}</text>
    <text x="450" y="74" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" fill="{t['text_accent']}">{esc(p['footer_subtitle'])}</text>

    <g>{snow_svg}</g>
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="none" stroke="{t['outer_stroke']}" stroke-width="1.3"/>
</svg>
"""


def generate_all(stats_override: dict[str, Any] | None = None) -> list[Path]:
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    stats = stats_override or config["stats_default"]

    written: list[Path] = []

    def write_svg(filename: str, content: str) -> None:
        out = ASSETS_DIR / filename
        out.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(out)

    for theme in ("dark", "light"):
        write_svg(f"hero-{theme}.svg", build_hero(config, theme))
        write_svg(f"divider-{theme}.svg", build_divider(theme))
        write_svg(f"stack-{theme}.svg", build_stack_card(config, theme))
        write_svg(f"stats-{theme}.svg", build_stats_card(stats, theme))
        write_svg(f"footer-{theme}.svg", build_footer(config, theme))

        for i, link in enumerate(config["links"]):
            write_svg(f"link-{link['id']}-{theme}.svg", build_link_card(link, i, theme))

        for i, proj in enumerate(config["projects"]):
            write_svg(f"proj-{proj['id']}-{theme}.svg", build_project_card(proj, i, theme))

    return written


if __name__ == "__main__":
    files = generate_all()
    print(f"Generated {len(files)} animated winter SVG assets in {ASSETS_DIR}")
