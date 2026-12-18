#!/usr/bin/env python3
"""
Generate the complete CAPTAIN Robotics animated SVG design system
for GitHub Organization Profile (.github/profile/README.md).

Produces crisp, zero-JS, native SMIL-animated light & dark SVGs:
  - hero-{light,dark}.svg                  (1200 x 350)  CR logo with 10-tooth CNC spur gear
  - telemetry-{light,dark}.svg             (1200 x 84)   Auto-synced org telemetry bar
  - research-humanoid-{light,dark}.svg     (1200 x 560)  Humanoid robot + 4 animated pillar viewports
  - card-{planning,manipulation,locomotion,dexterous}-{light,dark}.svg (588 x 216)
"""

from __future__ import annotations

import json
import math
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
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
        "pill_bg": "#F1F5F9",
        "pill_border": "#DCE4EE",
        "green": "#10B981",
        "green_ring": "#34D399",
        "footer_bg": "#F8FAFC",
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
        "pill_bg": "#161E2E",
        "pill_border": "#263248",
        "green": "#34D399",
        "green_ring": "#6EE7B7",
        "footer_bg": "#0B0F16",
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
    """Build an authentic CNC involute-proportioned spur gear (50/50 pitch ratio, meaty body)."""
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
# Reusable Animated Kinematic Stage Drawings (canonical 196 x 154 space: x=0..196, y=0..154)
# Can be placed cleanly inside BOTH standalone cards AND the unified Humanoid diagram!
# =============================================================================

def stage_art_planning(t: dict, uid: str) -> str:
    path_d = "M 26 132 C 52 130, 62 104, 84 86 C 106 68, 116 34, 170 18"
    return f'''
    <rect x="32" y="30" width="44" height="34" rx="5" fill="{t['obs_fill']}" stroke="{t['obs_stroke']}" stroke-width="1.3"/>
    <line x1="40" y1="38" x2="68" y2="56" stroke="{t['obs_stroke']}" stroke-width="0.9" opacity="0.65"/>
    <line x1="40" y1="56" x2="68" y2="38" stroke="{t['obs_stroke']}" stroke-width="0.9" opacity="0.65"/>

    <rect x="118" y="80" width="52" height="42" rx="5" fill="{t['obs_fill']}" stroke="{t['obs_stroke']}" stroke-width="1.3"/>
    <line x1="126" y1="88" x2="162" y2="114" stroke="{t['obs_stroke']}" stroke-width="0.9" opacity="0.65"/>
    <line x1="126" y1="114" x2="162" y2="88" stroke="{t['obs_stroke']}" stroke-width="0.9" opacity="0.65"/>

    <g stroke="{t['ink_faint']}" stroke-width="1.15" stroke-opacity="0.55" fill="none">
      <path d="M 26 132 L 48 96 L 32 78"/>
      <path d="M 48 96 L 84 86 L 96 120 L 112 130"/>
      <path d="M 84 86 L 94 46 L 124 28"/>
      <path d="M 94 46 L 90 14 L 130 10"/>
      <path d="M 96 120 L 72 140"/>
      <path d="M 124 28 L 150 52 L 176 46"/>
    </g>
    <g fill="{t['ink_faint']}" opacity="0.72">
      <circle cx="48" cy="96" r="2.2"/><circle cx="32" cy="78" r="1.8"/>
      <circle cx="84" cy="86" r="2.5"/><circle cx="96" cy="120" r="2"/>
      <circle cx="94" cy="46" r="2.2"/><circle cx="124" cy="28" r="2.2"/>
      <circle cx="90" cy="14" r="1.8"/><circle cx="150" cy="52" r="1.8"/>
    </g>

    <path d="{path_d}" fill="none" stroke="{t['gold']}" stroke-width="2.6" stroke-opacity="0.34" stroke-linecap="round"/>
    <path d="{path_d}" fill="none" stroke="{t['gold_bright']}" stroke-width="2.8" stroke-linecap="round" stroke-dasharray="48 180" stroke-dashoffset="228">
      <animate attributeName="stroke-dashoffset" from="228" to="0" dur="4.2s" repeatCount="indefinite"/>
    </path>

    <circle cx="26" cy="132" r="5.2" fill="{t['ink']}"/><circle cx="26" cy="132" r="2.2" fill="{t['stage_bg']}"/>
    <text x="14" y="148" font-family="{FONT_MONO}" font-size="10" fill="{t['ink_subtle']}">q₀</text>

    <circle cx="170" cy="18" r="5.5" fill="none" stroke="{t['gold']}" stroke-width="1.6">
      <animate attributeName="r" values="6;15;6" dur="4.2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.82;0.05;0.82" dur="4.2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="170" cy="18" r="5" fill="{t['gold']}"/>
    <text x="172" y="34" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t['gold']}">q*</text>

    <circle r="4.2" fill="{t['gold_bright']}" stroke="{t['stage_bg']}" stroke-width="1.3" opacity="0">
      <set attributeName="opacity" to="1" begin="0s"/>
      <animateMotion dur="4.2s" repeatCount="indefinite" path="{path_d}"/>
    </circle>
    '''


