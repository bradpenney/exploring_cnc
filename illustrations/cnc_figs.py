#!/usr/bin/env python3
"""Figures for axes_and_coordinate_systems.md and reading_gcode_basics.md.

Facts are the articles' own: homing finds machine zero at a frame corner; work
zero (G54) is set on the stock, usually a top corner; re-clamping means re-setting
G54, not re-homing. The job skeleton uses the article's M3 S18000, G0 rapids,
G1 plunge to Z-5 at F300 and cut at F800, then M5. The Z profile is schematic.

Usage:
    python3 illustrations/cnc_figs.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kit import BLUE, PURPLE, TEAL, YELLOW, arrow, card, code, curve, halo  # noqa: E402
from style3d import (AMBER, AMBER_LIGHT, GREEN, MUTED, RED, TEXT, box3d, common_defs,  # noqa: E402
                     panel, render_all, shade, svg, text)

IMG = HERE.parent / "docs" / "images"
GREY = "#718096"


def frame(w, h, title):
    return [common_defs(), panel(15, 15, w - 30, h - 30), text(w / 2, 48, title, 16, AMBER_LIGHT, weight="bold")]


def label(x, y, s, col, size=11, anchor="middle", **kw):
    return halo(text(x, y, s, size, col, anchor, **kw))


def origin(parts, x, y, col, name):
    parts.append(f'<circle cx="{x}" cy="{y}" r="16" fill="url(#glow)"/>')
    parts.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{col}" stroke="#1a202c" stroke-width="2"/>')
    parts.append(label(x - 12, y - 14, name, col, 12, "start", weight="bold"))


def work_zero():
    w, h = 900, 460
    parts = frame(w, h, "Two zeros: one fixed to the frame, one you set on the stock")
    # top-down bed
    parts.append(f'<rect x="50" y="90" width="440" height="300" rx="8" fill="#2a2f3a" stroke="{GREY}" stroke-width="2"/>')
    for k in range(1, 6):
        parts.append(f'<line x1="{50 + k * 73}" y1="92" x2="{50 + k * 73}" y2="388" stroke="{GREY}" '
                     f'stroke-opacity="0.25"/>')
    parts.append(text(270, 410, "machine bed (top view)", 11, MUTED, italic=True))
    origin(parts, 70, 112, RED, "Machine zero")
    parts.append(text(64, 136, "found by homing,", 10, MUTED, "start", italic=True))
    parts.append(text(64, 150, "never moves", 10, MUTED, "start", italic=True))
    parts.append(f'<rect x="230" y="200" width="200" height="140" rx="4" fill="{shade(AMBER, -0.5)}" '
                 f'stroke="{AMBER}" stroke-width="2"/>')
    parts.append(text(330, 300, "your stock", 12, AMBER_LIGHT, weight="bold"))
    parts.append(text(330, 318, "moves every clamp", 10, MUTED, italic=True))
    parts.append(curve("M80,112 C170,108 210,150 230,202", PURPLE, dash="6 4", wdt=2))
    parts.append(label(190, 126, "G54 offset", PURPLE, 11, weight="bold"))
    origin(parts, 238, 212, GREEN, "Work zero (G54)")
    # right: steps and how often
    steps = (("1", "Home the machine", "finds machine zero", "once per session", RED),
             ("2", "Jog to the stock, set G54", "usually a top corner, X0 Y0 Z0", "every new clamp", GREEN),
             ("3", "Run the G-code", "every coordinate measured from G54", "every job", BLUE))
    for k, (n, t, s, often, col) in enumerate(steps):
        y = 96 + k * 96
        parts.append(card(530, y, 330, 70, col, 0.15))
        parts.append(f'<circle cx="556" cy="{y + 35}" r="14" fill="{col}"/>')
        parts.append(text(556, y + 40, n, 13, "#1a202c", weight="bold"))
        parts.append(text(580, y + 24, t, 13, TEXT, "start", weight="bold"))
        parts.append(text(580, y + 42, s, 10, MUTED, "start", italic=True))
        parts.append(text(580, y + 59, often, 10, col, "start", weight="bold"))
        if k < 2:
            parts.append(arrow(695, y + 72, 695, y + 94, GREY, wdt=2))
    parts.append(text(695, 410, "Stock shifted? Redo step 2, not step 1.", 12, AMBER_LIGHT, weight="bold"))
    return svg(w, h, "\n".join(parts),
               "Two zeros on a machine bed, seen from above. Machine zero sits at the home corner of the frame: it is "
               "found by homing and never moves. Work zero, G54, is set on a corner of the stock, which moves every "
               "time it is clamped; G54 is stored as an offset from machine zero. The order: home the machine, once "
               "per session; jog to the stock and set G54, usually at a top corner, every new clamp; run the G-code, "
               "with every coordinate measured from G54, every job. If the stock shifts, redo step 2, not step 1.")


def job_skeleton():
    w, h = 900, 440
    parts = frame(w, h, "The shape of a job: what the Z axis does between M3 and M5")
    x0, x1, ys, ytop, ycut = 70, 860, 150, 230, 290  # safe height, stock top, cut depth
    parts.append(f'<rect x="{x0}" y="{ytop}" width="{x1 - x0}" height="110" fill="{shade(AMBER, -0.6)}" '
                 f'stroke="{AMBER}" stroke-opacity="0.5"/>')
    parts.append(text(x1 - 6, ytop + 102, "stock", 10, AMBER_LIGHT, "end", italic=True))
    parts.append(f'<line x1="{x0}" y1="{ys}" x2="{x1}" y2="{ys}" stroke="{GREY}" stroke-dasharray="3 5"/>')
    parts.append(text(360, ys - 6, "safe height", 10, MUTED, "start", italic=True))
    parts.append(text(x0 + 4, ytop - 6, "Z0, top of stock", 10, MUTED, "start", italic=True))
    parts.append(text(x0 + 4, ycut + 14, "Z-5", 10, MUTED, "start", italic=True))
    segs = []

    def seg(xa, ya, xb, yb, col, dash="", wdt=4):
        parts.append(f'<line x1="{xa}" y1="{ya}" x2="{xb}" y2="{yb}" stroke="{col}" stroke-width="{wdt}" '
                     f'stroke-linecap="round"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
    seg(130, ys, 230, ys, BLUE, "8 6")                 # rapid to start
    seg(230, ys, 230, ycut, YELLOW)                    # plunge
    seg(230, ycut, 480, ycut, GREEN)                   # cut
    seg(480, ycut, 480, ys, YELLOW)                    # retract
    seg(480, ys, 590, ys, BLUE, "8 6")                 # rapid to next area
    seg(590, ys, 590, ycut, YELLOW)
    seg(590, ycut, 770, ycut, GREEN)
    seg(770, ycut, 770, ys, YELLOW)
    for xa, xb in ((230, 480), (590, 770)):
        for k in range(int((xb - xa) / 14)):
            parts.append(f'<line x1="{xa + 7 + k * 14}" y1="{ycut - 5}" x2="{xa + 7 + k * 14}" y2="{ycut + 5}" '
                         f'stroke="{GREEN}" stroke-opacity="0.6"/>')
    parts.append(f'<circle cx="130" cy="{ys}" r="9" fill="{AMBER}"/>')
    parts.append(label(130, ys - 18, "M3 S18000", AMBER_LIGHT, 12, weight="bold"))
    parts.append(label(130, ys + 24, "spindle on", MUTED, 10, italic=True))
    parts.append(f'<circle cx="800" cy="{ys}" r="9" fill="{RED}"/>')
    seg(770, ys, 800, ys, BLUE, "8 6")
    parts.append(label(800, ys - 18, "M5", RED, 12, weight="bold"))
    parts.append(label(800, ys + 24, "spindle off", MUTED, 10, italic=True))
    parts.append(label(180, ys - 18, "G0", BLUE, 11, weight="bold"))
    parts.append(label(535, ys - 18, "G0 rapid to next area", BLUE, 11, weight="bold"))
    parts.append(label(258, 205, "G1 Z-5 F300", YELLOW, 11, "start", weight="bold"))
    parts.append(label(258, 220, "plunge", MUTED, 10, "start", italic=True))
    parts.append(label(355, ycut - 14, "long run of G1 lines, F800", GREEN, 11, weight="bold"))
    parts.append(label(492, 205, "retract", YELLOW, 10, "start", italic=True))
    legend = ((BLUE, "8 6", "G0: rapid, never in material"), (YELLOW, "", "G1 in Z: plunge or retract"),
              (GREEN, "", "G1 in X/Y: the actual cut"))
    for k, (col, dash, s) in enumerate(legend):
        x = 90 + k * 260
        seg(x, 370, x + 40, 370, col, dash, 3)
        parts.append(text(x + 50, 374, s, 11, TEXT, "start"))
    parts.append(text(w / 2, 404, "Read a file by its skeleton first: M3 near the top, M5 at the bottom, the G1 bulk in between.",
                      11, MUTED, italic=True))
    return svg(w, h, "\n".join(parts),
               "The shape of a job, as the Z axis moves over time. M3 S18000 turns the spindle on at safe height. A G0 "
               "rapid moves to the start point, never through material. G1 Z-5 at F300 plunges into the stock, a long "
               "run of G1 lines at F800 does the actual cut, then the bit retracts and a G0 rapid moves to the next "
               "area, where the pattern repeats. M5 turns the spindle off at the end. Read a file by its skeleton "
               "first: M3 near the top, M5 at the bottom, the G1 bulk in between.")


FIGURES = {
    "axes_and_coordinate_systems": {"work_zero.svg": work_zero},
    "reading_gcode_basics": {"job_skeleton.svg": job_skeleton},
}

if __name__ == "__main__":
    for folder, figs in FIGURES.items():
        render_all(figs, IMG / folder)
