#!/usr/bin/env python3
"""Generate cohesive Light & Dark SVG assets for github.com/mammadow.

Matches the editorial engineering design system from Elnur Mammadov's
Portfolio 2026 (warm archival paper + terracotta ink in Light mode;
deep obsidian blueprint + bright terracotta in Dark mode).
"""

from __future__ import annotations

import html
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CARDS_DIR = ASSETS / "cards"
NAV_DIR = ASSETS / "nav"

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "bg_inner": "#11161F",
        "surface": "#151C27",
        "surface_hi": "#1A2230",
        "grid": "#171E29",
        "border": "#252E3D",
        "border_strong": "#354155",
        "rule": "#212836",
        "ink": "#F0F6FC",
        "ink_2": "#B6C0CE",
        "muted": "#7D8796",
        "accent": "#D96230",
        "accent_soft": "#E67E4F",
        "accent_bg": "#261712",
        "accent_border": "#6B3019",
        "ok": "#34B38A",
        "ok_bg": "#102620",
        "ok_border": "#1F5746",
        "glow_op1": "0.15",
        "glow_op2": "0.03",
        "bracket": "#D96230",
        "bracket_dim": "#3A4558",
        "pill_bg": "#151C27",
        "pill_border": "#2C3647",
        "pill_text": "#E6EDF3",
        "pill_primary_bg": "#C85424",
        "pill_primary_border": "#E06D3B",
        "pill_primary_text": "#FFFFFF",
        "led_off": "#2C3544",
    },
    "light": {
        "bg": "#F7F5EF",
        "bg_inner": "#F3F0E7",
        "surface": "#FCFBF7",
        "surface_hi": "#FFFFFF",
        "grid": "#EBE6D9",
        "border": "#D9D4C5",
        "border_strong": "#B8B1A0",
        "rule": "#DED9CA",
        "ink": "#0C0E12",
        "ink_2": "#3A3E48",
        "muted": "#6B6F78",
        "accent": "#B54A1D",
        "accent_soft": "#CF5D2B",
        "accent_bg": "#F6E8E1",
        "accent_border": "#DDA68E",
        "ok": "#0A5A46",
        "ok_bg": "#E4F1EC",
        "ok_border": "#9CC6B8",
        "glow_op1": "0.08",
        "glow_op2": "0.01",
        "bracket": "#0C0E12",
        "bracket_dim": "#ABA494",
        "pill_bg": "#FCFBF7",
        "pill_border": "#CFC9B8",
        "pill_text": "#1D2027",
        "pill_primary_bg": "#B54A1D",
        "pill_primary_border": "#963B14",
        "pill_primary_text": "#FFFFFF",
        "led_off": "#CFC9B8",
    },
}

