#!/usr/bin/env python3
"""
Generate the streamlined CAPTAIN Robotics animated SVG assets
for GitHub Organization Profile (.github/profile/README.md).

Produces crisp, zero-JS, native SMIL-animated light & dark SVGs:
  - hero-{light,dark}.svg              (1200 x 268)  Clean CR 10-tooth CNC spur gear + bold wordmark
  - research-humanoid-{light,dark}.svg (1200 x 512)  Humanoid + 4 clean large-type animated cards
"""

from __future__ import annotations

import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "profile" / "assets"
CR_DATA_PATH = Path(__file__).resolve().parent / "cr_vector_data.json"

FONT_SANS = "'Inter', 'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'SF Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

THEMES = {
    "light": {
        "bg_top": "#FFFFFF",
        "bg_bot": "#F6F8FB",
        "card_bg": "#FFFFFF",
        "card_bg_bot": "#F8FAFC",
        "stage_bg": "#F3F6FA",
        "border": "#D8DEE4",
        "stage_border": "#E2E8F0",
        "divider": "#E2E8F0",
        "grid": "#E2E8F0",
        "grid_dot": "#CBD5E1",
        "obs_fill": "#E8EEF5",
        "obs_stroke": "#BCC8D8",
        "body_fill": "#0F172A",
        "body_mid": "#1E293B",
        "body_panel": "#334155",
        "visor_bg": "#020617",
        "ink": "#0F172A",
        "ink_mid": "#334155",
        "ink_muted": "#475569",
        "ink_subtle": "#64748B",
        "ink_faint": "#94A3B8",
        "gold": "#C99217",
        "gold_bright": "#E1AB2A",
        "gold_soft": "#FEF6E2",
        "gold_border": "#E8C97A",
    },
    "dark": {
        "bg_top": "#0D1117",
        "bg_bot": "#121824",
        "card_bg": "#0F141D",
        "card_bg_bot": "#131A26",
        "stage_bg": "#0B0F17",
        "border": "#293345",
        "stage_border": "#1F293B",
        "divider": "#212A3A",
        "grid": "#1C2638",
        "grid_dot": "#2E3B52",
        "obs_fill": "#182234",
        "obs_stroke": "#33435E",
        "body_fill": "#E2E8F0",
        "body_mid": "#CBD5E1",
        "body_panel": "#94A3B8",
        "visor_bg": "#0B1220",
        "ink": "#F1F5F9",
        "ink_mid": "#CBD5E1",
        "ink_muted": "#94A3B8",
        "ink_subtle": "#7D8CA3",
        "ink_faint": "#52627A",
        "gold": "#E2AE34",
        "gold_bright": "#F6CA5E",
        "gold_soft": "#28200D",
        "gold_border": "#73581B",
    },
}


def gear_path(
    num_teeth: int = 10,
    r_outer: float = 31.5,
    r_root: float = 24.8,
    r_bore: float = 9.2,
    tooth_base: float = 0.58,
    tooth_tip: float = 0.36,
) -> str:
    """Authentic CNC involute-proportioned spur gear (50/50 pitch ratio, meaty body)."""
    step = 2.0 * math.pi / num_teeth
    half_base = step * tooth_base / 2.0
    half_tip = step * tooth_tip / 2.0

    def pt(ang: float, rad: float) -> tuple[float, float]:
        return (rad * math.cos(ang), rad * math.sin(ang))

    cmds = []
    for i in range(num_teeth):
        c = i * step
        p0 = pt(c - half_base, r_root)
        p1 = pt(c - half_tip, r_outer)
        p2 = pt(c + half_tip, r_outer)
        p3 = pt(c + half_base, r_root)
        if i == 0:
            cmds.append(f"M {p0[0]:.2f} {p0[1]:.2f}")
        else:
            cmds.append(f"A {r_root:.2f} {r_root:.2f} 0 0 1 {p0[0]:.2f} {p0[1]:.2f}")
        cmds.append(f"L {p1[0]:.2f} {p1[1]:.2f}")
        cmds.append(f"A {r_outer:.2f} {r_outer:.2f} 0 0 1 {p2[0]:.2f} {p2[1]:.2f}")
        cmds.append(f"L {p3[0]:.2f} {p3[1]:.2f}")
    p_first = pt(-half_base, r_root)
    cmds.append(f"A {r_root:.2f} {r_root:.2f} 0 0 1 {p_first[0]:.2f} {p_first[1]:.2f} Z")

    bore_d = (
        f" M {-r_bore:.2f} 0"
        f" A {r_bore:.2f} {r_bore:.2f} 0 1 0 {r_bore:.2f} 0"
        f" A {r_bore:.2f} {r_bore:.2f} 0 1 0 {-r_bore:.2f} 0 Z"
    )
    return " ".join(cmds) + bore_d


def circle_subpath(cx: float, cy: float, r: float) -> str:
    return (
        f" M {cx - r:.2f} {cy:.2f}"
        f" A {r:.2f} {r:.2f} 0 1 0 {cx + r:.2f} {cy:.2f}"
        f" A {r:.2f} {r:.2f} 0 1 0 {cx - r:.2f} {cy:.2f} Z"
    )


# =============================================================================
# Animated Kinematic Illustrations (canonical 180 x 160 box, centered cleanly!)
# =============================================================================