def stage_art_manipulation(t: dict, uid: str) -> str:
    return f'''
    <line x1="12" y1="132" x2="184" y2="132" stroke="{t['ink_faint']}" stroke-width="1.4"/>
    <line x1="115" y1="132" x2="115" y2="138" stroke="{t['gold']}" stroke-width="1.4"/>
    <line x1="155" y1="132" x2="155" y2="138" stroke="{t['gold']}" stroke-width="1.4"/>

    <path d="M 46 38 A 92 92 0 0 1 164 98" fill="none" stroke="{t['gold']}" stroke-width="1.1" stroke-dasharray="3 5" opacity="0.48"/>

    <g>
      <rect x="125" y="112" width="20" height="20" rx="3" fill="{t['gold_soft']}" stroke="{t['gold']}" stroke-width="2"/>
      <circle cx="135" cy="122" r="2.4" fill="{t['gold']}"/>
      <rect x="121" y="108" width="28" height="28" rx="5" fill="none" stroke="{t['gold']}" stroke-width="1.1" opacity="0">
        <animate attributeName="opacity" values="0;0.65;0" keyTimes="0;0.5;1" dur="5.2s" repeatCount="indefinite"/>
      </rect>
    </g>

    <path d="M 26 132 L 32 116 L 60 116 L 66 132 Z" fill="{t['ink']}"/>

    <g transform="translate(46, 116)">
      <g>
        <animateTransform attributeName="transform" type="rotate"
          values="-6 0 0; 10 0 0; -6 0 0"
          keyTimes="0; 0.5; 1"
          calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1"
          dur="5.2s" repeatCount="indefinite"/>
        <line x1="0" y1="0" x2="34" y2="-56" stroke="{t['ink']}" stroke-width="10.5" stroke-linecap="round"/>
        <line x1="0" y1="0" x2="34" y2="-56" stroke="{t['stage_bg']}" stroke-width="2.2" stroke-linecap="round" opacity="0.7"/>
        <g transform="translate(34, -56)">
          <g>
            <animateTransform attributeName="transform" type="rotate"
              values="4 0 0; 8 0 0; 4 0 0"
              keyTimes="0; 0.5; 1"
              calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1"
              dur="5.2s" repeatCount="indefinite"/>
            <line x1="0" y1="0" x2="54" y2="18" stroke="{t['ink']}" stroke-width="8.5" stroke-linecap="round"/>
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
                  <path d="M -11 9 L -11 22 L -8 24" fill="none" stroke="{t['gold']}" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>
                  <animateTransform attributeName="transform" type="translate" values="-2.5 0; 1.2 0; -2.5 0" keyTimes="0; 0.5; 1" calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" dur="5.2s" repeatCount="indefinite"/>
                </g>
                <g>
                  <path d="M 11 9 L 11 22 L 8 24" fill="none" stroke="{t['gold']}" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>
                  <animateTransform attributeName="transform" type="translate" values="2.5 0; -1.2 0; 2.5 0" keyTimes="0; 0.5; 1" calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" dur="5.2s" repeatCount="indefinite"/>
                </g>
              </g>
              <circle cx="0" cy="0" r="5.2" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="2.3"/>
            </g>
          </g>
          <circle cx="0" cy="0" r="6.8" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="2.5"/>
          <circle cx="0" cy="0" r="2.3" fill="{t['gold']}"/>
        </g>
      </g>
      <circle cx="0" cy="0" r="7.2" fill="{t['stage_bg']}" stroke="{t['ink']}" stroke-width="2.6"/>
      <circle cx="0" cy="0" r="2.6" fill="{t['gold']}"/>
    </g>
    '''