LANG_COLORS = {
    "Rust": ("#DEA584", "#A84A24"),
    "C": ("#79A8D8", "#2B5B84"),
    "C++": ("#F36895", "#B52B58"),
    "Python": ("#4E94CE", "#295F8E"),
    "PyTorch / ONNX": ("#E67E4F", "#B54A1D"),
}


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def render_hero(mode: str) -> str:
    t = THEMES[mode]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 318" width="880" height="318" role="img" aria-label="Elnur Mammadov — Computer Engineering: AI, Autonomy and Systems">
  <defs>
    <pattern id="grid-{mode}" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t['grid']}" stroke-width="1" />
    </pattern>
    <radialGradient id="glow-{mode}" cx="18%" cy="32%" r="62%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{t['glow_op1']}" />
      <stop offset="55%" stop-color="{t['accent']}" stop-opacity="{t['glow_op2']}" />
      <stop offset="100%" stop-color="{t['bg']}" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="ruleGrad-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.95" />
      <stop offset="38%" stop-color="{t['accent_soft']}" stop-opacity="0.65" />
      <stop offset="100%" stop-color="{t['rule']}" stop-opacity="0.2" />
    </linearGradient>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
      .serif {{ font-family: Georgia, 'Palatino Linotype', 'Times New Roman', serif; }}
      .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
      .hud {{ font-size: 10px; fill: {t['muted']}; letter-spacing: 1.5px; font-weight: 600; }}
      .name-main {{ font-size: 40px; font-weight: 700; fill: {t['ink']}; letter-spacing: -0.9px; }}
      .name-accent {{ font-size: 42px; font-style: italic; font-weight: 400; fill: {t['accent']}; letter-spacing: -0.4px; }}
      .role {{ font-size: 12.2px; fill: {t['ink_2']}; letter-spacing: 0.1px; }}
      .coord-k {{ font-size: 8.6px; fill: {t['muted']}; letter-spacing: 1.2px; font-weight: 600; }}
      .coord-v {{ font-size: 10.5px; fill: {t['ink']}; font-weight: 600; }}
      .node-box {{ fill: {t['surface']}; stroke: {t['border']}; stroke-width: 1.2; }}
      .node-id {{ font-size: 9px; fill: {t['accent']}; letter-spacing: 1.1px; font-weight: 700; }}
      .node-title {{ font-size: 12px; fill: {t['ink']}; font-weight: 700; }}
      .node-sub {{ font-size: 9.8px; fill: {t['muted']}; }}
      .kpi-val {{ font-size: 16px; font-weight: 700; fill: {t['ink']}; }}
      .kpi-lbl {{ font-size: 9.2px; fill: {t['muted']}; letter-spacing: 0.4px; }}

      @keyframes busFlow {{
        0% {{ stroke-dashoffset: 840; }}
        100% {{ stroke-dashoffset: 0; }}
      }}
      .signal-bus {{
        stroke: {t['accent']};
        stroke-width: 2;
        stroke-dasharray: 84 756;
        animation: busFlow 5.2s linear infinite;
      }}
      @keyframes nodeGlow {{
        0%, 100% {{ stroke: {t['border']}; fill: {t['surface']}; }}
        10%, 26% {{ stroke: {t['accent']}; fill: {t['surface_hi']}; }}
      }}
      @keyframes ledPulse {{
        0%, 100% {{ fill: {t['led_off']}; }}
        10%, 26% {{ fill: {t['accent']}; }}
      }}
      .n1 {{ animation: nodeGlow 5.2s infinite 0.0s; }}
      .n2 {{ animation: nodeGlow 5.2s infinite 1.25s; }}
      .n3 {{ animation: nodeGlow 5.2s infinite 2.5s; }}
      .n4 {{ animation: nodeGlow 5.2s infinite 3.75s; }}
      .l1 {{ animation: ledPulse 5.2s infinite 0.0s; }}
      .l2 {{ animation: ledPulse 5.2s infinite 1.25s; }}
      .l3 {{ animation: ledPulse 5.2s infinite 2.5s; }}
      .l4 {{ animation: ledPulse 5.2s infinite 3.75s; }}

      @keyframes beacon {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.3; }}
      }}
      .beacon {{ fill: {t['accent']}; animation: beacon 2.4s ease-in-out infinite; }}

      @keyframes waveDrift {{
        0% {{ stroke-dashoffset: 0; }}
        100% {{ stroke-dashoffset: -120; }}
      }}
      .wave {{
        fill: none;
        stroke: {t['accent']};
        stroke-width: 1.1;
        stroke-opacity: 0.35;
        stroke-dasharray: 5 5;
        animation: waveDrift 7s linear infinite;
      }}
    </style>
  </defs>

  <!-- Outer Canvas & Architectural Grid -->
  <rect x="1" y="1" width="878" height="316" rx="10" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.4" />
  <rect x="2" y="2" width="876" height="314" rx="9" fill="url(#grid-{mode})" />
  <rect x="2" y="2" width="876" height="314" rx="9" fill="url(#glow-{mode})" />

  <!-- Corner Precision Registration Brackets -->
  <path d="M 14 26 L 14 14 L 26 14" fill="none" stroke="{t['bracket']}" stroke-width="1.5" />
  <path d="M 854 14 L 866 14 L 866 26" fill="none" stroke="{t['bracket_dim']}" stroke-width="1.3" />
  <path d="M 14 292 L 14 304 L 26 304" fill="none" stroke="{t['bracket_dim']}" stroke-width="1.3" />
  <path d="M 854 304 L 866 304 L 866 292" fill="none" stroke="{t['bracket']}" stroke-width="1.5" />

  <!-- Top Telemetry Header Strip -->
  <circle cx="36" cy="30" r="3.6" class="beacon" />
  <circle cx="36" cy="30" r="7" fill="none" stroke="{t['accent']}" stroke-width="1" stroke-opacity="0.38" />
  <text x="51" y="34" class="mono hud">PROFILE // EM-2026 &#160;&#183;&#160; AI, AUTONOMY &amp; SYSTEMS</text>
  <text x="846" y="34" text-anchor="end" class="mono hud">BAKU / KHANKENDI &#183; AZERBAIJAN</text>

  <!-- Accent Divider -->
  <line x1="28" y1="47" x2="852" y2="47" stroke="{t['rule']}" stroke-width="1" />
  <line x1="28" y1="47" x2="290" y2="47" stroke="url(#ruleGrad-{mode})" stroke-width="2" />

  <!-- Editorial Identity Lockup -->
  <text x="30" y="99" class="sans name-main">Elnur <tspan class="serif name-accent">M&#601;mm&#601;dov</tspan></text>
  <text x="32" y="125" class="mono role">
    <tspan fill="{t['accent']}" font-weight="700">&gt;</tspan> HAL Lead @ AzerOS &#183; ML Engineer @ Chevir &#183; Computer Engineering
  </text>

  <!-- Right Spec Coordinate Block -->
  <g transform="translate(612, 62)">
    <rect x="0" y="0" width="240" height="72" rx="6" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.1" />
    <line x1="0" y1="24" x2="240" y2="24" stroke="{t['rule']}" stroke-width="1" />
    <text x="12" y="16" class="mono coord-k">SYSTEM_SPEC</text>
    <text x="228" y="16" text-anchor="end" class="mono" font-size="9" fill="{t['accent']}" font-weight="700">HW &#8596; KERNEL &#8596; AI</text>
    <text x="12" y="43" class="mono coord-k">CORE STACK</text>
    <text x="228" y="43" text-anchor="end" class="mono coord-v">Rust &#183; C/C++ &#183; Python</text>
    <text x="12" y="61" class="mono coord-k">ACADEMICS</text>
    <text x="228" y="61" text-anchor="end" class="mono coord-v">QU 97.40 &#183; Holberton 99%</text>
  </g>

  <!-- 4-Stage Pipeline Signal Bus -->
  <line x1="42" y1="186" x2="838" y2="186" stroke="{t['border']}" stroke-width="2" />
  <line x1="42" y1="186" x2="838" y2="186" class="signal-bus" />

  <!-- Stage 01 -->
  <g transform="translate(28, 150)">
    <rect x="0" y="0" width="192" height="70" rx="6" class="node-box n1" />
    <circle cx="177" cy="15" r="3" fill="{t['led_off']}" class="l1" />
    <text x="14" y="19" class="mono node-id">01 // PHYSICAL</text>
    <text x="14" y="39" class="sans node-title">Hardware &amp; Robotics</text>
    <text x="14" y="56" class="mono node-sub">UAV &#183; PID &#183; Sensors &#183; CAD</text>
  </g>
  <path d="M 225 182 L 231 186 L 225 190" fill="none" stroke="{t['muted']}" stroke-width="1.3" />

  <!-- Stage 02 -->
  <g transform="translate(238, 150)">
    <rect x="0" y="0" width="192" height="70" rx="6" class="node-box n2" />
    <circle cx="177" cy="15" r="3" fill="{t['led_off']}" class="l2" />
    <text x="14" y="19" class="mono node-id">02 // LOW-LEVEL</text>
    <text x="14" y="39" class="sans node-title">Systems &amp; HAL</text>
    <text x="14" y="56" class="mono node-sub">Rust &#183; C/C++ &#183; Win32 &#183; EC</text>
  </g>
  <path d="M 435 182 L 441 186 L 435 190" fill="none" stroke="{t['muted']}" stroke-width="1.3" />

  <!-- Stage 03 -->
  <g transform="translate(448, 150)">
    <rect x="0" y="0" width="192" height="70" rx="6" class="node-box n3" />
    <circle cx="177" cy="15" r="3" fill="{t['led_off']}" class="l3" />
    <text x="14" y="19" class="mono node-id">03 // INTELLIGENCE</text>
    <text x="14" y="39" class="sans node-title">ML &amp; Edge Inference</text>
    <text x="14" y="56" class="mono node-sub">PyTorch &#183; ONNX &#183; Vision</text>
  </g>
  <path d="M 645 182 L 651 186 L 645 190" fill="none" stroke="{t['muted']}" stroke-width="1.3" />

  <!-- Stage 04 -->
  <g transform="translate(658, 150)">
    <rect x="0" y="0" width="194" height="70" rx="6" class="node-box n4" />
    <circle cx="179" cy="15" r="3" fill="{t['led_off']}" class="l4" />
    <text x="14" y="19" class="mono node-id">04 // ALGORITHMS</text>
    <text x="14" y="39" class="sans node-title">Core CS &amp; Control</text>
    <text x="14" y="56" class="mono node-sub">ICPC NEF &#183; Search &#183; OS</text>
  </g>

  <!-- Subtle Oscilloscope Waveform -->
  <path d="M 28 234 Q 78 228, 128 234 T 228 234 T 328 231 T 428 236 T 528 232 T 628 235 T 728 232 T 852 234" class="wave" />

  <!-- Bottom Editorial KPI Spec Strip -->
  <line x1="28" y1="246" x2="852" y2="246" stroke="{t['rule']}" stroke-width="1" />

  <g transform="translate(28, 256)">
    <text x="0" y="18" class="serif kpi-val">3rd <tspan class="mono" font-size="11" fill="{t['accent']}">PLACE</tspan></text>
    <text x="0" y="34" class="mono kpi-lbl">TEKNOFEST '26 &#183; WRO &#183; UAV</text>
  </g>
  <line x1="234" y1="255" x2="234" y2="294" stroke="{t['rule']}" stroke-width="1" />

  <g transform="translate(250, 256)">
    <text x="0" y="18" class="serif kpi-val">1st <tspan class="mono" font-size="11" fill="{t['accent']}">&#215;2</tspan></text>
    <text x="0" y="34" class="mono kpi-lbl">Kaggle ML3 &#183; Top-2 / 46 TED</text>
  </g>
  <line x1="454" y1="255" x2="454" y2="294" stroke="{t['rule']}" stroke-width="1" />

  <g transform="translate(470, 256)">
    <text x="0" y="18" class="serif kpi-val">99<tspan fill="{t['accent']}">%</tspan></text>
    <text x="0" y="34" class="mono kpi-lbl">Holberton ML &#183; High Honour</text>
  </g>
  <line x1="664" y1="255" x2="664" y2="294" stroke="{t['rule']}" stroke-width="1" />

  <g transform="translate(680, 256)">
    <text x="0" y="18" class="serif kpi-val">97.40<tspan class="mono" font-size="10.5" fill="{t['muted']}"> / 100</tspan></text>
    <text x="0" y="34" class="mono kpi-lbl">Qaraba&#287; Univ &#183; ICPC NEF</text>
  </g>