def stage_art_planning(t: dict) -> str:
    path_d = "M 22 134 C 48 132, 58 106, 80 86 C 102 66, 114 36, 158 22"
    return f'''
    <rect x="24" y="30" width="42" height="34" rx="5" fill="{t['obs_fill']}" stroke="{t['obs_stroke']}" stroke-width="1.4"/>
    <line x1="32" y1="38" x2="58" y2="56" stroke="{t['obs_stroke']}" stroke-width="0.9" opacity="0.65"/>
    <line x1="32" y1="56" x2="58" y2="38" stroke="{t['obs_stroke']}" stroke-width="0.9" opacity="0.65"/>

    <rect x="108" y="84" width="48" height="40" rx="5" fill="{t['obs_fill']}" stroke="{t['obs_stroke']}" stroke-width="1.4"/>
    <line x1="116" y1="92" x2="148" y2="116" stroke="{t['obs_stroke']}" stroke-width="0.9" opacity="0.65"/>
    <line x1="116" y1="116" x2="148" y2="92" stroke="{t['obs_stroke']}" stroke-width="0.9" opacity="0.65"/>

    <g stroke="{t['ink_faint']}" stroke-width="1.2" stroke-opacity="0.55" fill="none">
      <path d="M 22 134 L 44 98 L 28 80"/>
      <path d="M 44 98 L 80 86 L 92 122 L 106 132"/>
      <path d="M 80 86 L 88 46 L 118 30"/>
      <path d="M 88 46 L 84 16 L 122 12"/>
      <path d="M 92 122 L 68 142"/>
      <path d="M 118 30 L 142 54 L 164 48"/>
    </g>
    <g fill="{t['ink_faint']}" opacity="0.72">
      <circle cx="44" cy="98" r="2.2"/><circle cx="28" cy="80" r="1.8"/>
      <circle cx="80" cy="86" r="2.6"/><circle cx="92" cy="122" r="2"/>
      <circle cx="88" cy="46" r="2.2"/><circle cx="118" cy="30" r="2.2"/>
      <circle cx="84" cy="16" r="1.8"/><circle cx="142" cy="54" r="1.8"/>
    </g>

    <path d="{path_d}" fill="none" stroke="{t['gold']}" stroke-width="2.8" stroke-opacity="0.34" stroke-linecap="round"/>
    <path d="{path_d}" fill="none" stroke="{t['gold_bright']}" stroke-width="3" stroke-linecap="round" stroke-dasharray="48 180" stroke-dashoffset="228">
      <animate attributeName="stroke-dashoffset" from="228" to="0" dur="4.2s" repeatCount="indefinite"/>
    </path>

    <circle cx="22" cy="134" r="5.5" fill="{t['ink']}"/><circle cx="22" cy="134" r="2.3" fill="{t['stage_bg']}"/>

    <circle cx="158" cy="22" r="6" fill="none" stroke="{t['gold']}" stroke-width="1.6">
      <animate attributeName="r" values="6;16;6" dur="4.2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.82;0.05;0.82" dur="4.2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="158" cy="22" r="5.2" fill="{t['gold']}"/>

    <circle r="4.4" fill="{t['gold_bright']}" stroke="{t['stage_bg']}" stroke-width="1.3" opacity="0">
      <set attributeName="opacity" to="1" begin="0s"/>
      <animateMotion dur="4.2s" repeatCount="indefinite" path="{path_d}"/>
    </circle>
    '''


def stage_art_manipulation(t: dict) -> str:
    return f'''
    <line x1="12" y1="130" x2="168" y2="130" stroke="{t['ink_faint']}" stroke-width="1.5"/>
    <line x1="108" y1="130" x2="108" y2="136" stroke="{t['gold']}" stroke-width="1.5"/>
    <line x1="148" y1="130" x2="148" y2="136" stroke="{t['gold']}" stroke-width="1.5"/>

    <path d="M 38 36 A 92 92 0 0 1 156 96" fill="none" stroke="{t['gold']}" stroke-width="1.2" stroke-dasharray="3 5" opacity="0.48"/>

    <g>
      <rect x="118" y="109" width="21" height="21" rx="3" fill="{t['gold_soft']}" stroke="{t['gold']}" stroke-width="2.1"/>
      <circle cx="128.5" cy="119.5" r="2.5" fill="{t['gold']}"/>
      <rect x="114" y="105" width="29" height="29" rx="5" fill="none" stroke="{t['gold']}" stroke-width="1.2" opacity="0">
        <animate attributeName="opacity" values="0;0.65;0" keyTimes="0;0.5;1" dur="5.2s" repeatCount="indefinite"/>
      </rect>
    </g>

    <path d="M 19 130 L 25 114 L 53 114 L 59 130 Z" fill="{t['ink']}"/>

    <g transform="translate(39, 114)">
      <g>
        <animateTransform attributeName="transform" type="rotate"
          values="-6 0 0; 10 0 0; -6 0 0"
          keyTimes="0; 0.5; 1"
          calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1"
          dur="5.2s" repeatCount="indefinite"/>
        <line x1="0" y1="0" x2="34" y2="-56" stroke="{t['ink']}" stroke-width="11" stroke-linecap="round"/>
        <line x1="0" y1="0" x2="34" y2="-56" stroke="{t['stage_bg']}" stroke-width="2.2" stroke-linecap="round" opacity="0.7"/>
        <g transform="translate(34, -56)">
          <g>
            <animateTransform attributeName="transform" type="rotate"
              values="4 0 0; 8 0 0; 4 0 0"
              keyTimes="0; 0.5; 1"
              calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1"
              dur="5.2s" repeatCount="indefinite"/>
            <line x1="0" y1="0" x2="54" y2="18" stroke="{t['ink']}" stroke-width="9" stroke-linecap="round"/>
            <line x1="0" y1="0" x2="54" y2="18" stroke="{t['stage_bg']}" stroke-width="1.6" stroke-linecap="round" opacity="0.65"/>
            <g transform="translate(54, 18)">
              <g>
                <animateTransform attributeName="transform" type="rotate"
                  values="2 0 0; -18 0 0; 2 0 0"
                  keyTimes="0; 0.5; 1"
                  calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1"
                  dur="5.2s" repeatCount="indefinite"/>
                <rect x="-12" y="4" width="24" height="5" rx="2" fill="{t['ink']}"/>
                <g>
                  <path d="M -11 9 L -11 22 L -8 24" fill="none" stroke="{t['gold']}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
                  <animateTransform attributeName="transform" type="translate" values="-2.5 0; 1.2 0; -2.5 0" keyTimes="0; 0.5; 1" calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" dur="5.2s" repeatCount="indefinite"/>
                </g>
                <g>
                  <path d="M 11 9 L 11 22 L 8 24" fill="none" stroke="{t['gold']}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
                  <animateTransform attributeName="transform" type="translate" values="2.5 0; -1.2 0; 2.5 0" keyTimes="0; 0.5; 1" calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" dur="5.2s" repeatCount="indefinite"/>
                </g>
              </g>
              <circle cx="0" cy="0" r="5.4" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="2.4"/>
            </g>
          </g>
          <circle cx="0" cy="0" r="7" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="2.6"/>
          <circle cx="0" cy="0" r="2.4" fill="{t['gold']}"/>
        </g>
      </g>
      <circle cx="0" cy="0" r="7.4" fill="{t['stage_bg']}" stroke="{t['ink']}" stroke-width="2.6"/>
      <circle cx="0" cy="0" r="2.6" fill="{t['gold']}"/>
    </g>
    '''