def stage_art_locomotion(t: dict, uid: str) -> str:
    period, y0, amp1, amp2 = 84.0, 68.0, 32.0, 26.0

    def wave_path(phase: float, amp: float, x_start: float = 12.0, periods: int = 3) -> str:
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
    w_right_area = w_right + f" L {12.0 + 3*period:.1f} {y0:.1f} L 12.0 {y0:.1f} Z"
    frac0 = (98.0 - 12.0) / period
    vals_l, vals_r = [], []
    for i in range(25):
        u = i / 24.0
        ang_l = 2.0 * math.pi * (frac0 + u)
        ang_r = ang_l + math.pi
        vals_l.append(f"{y0 - amp1 * (0.85 * math.sin(ang_l) + 0.15 * math.sin(2.0 * ang_l)):.1f}")
        vals_r.append(f"{y0 - amp2 * (0.85 * math.sin(ang_r) + 0.15 * math.sin(2.0 * ang_r)):.1f}")

    return f'''
    <defs><clipPath id="wclip-{uid}"><rect x="12" y="10" width="172" height="114"/></clipPath></defs>
    <line x1="12" y1="{y0:.0f}" x2="184" y2="{y0:.0f}" stroke="{t['grid_dot']}" stroke-width="1.1" stroke-dasharray="3 4"/>
    <line x1="98" y1="12" x2="98" y2="122" stroke="{t['gold']}" stroke-width="1.1" stroke-opacity="0.4" stroke-dasharray="2 3"/>

    <g clip-path="url(#wclip-{uid})">
      <g>
        <path d="{w_right_area}" fill="{t['gold']}" opacity="0.09"/>
        <path d="{w_left}" fill="none" stroke="{t['ink']}" stroke-width="2.5" stroke-linecap="round"/>
        <path d="{w_right}" fill="none" stroke="{t['gold_bright']}" stroke-width="2.5" stroke-linecap="round"/>
        <animateTransform attributeName="transform" type="translate" from="0 0" to="-{period:.1f} 0" dur="3.4s" repeatCount="indefinite"/>
      </g>
    </g>

    <circle cx="98" cy="{vals_l[0]}" r="4.6" fill="{t['ink']}" stroke="{t['stage_bg']}" stroke-width="1.6">
      <animate attributeName="cy" values="{';'.join(vals_l)}" dur="3.4s" repeatCount="indefinite"/>
    </circle>
    <circle cx="98" cy="{vals_r[0]}" r="4.6" fill="{t['gold_bright']}" stroke="{t['stage_bg']}" stroke-width="1.6">
      <animate attributeName="cy" values="{';'.join(vals_r)}" dur="3.4s" repeatCount="indefinite"/>
    </circle>

    <g transform="translate(16, 134)">
      <text x="0" y="9" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{t['ink_subtle']}">L</text>
      <rect x="14" y="2" width="60" height="6.5" rx="3.2" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="0.9"/>
      <rect x="14" y="2" width="60" height="6.5" rx="3.2" fill="{t['ink']}">
        <animate attributeName="opacity" values="0.9;0.15;0.9" dur="3.4s" repeatCount="indefinite"/>
      </rect>
      <text x="90" y="9" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{t['gold']}">R</text>
      <rect x="104" y="2" width="60" height="6.5" rx="3.2" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="0.9"/>
      <rect x="104" y="2" width="60" height="6.5" rx="3.2" fill="{t['gold']}">
        <animate attributeName="opacity" values="0.15;0.9;0.15" dur="3.4s" repeatCount="indefinite"/>
      </rect>
    </g>
    '''