</svg>
'''


NAV_ITEMS = [
    ("portfolio", "Portfolio & CV ↗", 146, True),
    ("linkedin", "LinkedIn", 96, False),
    ("kaggle", "Kaggle", 86, False),
    ("chevir", "ChevirApp", 104, False),
    ("email", "Email", 78, False),
]


def render_nav_pill(mode: str, label: str, width: int, primary: bool) -> str:
    t = THEMES[mode]
    bg = t["pill_primary_bg"] if primary else t["pill_bg"]
    border = t["pill_primary_border"] if primary else t["pill_border"]
    fg = t["pill_primary_text"] if primary else t["pill_text"]
    weight = "700" if primary else "600"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 30" width="{width}" height="30" role="img" aria-label="{esc(label)}">
  <rect x="0.75" y="0.75" width="{width - 1.5}" height="28.5" rx="6" fill="{bg}" stroke="{border}" stroke-width="1.2" />
  <text x="{width / 2:.1f}" y="19" text-anchor="middle" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="11" font-weight="{weight}" fill="{fg}" letter-spacing="0.3">{esc(label)}</text>
</svg>
'''


CARDS = [
    {
        "slug": "01-chevir",
        "index": "01 // ML & EDGE INFERENCE",
        "badge": "TEKNOFEST '26 · 3rd",
        "badge_tone": "accent",
        "title": "chevir-app-vers-1.0",
        "line1": "Real-time Azerbaijani Sign Language recognition and 3D VRM",
        "line2": "avatar synthesis running zero-server in browser via ONNX Web.",
        "lang": "PyTorch / ONNX",
        "spec": "0.927 F1 · 1.7M params · 3,173 signs",
    },
    {
        "slug": "02-disksaver",
        "index": "02 // STORAGE & GUI",
        "badge": "v0.1.0 · Apache-2.0",
        "badge_tone": "neutral",
        "title": "disksaver",
        "line1": "Windows NTFS disk analyzer, TOCTOU-safe cleaner, and",
        "line2": "GPU-accelerated egui/wgpu desktop GUI with tray monitor.",
        "lang": "Rust",
        "spec": "~464k files/s ($MFT) · < 20 MiB tray",
    },
    {
        "slug": "03-win-anomaly",
        "index": "03 // KERNEL TELEMETRY",
        "badge": "v4.0.0 · MIT",
        "badge_tone": "neutral",
        "title": "win-anomaly-monitor",
        "line1": "Single-binary Rust anomaly detector and kernel forensics",
        "line2": "monitor with interactive TUI and HighQoS DWM UI probe.",
        "lang": "Rust",
        "spec": "16-dim LOF-kNN · ~50 MB RAM · SQLite WAL",
    },
    {
        "slug": "04-keychron",
        "index": "04 // WIN32 VENDOR HID",
        "badge": "v2.0.1 · 11 releases",
        "badge_tone": "ok",
        "title": "keychron-mouse-suite",
        "line1": "Native C17/Win32 utility suite for Keychron wireless mice:",
        "line2": "battery tray, Battery Protector, M7 8K configurator & Aim Lab.",
        "lang": "C",
        "spec": "89.5 KB tray · HID 0x3434 · 0 deps",
    },
    {
        "slug": "05-predator",
        "index": "05 // FIRMWARE RE",
        "badge": "v1.0.0 · GPL-2.0",
        "badge_tone": "neutral",
        "title": "predator-phn16-71-mode-led",
        "line1": "ITE IT5570E Embedded Controller reverse-engineering notes",
        "line2": "and cross-platform Linux/Windows LED, thermal & RGB tool.",
        "lang": "C",
        "spec": "EC & SMBus · Linux + Win11 · 4-zone RGB",
    },
    {
        "slug": "06-wro",
        "index": "06 // AUTONOMOUS ROBOTICS",
        "badge": "WRO '25 · 3rd",
        "badge_tone": "accent",
        "title": "NEDrobotics/WRO2025-NED",
        "line1": "Self-driving competition vehicle built for WRO Future Engineers",
        "line2": "with PID wall-following, obstacle logic, and HuskyLens vision.",
        "lang": "C++",
        "spec": "$74.7 BOM · Closed-loop PID · Vision",
    },
]