def stage_art_locomotion(t: dict, uid: str) -> str:
    """Clean, centered dual-leg gait phase waves (no L/R bar clutter!)."""
    period, y0, amp1, amp2 = 80.0, 80.0, 38.0, 30.0

    def wave_path(phase: float, amp: float, x_start: float = 10.0, periods: int = 3) -> str:
        pts = []
        for i in range(48 * periods + 1):
            frac = i / 48.0
            x = x_start + frac * period
            ang = 2.0 * math.pi * frac + phase
            y = y0 - amp * (0.85 * math.sin(ang) + 0.15 * math.sin(2.0 * ang))
            pts.append((x, y))
        return f"M {pts[0][0]:.1f} {pts[0][1]:.1f} " + " ".join(f"L {x:.1f} {y:.1f}" for x, y in pts[1:])

    w_left = wave_path(0.0, amp1)
    w_right = wave_path(math.pi, amp2)
    w_right_area = w_right + f" L {10.0 + 3*period:.1f} {y0:.1f} L 10.0 {y0:.1f} Z"
    frac0 = (90.0 - 10.0) / period
    vals_l, vals_r = [], []
    for i in range(25):
        u = i / 24.0
        ang_l = 2.0 * math.pi * (frac0 + u)
        ang_r = ang_l + math.pi
        vals_l.append(f"{y0 - amp1 * (0.85 * math.sin(ang_l) + 0.15 * math.sin(2.0 * ang_l)):.1f}")
        vals_r.append(f"{y0 - amp2 * (0.85 * math.sin(ang_r) + 0.15 * math.sin(2.0 * ang_r)):.1f}")

    return f'''
    <defs><clipPath id="wclip-{uid}"><rect x="10" y="16" width="160" height="128"/></clipPath></defs>
    <line x1="10" y1="{y0:.0f}" x2="170" y2="{y0:.0f}" stroke="{t['grid_dot']}" stroke-width="1.2" stroke-dasharray="3 4"/>
    <line x1="90" y1="22" x2="90" y2="138" stroke="{t['gold']}" stroke-width="1.2" stroke-opacity="0.42" stroke-dasharray="2 3"/>

    <g clip-path="url(#wclip-{uid})">
      <g>
        <path d="{w_right_area}" fill="{t['gold']}" opacity="0.1"/>
        <path d="{w_left}" fill="none" stroke="{t['ink']}" stroke-width="2.8" stroke-linecap="round"/>
        <path d="{w_right}" fill="none" stroke="{t['gold_bright']}" stroke-width="2.8" stroke-linecap="round"/>
        <animateTransform attributeName="transform" type="translate" from="0 0" to="-{period:.1f} 0" dur="3.4s" repeatCount="indefinite"/>
      </g>
    </g>

    <circle cx="90" cy="{vals_l[0]}" r="5.2" fill="{t['ink']}" stroke="{t['stage_bg']}" stroke-width="1.8">
      <animate attributeName="cy" values="{';'.join(vals_l)}" dur="3.4s" repeatCount="indefinite"/>
    </circle>
    <circle cx="90" cy="{vals_r[0]}" r="5.2" fill="{t['gold_bright']}" stroke="{t['stage_bg']}" stroke-width="1.8">
      <animate attributeName="cy" values="{';'.join(vals_r)}" dur="3.4s" repeatCount="indefinite"/>
    </circle>
    '''


def stage_art_dexterous(t: dict) -> str:
    """Sleek 5-finger anthropomorphic robotic dexterous hand centered cleanly in 180 x 160."""

    def finger_chain(
        bx: float, by: float, base_deg: float,
        seg1: float, seg2: float, seg3: float,
        width: float, flex1: float, flex2: float, begin_s: float,
    ) -> str:
        anim1 = (
            f'<animateTransform attributeName="transform" type="rotate" '
            f'values="{base_deg:.1f} 0 0; {base_deg + flex1:.1f} 0 0; {base_deg:.1f} 0 0" '
            f'keyTimes="0; 0.45; 1" calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" '
            f'dur="4.8s" begin="{begin_s:.2f}s" repeatCount="indefinite"/>'
        )
        anim2 = (
            f'<animateTransform attributeName="transform" type="rotate" '
            f'values="0 0 0; {flex2:.1f} 0 0; 0 0 0" '
            f'keyTimes="0; 0.45; 1" calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" '
            f'dur="4.8s" begin="{begin_s:.2f}s" repeatCount="indefinite"/>'
        )
        w1, w2, w3 = width, width * 0.84, width * 0.72
        if seg3 > 0:
            distal_block = f'''
              <g transform="translate(0, {-seg2:.1f})">
                <g>
                  {anim2}
                  <line x1="0" y1="0" x2="0" y2="{-seg3:.1f}" stroke="{t['ink']}" stroke-width="{w3:.1f}" stroke-linecap="round"/>
                  <circle cx="0" cy="{-seg3:.1f}" r="{w3 * 0.36:.1f}" fill="{t['gold_bright']}"/>
                </g>
                <circle cx="0" cy="0" r="{w2 * 0.28:.1f}" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="1.2"/>
              </g>'''
        else:
            distal_block = f'<circle cx="0" cy="{-seg2:.1f}" r="{w2 * 0.36:.1f}" fill="{t["gold_bright"]}"/>'

        return f'''
        <g transform="translate({bx:.1f}, {by:.1f})">
          <g transform="rotate({base_deg:.1f})">
            {anim1}
            <line x1="0" y1="0" x2="0" y2="{-seg1:.1f}" stroke="{t['ink']}" stroke-width="{w1:.1f}" stroke-linecap="round"/>
            <line x1="0" y1="-3" x2="0" y2="{-seg1 + 3:.1f}" stroke="{t['stage_bg']}" stroke-width="1.1" stroke-linecap="round" opacity="0.4"/>
            <g transform="translate(0, {-seg1:.1f})">
              <g>
                {anim2}
                <line x1="0" y1="0" x2="0" y2="{-seg2:.1f}" stroke="{t['ink']}" stroke-width="{w2:.1f}" stroke-linecap="round"/>
                {distal_block}
              </g>
              <circle cx="0" cy="0" r="{w1 * 0.30:.1f}" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="1.3"/>
            </g>
          </g>
          <circle cx="0" cy="0" r="{w1 * 0.35:.1f}" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="1.4"/>
        </g>'''

    thumb = finger_chain(-25.5, 18.0, -48.0, 22.0, 17.5, 0.0, 9.2, 12.0, 10.0, 0.00)
    index_f = finger_chain(-18.5, -10.0, -7.5, 24.0, 16.5, 12.0, 8.2, 6.0, 5.5, 0.18)
    middle_f = finger_chain(-4.0, -13.5, -0.5, 27.0, 18.0, 13.0, 8.5, 5.5, 5.0, 0.34)
    ring_f = finger_chain(10.5, -10.5, 6.0, 24.0, 16.5, 11.5, 8.0, 6.5, 6.0, 0.50)
    pinky_f = finger_chain(23.5, -3.5, 14.0, 18.5, 13.0, 9.5, 7.2, 8.0, 7.0, 0.66)

    return f'''
    <g transform="translate(96, 94) scale(1.12)">
      <circle cx="-4" cy="-64" r="14" fill="none" stroke="{t['gold']}" stroke-width="1" opacity="0">
        <animate attributeName="r" values="8;26;8" dur="4.8s" begin="0.3s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.5;0;0.5" dur="4.8s" begin="0.3s" repeatCount="indefinite"/>
      </circle>
      <path d="M -25 18
               C -29 6, -27 -6, -21 -12
               C -12 -16, 12 -16, 23 -6
               C 28 0, 29 14, 24 27
               C 21 35, 16 40, 12 42
               L -16 42
               C -21 39, -24 30, -25 18 Z"
            fill="{t['ink']}"/>
      <g stroke="{t['stage_bg']}" stroke-width="1.3" stroke-linecap="round" opacity="0.45" fill="none">
        <line x1="-15" y1="-2" x2="-9" y2="31"/>
        <line x1="-3" y1="-4" x2="-3" y2="32"/>
        <line x1="9" y1="-2" x2="4" y2="31"/>
        <line x1="19" y1="5" x2="11" y2="30"/>
      </g>
      <circle cx="-1" cy="17" r="7.2" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="1.8"/>
      <circle cx="-1" cy="17" r="2.8" fill="{t['gold']}"/>
      <rect x="-15" y="44" width="27" height="10" rx="3.5" fill="{t['ink_mid']}"/>
      <line x1="-10" y1="49" x2="7" y2="49" stroke="{t['gold']}" stroke-width="1.6" stroke-linecap="round"/>
      {thumb}
      {index_f}
      {middle_f}
      {ring_f}
      {pinky_f}
    </g>
    '''