def build_anthropomorphic_hand_svg(
    t: dict,
    cx: float,
    cy: float,
    scale: float = 1.0,
    animated: bool = True,
) -> str:
    """Sleek 5-finger anthropomorphic robotic dexterous hand (thumb + 4 natural fingers)."""

    def finger_chain(
        bx: float,
        by: float,
        base_deg: float,
        seg1: float,
        seg2: float,
        seg3: float,
        width: float,
        flex1: float,
        flex2: float,
        begin_s: float,
    ) -> str:
        anim1 = (
            f'<animateTransform attributeName="transform" type="rotate" '
            f'values="{base_deg:.1f} 0 0; {base_deg + flex1:.1f} 0 0; {base_deg:.1f} 0 0" '
            f'keyTimes="0; 0.45; 1" calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" '
            f'dur="4.8s" begin="{begin_s:.2f}s" repeatCount="indefinite"/>'
            if animated
            else ""
        )
        anim2 = (
            f'<animateTransform attributeName="transform" type="rotate" '
            f'values="0 0 0; {flex2:.1f} 0 0; 0 0 0" '
            f'keyTimes="0; 0.45; 1" calcMode="spline" keySplines="0.42 0 0.58 1; 0.42 0 0.58 1" '
            f'dur="4.8s" begin="{begin_s:.2f}s" repeatCount="indefinite"/>'
            if animated
            else ""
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
                <circle cx="0" cy="0" r="{w2 * 0.28:.1f}" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="1.15"/>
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
              <circle cx="0" cy="0" r="{w1 * 0.30:.1f}" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="1.25"/>
            </g>
          </g>
          <circle cx="0" cy="0" r="{w1 * 0.35:.1f}" fill="{t['stage_bg']}" stroke="{t['gold']}" stroke-width="1.35"/>
        </g>'''

    thumb = finger_chain(-25.5, 18.0, -48.0, 22.0, 17.5, 0.0, 9.2, 12.0, 10.0, 0.00)
    index_f = finger_chain(-18.5, -10.0, -7.5, 24.0, 16.5, 12.0, 8.2, 6.0, 5.5, 0.18)
    middle_f = finger_chain(-4.0, -13.5, -0.5, 27.0, 18.0, 13.0, 8.5, 5.5, 5.0, 0.34)
    ring_f = finger_chain(10.5, -10.5, 6.0, 24.0, 16.5, 11.5, 8.0, 6.5, 6.0, 0.50)
    pinky_f = finger_chain(23.5, -3.5, 14.0, 18.5, 13.0, 9.5, 7.2, 8.0, 7.0, 0.66)

    tactile_halo = (
        f'''
      <circle cx="-4" cy="-64" r="14" fill="none" stroke="{t['gold']}" stroke-width="1" opacity="0">
        <animate attributeName="r" values="8;26;8" dur="4.8s" begin="0.3s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.5;0;0.5" dur="4.8s" begin="0.3s" repeatCount="indefinite"/>
      </circle>'''
        if animated
        else ""
    )

    return f'''
    <g transform="translate({cx:.1f}, {cy:.1f}) scale({scale:.3f})">
      {tactile_halo}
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


def stage_art_dexterous(t: dict, uid: str) -> str:
    return build_anthropomorphic_hand_svg(t, cx=104.0, cy=90.0, scale=1.08, animated=True)


# =============================================================================
# 1. Hero Banner (1200 x 350)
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

    cx_ret, cy_ret = 204.0, 146.0
    scale = 0.305
    tx = cx_ret - 511.0 * scale
    ty = cy_ret - 511.0 * scale

    ticks = []
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        r1 = 116 if deg % 90 == 0 else (120 if deg % 45 == 0 else 123)
        r2 = 128
        x1, y1 = cx_ret + r1 * math.cos(rad), cy_ret + r1 * math.sin(rad)
        x2, y2 = cx_ret + r2 * math.cos(rad), cy_ret + r2 * math.sin(rad)
        stroke = t["gold"] if deg % 90 == 0 else t["grid_dot"]
        sw = 1.5 if deg % 90 == 0 else 0.9
        ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}" stroke-opacity="0.78"/>'
        )
    ticks_svg = "\n      ".join(ticks)

    traj_d = "M 1004 274 C 1036 236, 1054 176, 1094 134 C 1126 101, 1152 84, 1184 54"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 350" width="1200" height="350" role="img" aria-label="CAPTAIN Robotics — Embodied AI and Robotics Group, Wuhan University">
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
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="0.85"/>
      <stop offset="28%" stop-color="{t['divider']}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{t['divider']}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="grid-mask-grad-{theme_name}" cx="78%" cy="42%" r="68%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.92"/>
      <stop offset="62%" stop-color="#ffffff" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.12"/>
    </radialGradient>
    <mask id="grid-fade-{theme_name}">
      <rect x="0" y="0" width="1200" height="292" fill="url(#grid-mask-grad-{theme_name})"/>
    </mask>
    <pattern id="bp-grid-{theme_name}" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t['grid']}" stroke-width="0.7"/>
      <circle cx="0" cy="0" r="0.9" fill="{t['grid_dot']}"/>
    </pattern>
    <clipPath id="hero-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="1199" height="349" rx="16"/>
    </clipPath>
  </defs>

  <g clip-path="url(#hero-clip-{theme_name})">
    <rect x="0" y="0" width="1200" height="350" fill="url(#bg-{theme_name})"/>
    <rect x="0" y="0" width="1200" height="292" fill="url(#bp-grid-{theme_name})" mask="url(#grid-fade-{theme_name})"/>

    <g stroke="{t['grid_dot']}" stroke-width="1" fill="none" opacity="0.85">
      <path d="M 18 28 L 18 18 L 28 18"/>
      <path d="M 1182 28 L 1182 18 L 1172 18"/>
      <line x1="1156" y1="34" x2="1168" y2="34"/>
      <line x1="1162" y1="28" x2="1162" y2="40"/>
    </g>

    <g opacity="0.88">
      <circle cx="1138" cy="158" r="134" fill="none" stroke="{t['divider']}" stroke-width="1" stroke-dasharray="4 7"/>
      <circle cx="1138" cy="158" r="86" fill="none" stroke="{t['divider']}" stroke-width="0.8" stroke-dasharray="2 6"/>
      <line x1="1094" y1="120" x2="1094" y2="148" stroke="{t['grid_dot']}" stroke-width="0.9"/>
      <line x1="1080" y1="134" x2="1108" y2="134" stroke="{t['grid_dot']}" stroke-width="0.9"/>
      <circle cx="1094" cy="134" r="3" fill="none" stroke="{t['gold']}" stroke-width="1.2" opacity="0.75"/>
      <text x="1104" y="149" font-family="{FONT_MONO}" font-size="9" fill="{t['ink_faint']}" letter-spacing="1">SE(3)</text>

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

    <g>
      <g transform="translate({cx_ret:.0f}, {cy_ret:.0f})">
        <g>
          <circle cx="0" cy="0" r="134" fill="none" stroke="{t['divider']}" stroke-width="1" stroke-dasharray="6 8"/>
          <circle cx="0" cy="0" r="134" fill="none" stroke="{t['gold']}" stroke-width="1.5" stroke-dasharray="24 818" stroke-linecap="round" opacity="0.78"/>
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

    <line x1="384" y1="46" x2="384" y2="246" stroke="{t['divider']}" stroke-width="1"/>
    <rect x="381.5" y="143.5" width="5" height="5" transform="rotate(45 384 146)" fill="{t['gold']}"/>

    <g>
      <rect x="424" y="75" width="6" height="6" rx="1" fill="{t['gold']}"/>
      <text x="440" y="82" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t['ink_subtle']}" letter-spacing="2.2">WUHAN UNIVERSITY<tspan dx="10" fill="{t['ink_faint']}">·</tspan><tspan dx="10">SCHOOL OF ARTIFICIAL INTELLIGENCE</tspan></text>

      <text x="422" y="150" font-family="{FONT_SANS}" font-size="52" font-weight="800" fill="{t['ink']}" letter-spacing="1.2">CAPTAIN<tspan font-weight="300" fill="{t['ink_mid']}" dx="14" letter-spacing="4">ROBOTICS</tspan></text>

      <rect x="424" y="170" width="64" height="3" rx="1.5" fill="url(#gold-grad-{theme_name})"/>
      <line x1="496" y1="171.5" x2="980" y2="171.5" stroke="url(#rule-fade-{theme_name})" stroke-width="1"/>

      <text x="424" y="210" font-family="{FONT_SANS}" font-size="18" font-weight="400" fill="{t['ink_mid']}">Generalizable, physically grounded intelligence for real-world robots.</text>
      <text x="424" y="239" font-family="{FONT_MONO}" font-size="12" fill="{t['ink_subtle']}" letter-spacing="0.8">Embodied AI &amp; Robotics Group<tspan dx="10" fill="{t['ink_faint']}">//</tspan><tspan dx="10">CAPTAIN Lab</tspan></text>
    </g>

    <rect x="0" y="292" width="1200" height="58" fill="{t['footer_bg']}"/>
    <line x1="0" y1="292" x2="1200" y2="292" stroke="{t['divider']}" stroke-width="1"/>

    <g transform="translate(40, 321)">
      <circle cx="0" cy="0" r="4" fill="{t['green']}"/>
      <circle cx="0" cy="0" r="4" fill="none" stroke="{t['green_ring']}" stroke-width="1.5" opacity="0.7">
        <animate attributeName="r" values="4;11;4" dur="2.8s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.75;0;0.75" dur="2.8s" repeatCount="indefinite"/>
      </circle>
    </g>
    <text x="56" y="325" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t['ink_mid']}" letter-spacing="1.6">OPEN RESEARCH</text>

    <text x="306" y="325" font-family="{FONT_MONO}" font-size="11" fill="{t['ink_subtle']}" letter-spacing="1.2">
      <tspan fill="{t['gold']}" font-weight="700">01</tspan><tspan dx="5">PLANNING</tspan>
      <tspan dx="22" fill="{t['ink_faint']}">·</tspan>
      <tspan dx="22" fill="{t['gold']}" font-weight="700">02</tspan><tspan dx="5">MANIPULATION</tspan>
      <tspan dx="22" fill="{t['ink_faint']}">·</tspan>
      <tspan dx="22" fill="{t['gold']}" font-weight="700">03</tspan><tspan dx="5">LOCOMOTION</tspan>
      <tspan dx="22" fill="{t['ink_faint']}">·</tspan>
      <tspan dx="22" fill="{t['gold']}" font-weight="700">04</tspan><tspan dx="5">DEXTERITY</tspan>
    </text>

    <rect x="1048" y="308" width="118" height="26" rx="13" fill="{t['gold_soft']}" stroke="{t['gold_border']}" stroke-width="1"/>
    <text x="1107" y="325" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t['gold']}" letter-spacing="1.4">SIM → REAL</text>
  </g>

  <rect x="0.5" y="0.5" width="1199" height="349" rx="16" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