def render_card(mode: str, card: dict[str, str]) -> str:
    t = THEMES[mode]
    lang_col = LANG_COLORS[card["lang"]][0 if mode == "dark" else 1]

    if card["badge_tone"] == "accent":
        b_bg, b_bd, b_fg = t["accent_bg"], t["accent_border"], t["accent"]
    elif card["badge_tone"] == "ok":
        b_bg, b_bd, b_fg = t["ok_bg"], t["ok_border"], t["ok"]
    else:
        b_bg, b_bd, b_fg = t["bg_inner"], t["border"], t["muted"]

    badge_w = max(84, int(len(card["badge"]) * 6.4 + 18))
    badge_x = 414 - badge_w

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 430 154" width="430" height="154" role="img" aria-label="{esc(card['title'])} — {esc(card['line1'])}">
  <defs>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    </style>
  </defs>

  <!-- Card Frame -->
  <rect x="0.75" y="0.75" width="428.5" height="152.5" rx="8" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2" />
  <!-- Subtle Top Terracotta Registration Bar -->
  <rect x="16" y="0.75" width="44" height="2" rx="1" fill="{t['accent']}" />

  <!-- Top Row: Index + Badge -->
  <text x="16" y="25" class="mono" font-size="9.2" font-weight="700" fill="{t['accent']}" letter-spacing="1.0">{esc(card['index'])}</text>
  <rect x="{badge_x}" y="12" width="{badge_w}" height="19" rx="4" fill="{b_bg}" stroke="{b_bd}" stroke-width="1" />
  <text x="{badge_x + badge_w / 2:.1f}" y="24.5" text-anchor="middle" class="mono" font-size="9.2" font-weight="600" fill="{b_fg}">{esc(card['badge'])}</text>

  <!-- Repository Title -->
  <text x="16" y="54" class="sans" font-size="16" font-weight="700" fill="{t['ink']}" letter-spacing="-0.2">{esc(card['title'])}</text>
  <text x="414" y="53" text-anchor="end" class="mono" font-size="13" font-weight="700" fill="{t['accent']}">&#8599;</text>

  <!-- Engineering Description -->
  <text x="16" y="78" class="sans" font-size="11.6" fill="{t['ink_2']}">{esc(card['line1'])}</text>
  <text x="16" y="96" class="sans" font-size="11.6" fill="{t['ink_2']}">{esc(card['line2'])}</text>

  <!-- Bottom Divider & Metadata -->
  <line x1="16" y1="115" x2="414" y2="115" stroke="{t['rule']}" stroke-width="1" />
  <circle cx="21" cy="133" r="4" fill="{lang_col}" />
  <text x="31" y="136.5" class="mono" font-size="10" font-weight="700" fill="{t['ink']}">{esc(card['lang'])}</text>
  <text x="414" y="136.5" text-anchor="end" class="mono" font-size="9.8" fill="{t['muted']}">{esc(card['spec'])}</text>