# =============================================================================
# 1. Streamlined Minimalist Hero Banner (1200 x 268)
#    No eyebrow, no sub-caption, no bottom footer bar — bold, airy, larger typography!
# =============================================================================

def build_hero(theme_name: str, cr_data: dict) -> str:
    t = THEMES[theme_name]
    c_path = cr_data["paths"][0]
    r_path_solid = cr_data["paths"][1]
    gcx = cr_data["gear_cx"]
    gcy = cr_data["gear_cy"]
    hole_r = cr_data["hole_r"]
    r_path_with_hole = r_path_solid + circle_subpath(gcx, gcy, hole_r)
    g_path = gear_path(num_teeth=10, r_outer=31.5, r_root=24.8, r_bore=9.2)

    cx_ret, cy_ret = 196.0, 134.0
    scale = 0.30
    tx = cx_ret - 511.0 * scale
    ty = cy_ret - 511.0 * scale

    ticks = []
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        r1 = 109 if deg % 90 == 0 else (113 if deg % 45 == 0 else 116)
        r2 = 120
        x1, y1 = cx_ret + r1 * math.cos(rad), cy_ret + r1 * math.sin(rad)
        x2, y2 = cx_ret + r2 * math.cos(rad), cy_ret + r2 * math.sin(rad)
        stroke = t["gold"] if deg % 90 == 0 else t["grid_dot"]
        sw = 1.5 if deg % 90 == 0 else 0.9
        ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}" stroke-opacity="0.78"/>'
        )
    ticks_svg = "\n      ".join(ticks)

    traj_d = "M 1036 244 C 1064 208, 1082 156, 1116 118 C 1142 90, 1162 72, 1188 46"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 268" width="1200" height="268" role="img" aria-label="CAPTAIN Robotics — Generalizable, physically grounded intelligence for real-world robots">
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>
    <linearGradient id="gold-grad-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['gold_bright']}"/>
      <stop offset="100%" stop-color="{t['gold']}"/>
    </linearGradient>
    <linearGradient id="rule-fade-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="0.88"/>
      <stop offset="30%" stop-color="{t['divider']}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{t['divider']}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="grid-mask-grad-{theme_name}" cx="78%" cy="48%" r="68%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.92"/>
      <stop offset="62%" stop-color="#ffffff" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.12"/>
    </radialGradient>
    <mask id="grid-fade-{theme_name}">
      <rect x="0" y="0" width="1200" height="268" fill="url(#grid-mask-grad-{theme_name})"/>
    </mask>
    <pattern id="bp-grid-{theme_name}" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t['grid']}" stroke-width="0.7"/>
      <circle cx="0" cy="0" r="0.9" fill="{t['grid_dot']}"/>
    </pattern>
    <clipPath id="hero-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="1199" height="267" rx="16"/>
    </clipPath>
  </defs>

  <g clip-path="url(#hero-clip-{theme_name})">
    <rect x="0" y="0" width="1200" height="268" fill="url(#bg-{theme_name})"/>
    <rect x="0" y="0" width="1200" height="268" fill="url(#bp-grid-{theme_name})" mask="url(#grid-fade-{theme_name})"/>

    <!-- Subtle corner registration marks -->
    <g stroke="{t['grid_dot']}" stroke-width="1" fill="none" opacity="0.85">
      <path d="M 18 28 L 18 18 L 28 18"/>
      <path d="M 1182 28 L 1182 18 L 1172 18"/>
      <path d="M 18 240 L 18 250 L 28 250"/>
      <path d="M 1182 240 L 1182 250 L 1172 250"/>
    </g>

    <!-- Right-side subtle SE(3) spline (cleanly clear of larger typography) -->
    <g opacity="0.85">
      <circle cx="1154" cy="136" r="126" fill="none" stroke="{t['divider']}" stroke-width="1" stroke-dasharray="4 7"/>
      <circle cx="1154" cy="136" r="80" fill="none" stroke="{t['divider']}" stroke-width="0.8" stroke-dasharray="2 6"/>
      <line x1="1116" y1="104" x2="1116" y2="132" stroke="{t['grid_dot']}" stroke-width="0.9"/>
      <line x1="1102" y1="118" x2="1130" y2="118" stroke="{t['grid_dot']}" stroke-width="0.9"/>
      <circle cx="1116" cy="118" r="3" fill="none" stroke="{t['gold']}" stroke-width="1.2" opacity="0.75"/>
      <text x="1126" y="133" font-family="{FONT_MONO}" font-size="9" fill="{t['ink_faint']}" letter-spacing="1">SE(3)</text>

      <path d="{traj_d}" fill="none" stroke="{t['gold']}" stroke-width="1.4" stroke-opacity="0.24" stroke-linecap="round"/>
      <path d="{traj_d}" fill="none" stroke="url(#gold-grad-{theme_name})" stroke-width="2" stroke-linecap="round" stroke-dasharray="52 300" stroke-dashoffset="352">
        <animate attributeName="stroke-dashoffset" from="352" to="0" dur="7.2s" repeatCount="indefinite"/>
      </path>
      <circle r="3.4" fill="{t['gold_bright']}" opacity="0">
        <set attributeName="opacity" to="1" begin="0s"/>
        <animateMotion dur="7.2s" repeatCount="indefinite" path="{traj_d}"/>
      </circle>
      <circle r="7" fill="none" stroke="{t['gold']}" stroke-width="1" opacity="0">
        <animateMotion dur="7.2s" repeatCount="indefinite" path="{traj_d}"/>
        <animate attributeName="r" values="5;10;5" dur="2.4s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.65;0.1;0.65" dur="2.4s" repeatCount="indefinite"/>
      </circle>
    </g>

    <!-- Left Focal Zone: Calibration Reticle + Exact Vector CR + Rotating 10-Tooth Spur Gear -->
    <g>
      <g transform="translate({cx_ret:.0f}, {cy_ret:.0f})">
        <g>
          <circle cx="0" cy="0" r="126" fill="none" stroke="{t['divider']}" stroke-width="1" stroke-dasharray="6 8"/>
          <circle cx="0" cy="0" r="126" fill="none" stroke="{t['gold']}" stroke-width="1.5" stroke-dasharray="24 768" stroke-linecap="round" opacity="0.78"/>
          <animateTransform attributeName="transform" type="rotate" from="360 0 0" to="0 0 0" dur="56s" repeatCount="indefinite"/>
        </g>
      </g>
      {ticks_svg}

      <g transform="translate({tx:.2f}, {ty:.2f}) scale({scale:.4f})">
        <path d="{c_path}" fill="{t['ink']}"/>
        <path d="{r_path_with_hole}" fill="{t['ink']}" fill-rule="evenodd"/>
        <g transform="translate({gcx:.1f}, {gcy:.1f})">
          <g>
            <path d="{g_path}" fill="url(#gold-grad-{theme_name})" fill-rule="evenodd"/>
            <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="18s" repeatCount="indefinite"/>
          </g>
        </g>
      </g>
    </g>

    <!-- Vertical architectural hairline divider -->
    <line x1="364" y1="42" x2="364" y2="226" stroke="{t['divider']}" stroke-width="1"/>
    <rect x="361.5" y="131.5" width="5" height="5" transform="rotate(45 364 134)" fill="{t['gold']}"/>

    <!-- Bold, Enlarged Centered Editorial Typography -->
    <g>
      <text x="406" y="126" font-family="{FONT_SANS}" font-size="60" font-weight="800" fill="{t['ink']}" letter-spacing="1.2">CAPTAIN<tspan font-weight="300" fill="{t['ink_mid']}" dx="16" letter-spacing="4.5">ROBOTICS</tspan></text>

      <rect x="408" y="148" width="76" height="3.2" rx="1.6" fill="url(#gold-grad-{theme_name})"/>
      <line x1="494" y1="149.6" x2="1010" y2="149.6" stroke="url(#rule-fade-{theme_name})" stroke-width="1"/>

      <text x="408" y="192" font-family="{FONT_SANS}" font-size="20.5" font-weight="400" fill="{t['ink_mid']}">Generalizable, physically grounded intelligence for real-world robots.</text>
    </g>
  </g>

  <rect x="0.5" y="0.5" width="1199" height="267" rx="16" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