# =============================================================================
# 2. Unified Humanoid 4-Pillar Architecture Diagram (1200 x 560)
#    Every single card has its own clean typography (NO bottom pills!) + live animated viewport!
# =============================================================================

def build_research_humanoid(theme_name: str) -> str:
    t = THEMES[theme_name]

    def pillar_card(
        x: float,
        y: float,
        w: float,
        h: float,
        idx: str,
        eyebrow: str,
        title: str,
        lines: list[str],
        stage_tag: str,
        stage_inner: str,
        clip_id: str,
        anchor_side: str,
        anchor_y: float,
    ) -> str:
        port_x = x + w if anchor_side == "right" else x
        # Viewport on right side of card: 138 x 162 inset box
        vx = x + w - 152
        vy = y + 15
        vw, vh = 138, h - 30
        # Map canonical 196 x 154 stage into 138 x 136 (below 20px micro-header)
        s = 0.68
        ox = vx + (vw - 196 * s) / 2.0
        oy = vy + 22 + (vh - 26 - 154 * s) / 2.0

        desc_svgs = []
        for li, line in enumerate(lines):
            desc_svgs.append(
                f'<text x="{x + 22:.0f}" y="{y + 114 + li * 20:.0f}" font-family="{FONT_SANS}" font-size="13" fill="{t["ink_muted"]}">{line}</text>'
            )

        return f'''
    <g>
      <rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="14" fill="url(#rh-card-{theme_name})" stroke="{t['border']}" stroke-width="1"/>

      <!-- Left clean editorial typography (no cluttered pill badges) -->
      <text x="{x + 22:.0f}" y="{y + 38:.0f}" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['gold']}" letter-spacing="1.4">{idx}<tspan dx="6" fill="{t['ink_faint']}" font-weight="400">//</tspan><tspan dx="6" fill="{t['ink_subtle']}" font-weight="600">{eyebrow}</tspan></text>
      <text x="{x + 22:.0f}" y="{y + 74:.0f}" font-family="{FONT_SANS}" font-size="23" font-weight="700" fill="{t['ink']}" letter-spacing="-0.2">{title}</text>
      <line x1="{x + 22:.0f}" y1="{y + 88:.0f}" x2="{x + 52:.0f}" y2="{y + 88:.0f}" stroke="{t['gold']}" stroke-width="2" stroke-linecap="round"/>
      {"".join(desc_svgs)}

      <!-- Right live animated kinematic viewport -->
      <rect x="{vx:.0f}" y="{vy:.0f}" width="{vw:.0f}" height="{vh:.0f}" rx="10" fill="{t['stage_bg']}" stroke="{t['stage_border']}" stroke-width="1"/>
      <g clip-path="url(#{clip_id})">
        <rect x="{vx:.0f}" y="{vy:.0f}" width="{vw:.0f}" height="{vh:.0f}" fill="url(#rh-sgrid-{theme_name})" opacity="0.9"/>
        <text x="{vx + 10:.0f}" y="{vy + 16:.0f}" font-family="{FONT_MONO}" font-size="8.2" font-weight="600" fill="{t['ink_faint']}" letter-spacing="1">{stage_tag}</text>
        <g transform="translate({ox:.2f}, {oy:.2f}) scale({s:.4f})">
          {stage_inner}
        </g>
      </g>

      <!-- Leader connector port -->
      <circle cx="{port_x:.0f}" cy="{anchor_y:.0f}" r="4.2" fill="{t['card_bg']}" stroke="{t['gold']}" stroke-width="1.8"/>
    </g>'''

    # 4 Cards: Left x=20..398 (w=378), Right x=802..1180 (w=378), h=192
    # Center humanoid shifted dx=-8 (centered at x=592) so both sides have generous leader margins!
    dx = -8.0

    # Strictly non-crossing leader paths aligned to exact humanoid anatomical joint centers
    lead_plan = f"M 398 132 L 470 132 L 500 102 L {572 + dx:.0f} 102"
    lead_manip = f"M 802 152 L 750 152 L {695 + dx:.0f} 217"
    lead_loco = f"M 398 392 L {554 + dx:.0f} 392"
    lead_dex = f"M 802 384 L 772 384 L {748 + dx:.0f} 316"

    def leader_svg(d: str, dur: float, begin: float) -> str:
        return f'''
      <path d="{d}" fill="none" stroke="{t['ink_faint']}" stroke-width="1.2" stroke-dasharray="4 4" opacity="0.65"/>
      <path d="{d}" fill="none" stroke="url(#rh-gold-{theme_name})" stroke-width="1.8" stroke-linecap="round" stroke-dasharray="26 260" stroke-dashoffset="286">
        <animate attributeName="stroke-dashoffset" from="286" to="0" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>
      </path>
      <circle r="3" fill="{t['gold_bright']}" opacity="0">
        <set attributeName="opacity" to="1" begin="{begin:.1f}s"/>
        <animateMotion dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite" path="{d}"/>
      </circle>'''

    humanoid = f'''
    <g id="humanoid-robot-{theme_name}" transform="translate({dx:.0f}, 0)">
      <line x1="600" y1="54" x2="600" y2="510" stroke="{t['grid']}" stroke-width="1" stroke-dasharray="3 5"/>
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

        <!-- Head / Optical Visor -->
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
      <circle cx="572" cy="102" r="4" fill="{t['gold_bright']}" stroke="{t['stage_bg']}" stroke-width="1.4"/>
      <circle cx="695" cy="217" r="4" fill="{t['gold_bright']}" stroke="{t['stage_bg']}" stroke-width="1.4"/>
      <circle cx="554" cy="392" r="4" fill="{t['gold_bright']}" stroke="{t['stage_bg']}" stroke-width="1.4"/>
    </g>
    '''

    card_01 = pillar_card(
        x=20, y=54, w=378, h=192,
        idx="01", eyebrow="COGNITION", title="Planning",
        lines=["Task &amp; motion planning,", "embodied reasoning, and", "predictive world models."],
        stage_tag="PLANNER // RRT*",
        stage_inner=stage_art_planning(t, f"rh-plan-{theme_name}"),
        clip_id=f"rh-c1-{theme_name}",
        anchor_side="right", anchor_y=132,
    )
    card_02 = pillar_card(
        x=802, y=54, w=378, h=192,
        idx="02", eyebrow="GENERALIST", title="Manipulation",
        lines=["Generalist, mobile, and", "bimanual manipulation", "in open-world scenes."],
        stage_tag="ARM // 3-DOF FK",
        stage_inner=stage_art_manipulation(t, f"rh-manip-{theme_name}"),
        clip_id=f"rh-c2-{theme_name}",
        anchor_side="left", anchor_y=152,
    )
    card_03 = pillar_card(
        x=20, y=308, w=378, h=192,
        idx="03", eyebrow="WHOLE-BODY", title="Locomotion",
        lines=["Whole-body control,", "agile bipedal gait, and", "sim-to-real transfer."],
        stage_tag="GAIT // Φ(t)",
        stage_inner=stage_art_locomotion(t, f"rh-loco-{theme_name}"),
        clip_id=f"rh-c3-{theme_name}",
        anchor_side="right", anchor_y=392,
    )
    card_04 = pillar_card(
        x=802, y=308, w=378, h=192,
        idx="04", eyebrow="DEXTEROUS HANDS", title="Dexterity",
        lines=["Multi-finger grasping,", "in-hand manipulation,", "and tactile force control."],
        stage_tag="HAND // 5-FINGER",
        stage_inner=stage_art_dexterous(t, f"rh-dex-{theme_name}"),
        clip_id=f"rh-c4-{theme_name}",
        anchor_side="left", anchor_y=384,
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 556" width="1200" height="556" role="img" aria-label="CAPTAIN Robotics Four Research Pillars mapped onto a Humanoid Robot: Planning, Manipulation, Locomotion, and Dexterity">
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
    <radialGradient id="rh-mask-g-{theme_name}" cx="50%" cy="52%" r="46%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.95"/>
      <stop offset="66%" stop-color="#ffffff" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.05"/>
    </radialGradient>
    <mask id="rh-grid-mask-{theme_name}">
      <rect x="0" y="0" width="1200" height="556" fill="url(#rh-mask-g-{theme_name})"/>
    </mask>
    <clipPath id="rh-clip-{theme_name}"><rect x="0.5" y="0.5" width="1199" height="555" rx="16"/></clipPath>
    <clipPath id="rh-c1-{theme_name}"><rect x="246" y="69" width="138" height="162" rx="10"/></clipPath>
    <clipPath id="rh-c2-{theme_name}"><rect x="1028" y="69" width="138" height="162" rx="10"/></clipPath>
    <clipPath id="rh-c3-{theme_name}"><rect x="246" y="323" width="138" height="162" rx="10"/></clipPath>
    <clipPath id="rh-c4-{theme_name}"><rect x="1028" y="323" width="138" height="162" rx="10"/></clipPath>
  </defs>

  <g clip-path="url(#rh-clip-{theme_name})">
    <rect x="0" y="0" width="1200" height="556" fill="url(#rh-bg-{theme_name})"/>
    <rect x="0" y="0" width="1200" height="556" fill="url(#rh-grid-{theme_name})" mask="url(#rh-grid-mask-{theme_name})"/>

    <text x="24" y="33" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{t['ink_subtle']}" letter-spacing="2">SYSTEM ARCHITECTURE<tspan dx="10" fill="{t['ink_faint']}">//</tspan><tspan dx="10" fill="{t['gold']}">EMBODIED INTELLIGENCE STACK</tspan></text>
    <text x="1176" y="33" text-anchor="end" font-family="{FONT_MONO}" font-size="10" fill="{t['ink_faint']}" letter-spacing="1.4">HEAD · ARMS · LEGS · 5-FINGER HANDS</text>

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

    <text x="600" y="538" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="{t['ink_faint']}" letter-spacing="1.6">HUMANOID EMBODIMENT<tspan dx="10">·</tspan><tspan dx="10">FROM HIGH-LEVEL REASONING TO TACTILE DEXTERITY</tspan></text>
  </g>

  <rect x="0.5" y="0.5" width="1199" height="555" rx="16" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


# =============================================================================
# 3. Standalone Clean Cards (588 x 216, NO bottom pill badges!)
# =============================================================================

def card_shell(
    theme_name: str,
    card_id: str,
    index: str,
    eyebrow: str,
    title: str,
    desc1: str,
    desc2: str,
    stage_tag: str,
    stage_inner: str,
) -> str:
    t = THEMES[theme_name]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 588 216" width="588" height="216" role="img" aria-label="{title}">
  <defs>
    <linearGradient id="cbg-{card_id}-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['card_bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg_bot']}"/>
    </linearGradient>
    <pattern id="sgrid-{card_id}-{theme_name}" width="16" height="16" patternUnits="userSpaceOnUse">
      <path d="M 16 0 L 0 0 0 16" fill="none" stroke="{t['grid']}" stroke-width="0.65"/>
    </pattern>
    <clipPath id="stage-clip-{card_id}-{theme_name}">
      <rect x="372" y="20" width="196" height="176" rx="10"/>
    </clipPath>
  </defs>

  <rect x="0.5" y="0.5" width="587" height="215" rx="14" fill="url(#cbg-{card_id}-{theme_name})" stroke="{t['border']}" stroke-width="1"/>

  <g>
    <text x="32" y="56" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t['gold']}" letter-spacing="1.6">{index}<tspan dx="8" fill="{t['ink_faint']}" font-weight="400">//</tspan><tspan dx="8" fill="{t['ink_subtle']}" font-weight="600">{eyebrow}</tspan></text>
    <text x="32" y="96" font-family="{FONT_SANS}" font-size="25" font-weight="700" fill="{t['ink']}" letter-spacing="-0.2">{title}</text>
    <line x1="32" y1="112" x2="64" y2="112" stroke="{t['gold']}" stroke-width="2.2" stroke-linecap="round"/>
    <text x="32" y="141" font-family="{FONT_SANS}" font-size="14" fill="{t['ink_muted']}">{desc1}</text>
    <text x="32" y="163" font-family="{FONT_SANS}" font-size="14" fill="{t['ink_muted']}">{desc2}</text>
  </g>

  <rect x="372" y="20" width="196" height="176" rx="10" fill="{t['stage_bg']}" stroke="{t['stage_border']}" stroke-width="1"/>
  <g clip-path="url(#stage-clip-{card_id}-{theme_name})">
    <rect x="372" y="20" width="196" height="176" fill="url(#sgrid-{card_id}-{theme_name})" opacity="0.9"/>
    <text x="384" y="36" font-family="{FONT_MONO}" font-size="9" fill="{t['ink_faint']}" letter-spacing="1">{stage_tag}</text>
    <g transform="translate(372, 38)">
      {stage_inner}
    </g>
  </g>