</svg>
'''


def render_footer(mode: str) -> str:
    t = THEMES[mode]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 42" width="880" height="42" role="img" aria-label="Elnur Mammadov — Baku / Khankendi, Azerbaijan">
  <rect x="0.75" y="0.75" width="878.5" height="40.5" rx="7" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.1" />
  <line x1="16" y1="0.75" x2="96" y2="0.75" stroke="{t['accent']}" stroke-width="2" />
  <text x="18" y="25" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="9.6" font-weight="600" fill="{t['muted']}" letter-spacing="1.2">ELNUR M&#399;MM&#399;DOV &#160;//&#160; HARDWARE &#183; SYSTEMS &#183; AUTONOMY &#183; ML</text>
  <text x="862" y="25" text-anchor="end" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="9.6" font-weight="600" fill="{t['accent']}" letter-spacing="1.0">40.4093&#176; N, 49.8671&#176; E</text>
</svg>
'''


def write_valid_svg(path: Path, content: str) -> None:
    ET.fromstring(content.encode("utf-8"))
    path.write_text(content, encoding="utf-8")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    NAV_DIR.mkdir(parents=True, exist_ok=True)

    for mode in ("dark", "light"):
        hero_svg = render_hero(mode)
        write_valid_svg(ASSETS / f"hero-{mode}.svg", hero_svg)
        if mode == "dark":
            # Keep banner.svg updated as dark fallback for any external references
            write_valid_svg(ASSETS / "banner.svg", hero_svg)

        for slug, label, width, primary in NAV_ITEMS:
            write_valid_svg(
                NAV_DIR / f"{slug}-{mode}.svg",
                render_nav_pill(mode, label, width, primary),
            )

        for card in CARDS:
            write_valid_svg(
                CARDS_DIR / f"{card['slug']}-{mode}.svg",
                render_card(mode, card),
            )

        write_valid_svg(ASSETS / f"footer-{mode}.svg", render_footer(mode))

    print("Generated and XML-validated all Light & Dark SVG profile assets.")


if __name__ == "__main__":
    main()