# =============================================================================
# 2. Streamlined Humanoid 4-Pillar Architecture Diagram (1200 x 512)
#    All red-boxed header/eyebrow/viewport-tag/L-R-bar clutter removed;
#    larger bold titles (28px), larger readable descriptions (15.5px), larger centered animations!
# =============================================================================

def build_research_humanoid(theme_name: str) -> str:
    t = THEMES[theme_name]

    def pillar_card(
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        lines: list[str],
        stage_inner: str,
        clip_id: str,
        anchor_side: str,
        anchor_y: float,
    ) -> str:
        port_x = x + w if anchor_side == "right" else x
        # Viewport on right side of card: 146 x 170 inset box (no top label -> huge centered art!)
        vx = x + w - 160
        vy = y + 14
        vw, vh = 146, h - 28
        # Map canonical 180 x 160 stage cleanly into 146 x 170 with breathing room
        s = 0.78
        ox = vx + (vw - 180 * s) / 2.0
        oy = vy + (vh - 160 * s) / 2.0

        desc_svgs = [
            f'<text x="{x + 24:.0f}" y="{y + 106 + li * 24:.0f}" font-family="{FONT_SANS}" font-size="15.2" fill="{t["ink_muted"]}">{line}</text>'
            for li, line in enumerate(lines)
        ]

        return f'''
    <g>
      <rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="14" fill="url(#rh-card-{theme_name})" stroke="{t['border']}" stroke-width="1"/>

      <!-- Large, airy, ultra-legible typography -->
      <text x="{x + 24:.0f}" y="{y + 56:.0f}" font-family="{FONT_SANS}" font-size="28" font-weight="700" fill="{t['ink']}" letter-spacing="-0.3">{title}</text>
      <line x1="{x + 24:.0f}" y1="{y + 73:.0f}" x2="{x + 62:.0f}" y2="{y + 73:.0f}" stroke="{t['gold']}" stroke-width="2.6" stroke-linecap="round"/>
      {"".join(desc_svgs)}

      <!-- Right live animated kinematic viewport (clean, full-height centered!) -->
      <rect x="{vx:.0f}" y="{vy:.0f}" width="{vw:.0f}" height="{vh:.0f}" rx="10" fill="{t['stage_bg']}" stroke="{t['stage_border']}" stroke-width="1"/>
      <g clip-path="url(#{clip_id})">
        <rect x="{vx:.0f}" y="{vy:.0f}" width="{vw:.0f}" height="{vh:.0f}" fill="url(#rh-sgrid-{theme_name})" opacity="0.9"/>
        <g transform="translate({ox:.2f}, {oy:.2f}) scale({s:.4f})">
          {stage_inner}
        </g>
      </g>

      <!-- Leader connector port -->
      <circle cx="{port_x:.0f}" cy="{anchor_y:.0f}" r="4.4" fill="{t['card_bg']}" stroke="{t['gold']}" stroke-width="1.9"/>
    </g>'''

    # 4 Cards: Left x=20..404 (w=384), Right x=796..1180 (w=384), h=198
    # Top row y=26..224, Bottom row y=270..468. Humanoid shifted vertically dy=-34 to fit compact 512px height!
    dx = -8.0
    dy = -34.0

    # Strictly non-crossing anatomical leader paths aligned to exact humanoid joints
    lead_plan = f"M 404 102 L 474 102 L 508 {102 + dy:.0f} L {572 + dx:.0f} {102 + dy:.0f}"
    lead_manip = f"M 796 122 L 748 122 L {695 + dx:.0f} {217 + dy:.0f}"
    lead_loco = f"M 404 {392 + dy:.0f} L {554 + dx:.0f} {392 + dy:.0f}"
    lead_dex = f"M 796 346 L 770 346 L {748 + dx:.0f} {316 + dy:.0f}"

    def leader_svg(d: str, dur: float, begin: float) -> str:
        return f'''
      <path d="{d}" fill="none" stroke="{t['ink_faint']}" stroke-width="1.25" stroke-dasharray="4 4" opacity="0.65"/>
      <path d="{d}" fill="none" stroke="url(#rh-gold-{theme_name})" stroke-width="1.9" stroke-linecap="round" stroke-dasharray="26 260" stroke-dashoffset="286">
        <animate attributeName="stroke-dashoffset" from="286" to="0" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>
      </path>
      <circle r="3.1" fill="{t['gold_bright']}" opacity="0">
        <set attributeName="opacity" to="1" begin="{begin:.1f}s"/>
        <animateMotion dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite" path="{d}"/>
      </circle>'''

    humanoid = f'''
    <g id="humanoid-robot-{theme_name}" transform="translate({dx:.0f}, {dy:.0f})">
      <line x1="600" y1="54" x2="600" y2="508" stroke="{t['grid']}" stroke-width="1" stroke-dasharray="3 5"/>
      <line x1="516" y1="102" x2="684" y2="102" stroke="{t['grid']}" stroke-width="0.8" stroke-dasharray="2 4" opacity="0.6"/>
      <line x1="516" y1="292" x2="684" y2="292" stroke="{t['grid']}" stroke-width="0.8" stroke-dasharray="2 4" opacity="0.6"/>
      <line x1="516" y1="392" x2="684" y2="392" stroke="{t['grid']}" stroke-width="0.8" stroke-dasharray="2 4" opacity="0.6"/>

      <!-- Dynamic Ground-Plane Datum & Whole-Body Balance Force Rings -->
      <ellipse cx="600" cy="488" rx="110" ry="19" fill="none" stroke="{t['divider']}" stroke-width="1.2"/>
      <ellipse cx="600" cy="488" rx="78" ry="13" fill="none" stroke="{t['gold']}" stroke-width="1" stroke-dasharray="5 6" opacity="0.5"/>
      <ellipse cx="600" cy="488" rx="46" ry="8" fill="none" stroke="{t['gold']}" stroke-width="1.3" opacity="0">
        <animate attributeName="rx" values="46;106;46" dur="4.2s" repeatCount="indefinite"/>
        <animate attributeName="ry" values="8;18;8" dur="4.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.6;0.04;0.6" dur="4.2s" repeatCount="indefinite"/>
      </ellipse>
      <ellipse cx="556" cy="486" rx="22" ry="5" fill="{t['gold']}" opacity="0.16">
        <animate attributeName="opacity" values="0.28;0.08;0.28" dur="3.4s" repeatCount="indefinite"/>
      </ellipse>
      <ellipse cx="644" cy="486" rx="22" ry="5" fill="{t['gold']}" opacity="0.16">
        <animate attributeName="opacity" values="0.08;0.28;0.08" dur="3.4s" repeatCount="indefinite"/>
      </ellipse>

      <!-- Left Leg -->
      <g>
        <path d="M 564 298 L 590 298 L 580 386 L 552 386 Z" fill="{t['body_fill']}"/>
        <line x1="572" y1="308" x2="565" y2="376" stroke="{t['stage_bg']}" stroke-width="1.5" opacity="0.45"/>
        <path d="M 554 396 L 578 396 L 569 468 L 551 468 Z" fill="{t['body_mid']}"/>
        <line x1="564" y1="406" x2="559" y2="458" stroke="{t['stage_bg']}" stroke-width="1.2" opacity="0.45"/>
        <path d="M 547 468 L 571 468 L 574 481 C 574 484, 571 486, 566 486 L 537 486 C 534 486, 533 483, 535 480 Z" fill="{t['body_fill']}"/>
        <circle cx="566" cy="392" r="10.5" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="2.4"/>
        <circle cx="566" cy="392" r="4" fill="{t['gold']}"/>
        <circle cx="560" cy="468" r="6" fill="{t['stage_bg']}" stroke="{t['body_panel']}" stroke-width="2"/>
        <circle cx="560" cy="468" r="2.2" fill="{t['gold']}"/>
      </g>

      <!-- Right Leg -->
      <g>
        <path d="M 610 298 L 636 298 L 648 386 L 620 386 Z" fill="{t['body_fill']}"/>
        <line x1="628" y1="308" x2="635" y2="376" stroke="{t['stage_bg']}" stroke-width="1.5" opacity="0.45"/>
        <path d="M 622 396 L 646 396 L 649 468 L 631 468 Z" fill="{t['body_mid']}"/>
        <line x1="636" y1="406" x2="641" y2="458" stroke="{t['stage_bg']}" stroke-width="1.2" opacity="0.45"/>
        <path d="M 629 468 L 653 468 L 665 480 C 667 483, 666 486, 663 486 L 634 486 C 629 486, 626 484, 626 481 Z" fill="{t['body_fill']}"/>
        <circle cx="634" cy="392" r="10.5" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="2.4"/>
        <circle cx="634" cy="392" r="4" fill="{t['gold']}"/>
        <circle cx="640" cy="468" r="6" fill="{t['stage_bg']}" stroke="{t['body_panel']}" stroke-width="2"/>
        <circle cx="640" cy="468" r="2.2" fill="{t['gold']}"/>
      </g>

      <!-- Pelvis -->
      <path d="M 573 266 L 627 266 L 636 296 L 608 308 L 592 308 L 564 296 Z" fill="{t['body_mid']}"/>
      <circle cx="576" cy="292" r="7.5" fill="{t['stage_bg']}" stroke="{t['body_panel']}" stroke-width="2"/>
      <circle cx="576" cy="292" r="2.8" fill="{t['gold']}"/>
      <circle cx="624" cy="292" r="7.5" fill="{t['stage_bg']}" stroke="{t['body_panel']}" stroke-width="2"/>
      <circle cx="624" cy="292" r="2.8" fill="{t['gold']}"/>

      <!-- Upper Body (calm breathing motion) -->
      <g>
        <animateTransform attributeName="transform" type="translate"
          values="0 0; 0 -2.5; 0 0"
          keyTimes="0; 0.5; 1"
          calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1"
          dur="4.8s" repeatCount="indefinite"/>

        <rect x="582" y="242" width="36" height="26" rx="6" fill="{t['body_panel']}"/>
        <line x1="586" y1="255" x2="614" y2="255" stroke="{t['gold']}" stroke-width="1.6" stroke-linecap="round"/>

        <path d="M 552 156
                 C 554 146, 572 142, 600 142
                 C 628 142, 646 146, 648 156
                 L 634 238
                 C 632 246, 622 250, 600 250
                 C 578 250, 568 246, 566 238 Z"
              fill="{t['body_fill']}"/>
        <path d="M 564 162 L 600 176 L 636 162" fill="none" stroke="{t['stage_bg']}" stroke-width="1.4" opacity="0.4"/>
        <line x1="600" y1="176" x2="600" y2="236" stroke="{t['stage_bg']}" stroke-width="1.4" opacity="0.35"/>
        <polygon points="600,185 612,197 600,209 588,197" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="1.8"/>
        <circle cx="600" cy="197" r="3.4" fill="{t['gold_bright']}">
          <animate attributeName="opacity" values="0.65;1;0.65" dur="2.8s" repeatCount="indefinite"/>
        </circle>

        <rect x="590" y="128" width="20" height="17" rx="4" fill="{t['body_panel']}"/>
        <line x1="592" y1="136" x2="608" y2="136" stroke="{t['gold']}" stroke-width="1.5"/>

        <g>
          <path d="M 576 92
                   C 576 77, 586 70, 600 70
                   C 614 70, 624 77, 624 92
                   L 622 115
                   C 621 125, 612 131, 600 131
                   C 588 131, 579 125, 578 115 Z"
                fill="{t['body_fill']}"/>
          <rect x="579" y="92" width="42" height="18" rx="9" fill="{t['visor_bg']}" stroke="{t['gold']}" stroke-width="1.2" stroke-opacity="0.7"/>
          <rect x="586" y="99.5" width="12" height="3" rx="1.5" fill="{t['gold_bright']}">
            <animate attributeName="x" values="586;602;586" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" dur="3.6s" repeatCount="indefinite"/>
          </rect>
          <circle cx="600" cy="100" r="36" fill="none" stroke="{t['gold']}" stroke-width="1" stroke-dasharray="4 6" opacity="0.4">
            <animateTransform attributeName="transform" type="rotate" from="0 600 100" to="360 600 100" dur="30s" repeatCount="indefinite"/>
          </circle>
        </g>

        <!-- Left Arm -->
        <g transform="translate(546, 162)">
          <g>
            <animateTransform attributeName="transform" type="rotate" values="2 0 0; -2 0 0; 2 0 0" keyTimes="0; 0.5; 1" calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" dur="4.8s" repeatCount="indefinite"/>
            <path d="M -8 4 L 8 4 L -12 66 L -26 62 Z" fill="{t['body_mid']}"/>
            <path d="M -25 70 L -11 72 L -20 128 L -31 126 Z" fill="{t['body_fill']}"/>
            <g transform="translate(-26, 130)">
              <rect x="-6" y="0" width="12" height="13" rx="4" fill="{t['body_mid']}"/>
              <line x1="6" y1="6" x2="11" y2="14" stroke="{t['body_fill']}" stroke-width="2.4" stroke-linecap="round"/>
              <line x1="3" y1="12" x2="4" y2="23" stroke="{t['body_fill']}" stroke-width="2.2" stroke-linecap="round"/>
              <line x1="0" y1="12" x2="0" y2="25" stroke="{t['body_fill']}" stroke-width="2.2" stroke-linecap="round"/>
              <line x1="-3" y1="12" x2="-4" y2="23" stroke="{t['body_fill']}" stroke-width="2.1" stroke-linecap="round"/>
              <line x1="-6" y1="11" x2="-8" y2="19" stroke="{t['body_fill']}" stroke-width="1.9" stroke-linecap="round"/>
            </g>
            <circle cx="-26" cy="127" r="4.8" fill="{t['stage_bg']}" stroke="{t['body_panel']}" stroke-width="1.8"/>
            <circle cx="-26" cy="127" r="1.8" fill="{t['gold']}"/>
            <circle cx="-19" cy="67" r="7.5" fill="{t['stage_bg']}" stroke="{t['body_panel']}" stroke-width="2"/>
            <circle cx="-19" cy="67" r="2.5" fill="{t['gold']}"/>
          </g>
          <circle cx="0" cy="0" r="10" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="2.2"/>
          <circle cx="0" cy="0" r="3.6" fill="{t['gold']}"/>
        </g>

        <!-- Right Arm -->
        <g transform="translate(654, 162)">
          <g>
            <animateTransform attributeName="transform" type="rotate" values="-2.5 0 0; 2.5 0 0; -2.5 0 0" keyTimes="0; 0.5; 1" calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" dur="4.8s" repeatCount="indefinite"/>
            <path d="M -8 4 L 8 4 L 38 56 L 24 62 Z" fill="{t['body_mid']}"/>
            <path d="M 26 66 L 40 60 L 76 116 L 64 122 Z" fill="{t['body_fill']}"/>
            <g transform="translate(72, 126) rotate(-24)">
              <rect x="-6" y="0" width="13" height="13" rx="4" fill="{t['body_mid']}"/>
              <line x1="-6" y1="6" x2="-12" y2="14" stroke="{t['gold']}" stroke-width="2.4" stroke-linecap="round"/>
              <line x1="-3" y1="12" x2="-4" y2="24" stroke="{t['body_fill']}" stroke-width="2.2" stroke-linecap="round"/>
              <line x1="0" y1="12" x2="0" y2="26" stroke="{t['body_fill']}" stroke-width="2.2" stroke-linecap="round"/>
              <line x1="3.5" y1="12" x2="4.5" y2="24" stroke="{t['body_fill']}" stroke-width="2.1" stroke-linecap="round"/>
              <line x1="6.5" y1="11" x2="8.5" y2="20" stroke="{t['body_fill']}" stroke-width="1.9" stroke-linecap="round"/>
            </g>
            <circle cx="32" cy="60" r="8.5" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="2.4"/>
            <circle cx="32" cy="60" r="3.2" fill="{t['gold']}"/>
            <circle cx="70" cy="119" r="5" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="1.8"/>
          </g>
          <circle cx="0" cy="0" r="10" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="2.2"/>
          <circle cx="0" cy="0" r="3.6" fill="{t['gold']}"/>
        </g>
      </g>

      <!-- Hand Magnification Loupe -->
      <g>
        <circle cx="732" cy="298" r="24" fill="{t['gold']}" fill-opacity="0.06" stroke="{t['gold']}" stroke-width="1.5" stroke-dasharray="4 3"/>
        <circle cx="732" cy="298" r="24" fill="none" stroke="{t['gold_bright']}" stroke-width="1" opacity="0.5">
          <animate attributeName="r" values="24;31;24" dur="3.6s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.55;0;0.55" dur="3.6s" repeatCount="indefinite"/>
        </circle>
      </g>

      <!-- Anatomical Target Anchor Reticles -->
      <circle cx="572" cy="102" r="4.2" fill="{t['gold_bright']}" stroke="{t['stage_bg']}" stroke-width="1.4"/>
      <circle cx="695" cy="217" r="4.2" fill="{t['gold_bright']}" stroke="{t['stage_bg']}" stroke-width="1.4"/>
      <circle cx="554" cy="392" r="4.2" fill="{t['gold_bright']}" stroke="{t['stage_bg']}" stroke-width="1.4"/>
    </g>
    '''

    card_01 = pillar_card(
        x=20, y=26, w=384, h=198,
        title="Planning",
        lines=["Task &amp; motion planning,", "embodied reasoning, and", "predictive world models."],
        stage_inner=stage_art_planning(t),
        clip_id=f"rh-c1-{theme_name}",
        anchor_side="right", anchor_y=102,
    )
    card_02 = pillar_card(
        x=796, y=26, w=384, h=198,
        title="Manipulation",
        lines=["Generalist, mobile, and", "bimanual manipulation", "in open-world scenes."],
        stage_inner=stage_art_manipulation(t),
        clip_id=f"rh-c2-{theme_name}",
        anchor_side="left", anchor_y=122,
    )
    card_03 = pillar_card(
        x=20, y=270, w=384, h=198,
        title="Locomotion",
        lines=["Whole-body control,", "agile bipedal gait, and", "sim-to-real transfer."],
        stage_inner=stage_art_locomotion(t, f"rh-loco-{theme_name}"),
        clip_id=f"rh-c3-{theme_name}",
        anchor_side="right", anchor_y=358,
    )
    card_04 = pillar_card(
        x=796, y=270, w=384, h=198,
        title="Dexterity",
        lines=["Multi-finger grasping,", "in-hand manipulation,", "and tactile force control."],
        stage_inner=stage_art_dexterous(t),
        clip_id=f"rh-c4-{theme_name}",
        anchor_side="left", anchor_y=346,
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 512" width="1200" height="512" role="img" aria-label="CAPTAIN Robotics Four Research Pillars: Planning, Manipulation, Locomotion, and Dexterity">
  <defs>
    <linearGradient id="rh-bg-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>
    <linearGradient id="rh-card-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['card_bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg_bot']}"/>
    </linearGradient>
    <linearGradient id="rh-gold-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['gold_bright']}"/>
      <stop offset="100%" stop-color="{t['gold']}"/>
    </linearGradient>
    <pattern id="rh-grid-{theme_name}" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t['grid']}" stroke-width="0.65"/>
      <circle cx="0" cy="0" r="0.8" fill="{t['grid_dot']}"/>
    </pattern>
    <pattern id="rh-sgrid-{theme_name}" width="14" height="14" patternUnits="userSpaceOnUse">
      <path d="M 14 0 L 0 0 0 14" fill="none" stroke="{t['grid']}" stroke-width="0.6"/>
    </pattern>
    <radialGradient id="rh-mask-g-{theme_name}" cx="50%" cy="50%" r="46%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.95"/>
      <stop offset="66%" stop-color="#ffffff" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.05"/>
    </radialGradient>
    <mask id="rh-grid-mask-{theme_name}">
      <rect x="0" y="0" width="1200" height="512" fill="url(#rh-mask-g-{theme_name})"/>
    </mask>
    <clipPath id="rh-clip-{theme_name}"><rect x="0.5" y="0.5" width="1199" height="511" rx="16"/></clipPath>
    <clipPath id="rh-c1-{theme_name}"><rect x="244" y="40" width="146" height="170" rx="10"/></clipPath>
    <clipPath id="rh-c2-{theme_name}"><rect x="1020" y="40" width="146" height="170" rx="10"/></clipPath>
    <clipPath id="rh-c3-{theme_name}"><rect x="244" y="284" width="146" height="170" rx="10"/></clipPath>
    <clipPath id="rh-c4-{theme_name}"><rect x="1020" y="284" width="146" height="170" rx="10"/></clipPath>
  </defs>

  <g clip-path="url(#rh-clip-{theme_name})">
    <rect x="0" y="0" width="1200" height="512" fill="url(#rh-bg-{theme_name})"/>
    <rect x="0" y="0" width="1200" height="512" fill="url(#rh-grid-{theme_name})" mask="url(#rh-grid-mask-{theme_name})"/>

    <g>
      {leader_svg(lead_plan, 3.8, 0.0)}
      {leader_svg(lead_manip, 4.0, 0.5)}
      {leader_svg(lead_loco, 3.6, 1.0)}
      {leader_svg(lead_dex, 3.8, 1.4)}
    </g>

    {humanoid}

    {card_01}
    {card_02}
    {card_03}
    {card_04}

    <text x="600" y="494" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="{t['ink_subtle']}" letter-spacing="1.6">HUMANOID EMBODIMENT<tspan dx="12">·</tspan><tspan dx="12">FROM HIGH-LEVEL REASONING TO TACTILE DEXTERITY</tspan></text>
  </g>

  <rect x="0.5" y="0.5" width="1199" height="511" rx="16" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    cr_data = json.loads(CR_DATA_PATH.read_text(encoding="utf-8"))

    for theme in ("light", "dark"):
        (ASSETS_DIR / f"hero-{theme}.svg").write_text(build_hero(theme, cr_data), encoding="utf-8")
        (ASSETS_DIR / f"research-humanoid-{theme}.svg").write_text(build_research_humanoid(theme), encoding="utf-8")

    for svg_file in sorted(ASSETS_DIR.glob("*.svg")):
        ET.fromstring(svg_file.read_text(encoding="utf-8"))
    print(f"Generated & XML-verified streamlined SVGs in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