</svg>
'''


def build_card_planning(theme_name: str) -> str:
    t = THEMES[theme_name]
    return card_shell(
        theme_name, "planning", "01", "EMBODIED COGNITION", "Planning",
        "Embodied task and motion planning,",
        "reasoning, and predictive world models.",
        "PLANNER // RRT*", stage_art_planning(t, f"card-plan-{theme_name}"),
    )


def build_card_manipulation(theme_name: str) -> str:
    t = THEMES[theme_name]
    return card_shell(
        theme_name, "manipulation", "02", "GENERALIST SKILLS", "Manipulation",
        "Generalist, mobile, and bimanual",
        "robotic manipulation in open worlds.",
        "ARM // 3-DOF FK", stage_art_manipulation(t, f"card-manip-{theme_name}"),
    )


def build_card_locomotion(theme_name: str) -> str:
    t = THEMES[theme_name]
    return card_shell(
        theme_name, "locomotion", "03", "WHOLE-BODY DYNAMICS", "Locomotion",
        "Whole-body control, agile locomotion,",
        "and robust sim-to-real transfer.",
        "GAIT PHASE // Φ(t)", stage_art_locomotion(t, f"card-loco-{theme_name}"),
    )


def build_card_dexterous(theme_name: str) -> str:
    t = THEMES[theme_name]
    return card_shell(
        theme_name, "dexterous", "04", "DEXTEROUS HANDS", "Dexterity",
        "Multi-finger grasping, in-hand",
        "manipulation, and tactile force control.",
        "HAND // 5-FINGER", stage_art_dexterous(t, f"card-dex-{theme_name}"),
    )


# =============================================================================
# 4. Telemetry Strip (1200 x 84)
# =============================================================================

def build_telemetry(
    theme_name: str,
    repos_label: str = "03",
    stars_label: str = "LIVE",
    synced_label: str = "AUTO-SYNCED",
    launch_mode: bool = False,
) -> str:
    t = THEMES[theme_name]
    if launch_mode:
        cells = [
            ("AFFILIATION", "WHU · SAI", "Wuhan University"),
            ("RESEARCH GROUP", "CAPTAIN", "Embodied AI &amp; Robotics"),
            ("RESEARCH PILLARS", "04", "Plan · Manip · Loco · Dex"),
            ("OPEN RESEARCH", "ACTIVE", synced_label),
        ]
    else:
        cells = [
            ("PUBLIC REPOS", repos_label, "Open-Source Code &amp; Stacks"),
            ("COMMUNITY STARS", stars_label, "Across Organization"),
            ("RESEARCH PILLARS", "04", "Plan · Manip · Loco · Dex"),
            ("LAB ECOSYSTEM", "WHU · SAI", synced_label),
        ]
    cell_w = 1200 / len(cells)
    parts = []
    for i, (label, val, sub) in enumerate(cells):
        x0 = i * cell_w
        if i > 0:
            parts.append(
                f'<line x1="{x0:.0f}" y1="16" x2="{x0:.0f}" y2="68" stroke="{t["divider"]}" stroke-width="1"/>'
            )
        cx = x0 + 28
        parts.append(
            f'<text x="{cx:.0f}" y="29" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t["ink_subtle"]}" letter-spacing="1.6">{label}</text>'
        )
        val_color = t["gold"] if i == 2 else t["ink"]
        parts.append(
            f'<text x="{cx:.0f}" y="58" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{val_color}">{val}</text>'
        )
        parts.append(
            f'<text x="{x0 + cell_w - 24:.0f}" y="56" text-anchor="end" font-family="{FONT_MONO}" font-size="10" fill="{t["ink_faint"]}">{sub}</text>'
        )

    live_dot = f'''
    <circle cx="1044" cy="25.5" r="3.2" fill="{t['green']}">
      <animate attributeName="opacity" values="1;0.3;1" dur="2.6s" repeatCount="indefinite"/>
    </circle>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 84" width="1200" height="84" role="img" aria-label="CAPTAIN Robotics Organization Telemetry">
  <defs>
    <linearGradient id="tbg-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['card_bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg_bot']}"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="1199" height="83" rx="12" fill="url(#tbg-{theme_name})" stroke="{t['border']}" stroke-width="1"/>
  {''.join(parts)}
  {live_dot}
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    cr_data = json.loads(CR_DATA_PATH.read_text(encoding="utf-8"))
    now_str = datetime.now(timezone.utc).strftime("SYNC %Y-%m-%d")

    for theme in ("light", "dark"):
        (ASSETS_DIR / f"hero-{theme}.svg").write_text(build_hero(theme, cr_data), encoding="utf-8")
        (ASSETS_DIR / f"research-humanoid-{theme}.svg").write_text(build_research_humanoid(theme), encoding="utf-8")
        (ASSETS_DIR / f"telemetry-{theme}.svg").write_text(
            build_telemetry(theme, synced_label=now_str, launch_mode=True),
            encoding="utf-8",
        )

    for svg_file in sorted(ASSETS_DIR.glob("*.svg")):
        ET.fromstring(svg_file.read_text(encoding="utf-8"))
    print(f"Generated & XML-verified {len(list(ASSETS_DIR.glob('*.svg')))} SVGs in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
