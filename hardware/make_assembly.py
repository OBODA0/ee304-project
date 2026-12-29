#!/usr/bin/env python3
"""Generate hardware/assembly.svg — realistic physical assembly of the EE304 payload.

Sources of truth:
  - hardware/wiring.md (nets, pins, refs, power tree, ground-station box)
  - hardware/schematic.svg / hardware/make_schematic.py (palette and signal classes)
  - docs/blueprint.canvas (38 nodes = 6 groups + 32 text cards, 26 edges)
  - issue #74 acceptance criteria

Re-run from the repo root:  python3 hardware/make_assembly.py
Output is deterministic (no timestamps), so `git diff` shows real changes only.

Geometry is illustrative, drawn on a 138 x 100 mm perfboard at 6 px/mm, 2.54 mm (15.24 px)
pitch. All numbers live in this file so assembly.md and the SVG cannot drift apart.
"""

import math
from pathlib import Path
from xml.sax.saxutils import escape

W, H = 2400, 1600
FONT = "DejaVu Sans, Liberation Sans, Arial, Helvetica, sans-serif"
PPM = 6.0                      # pixels per mm on the perfboard
BOARD_W_MM, BOARD_H_MM = 138.0, 100.0
BOARD_W, BOARD_H = BOARD_W_MM * PPM, BOARD_H_MM * PPM   # 828 x 600
BOARD_X, BOARD_Y = 120.0, 220.0
PITCH = 2.54 * PPM             # 15.24 px = 2.54 mm perfboard pitch

# palette (same colour classes as make_schematic.py)
INK = "#0f172a"
BODY = "#334155"
MUTED = "#475569"
PANEL_BG = "#f8fafc"
PANEL_BD = "#94a3b8"
BOX_BD = "#334155"
C_PWR = "#dc2626"     # DC131 input (protected 2S)
C_5V = "#ea580c"      # 5 V rail
C_3V3 = "#1d4ed8"     # 3.3 V rail
C_GND = "#64748b"     # ground
C_I2C = "#7c3aed"     # I2C1
C_SPI = "#0e7490"     # SPI2
C_U1 = "#059669"      # USART1 (GPS) / ground UART
C_U2 = "#4d7c0f"      # USART2 (E22)
C_GPIO = "#334155"    # GPIO / control / SWD
C_RF = "#db2777"      # 433 MHz RF
C_OFF = "#b45309"     # offline / not in pack (module bodies outside board)

elems = []    # background, panels, board, module bodies, labels
wires = []    # wiring runs
top = []      # pads, pins, holes, symbols, tags


def fmt(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"


def esc(s):
    return escape(str(s))


def text(x, y, s, size=10, fill=BODY, weight="normal", anchor="start", rot=None, ls=None):
    a = [f'x="{fmt(x)}"', f'y="{fmt(y)}"', f'font-family="{FONT}"',
         f'font-size="{fmt(size)}"', f'fill="{fill}"', f'text-anchor="{anchor}"']
    if weight != "normal":
        a.append(f'font-weight="{weight}"')
    if ls:
        a.append(f'letter-spacing="{ls}"')
    if rot is not None:
        a.append(f'transform="rotate({rot} {fmt(x)} {fmt(y)})"')
    return f'<text {" ".join(a)}>{esc(s)}</text>'


def rect(x, y, w, h, fill="#ffffff", stroke=BOX_BD, sw=1.2, rx=4, dash=None, opacity=None):
    a = [f'x="{fmt(x)}"', f'y="{fmt(y)}"', f'width="{fmt(w)}"', f'height="{fmt(h)}"',
         f'rx="{fmt(rx)}"', f'fill="{fill}"', f'stroke="{stroke}"', f'stroke-width="{fmt(sw)}"']
    if dash:
        a.append(f'stroke-dasharray="{dash}"')
    if opacity is not None:
        a.append(f'fill-opacity="{fmt(opacity)}"')
    return f'<rect {" ".join(a)}/>'


def line(x1, y1, x2, y2, color, width=1.6, dash=None, cap="round", opacity=None):
    a = [f'x1="{fmt(x1)}"', f'y1="{fmt(y1)}"', f'x2="{fmt(x2)}"', f'y2="{fmt(y2)}"',
         f'stroke="{color}"', f'stroke-width="{fmt(width)}"', f'stroke-linecap="{cap}"']
    if dash:
        a.append(f'stroke-dasharray="{dash}"')
    if opacity is not None:
        a.append(f'stroke-opacity="{fmt(opacity)}"')
    return f'<line {" ".join(a)}/>'


def poly(points, color, width=1.8, dash=None, cap="round"):
    pts = " ".join(f"{fmt(x)},{fmt(y)}" for x, y in points)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<polyline points="{pts}" fill="none" stroke="{color}" '
            f'stroke-width="{fmt(width)}" stroke-linejoin="round" stroke-linecap="{cap}"{d}/>')


def wire(points, color, width=1.9, dash=None):
    """Wiring run with a board-coloured halo so crossings read as hops."""
    if dash:
        wires.append(poly(points, color, width, dash))
    else:
        wires.append(poly(points, "#f4e9d8", width + 3.0))
        wires.append(poly(points, color, width))


def dot(x, y, color, r=3.4):
    top.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r)}" fill="{color}" '
               f'stroke="#ffffff" stroke-width="1.2"/>')


def pin(x, y, color=BODY, r=2.8, fill="#ffffff"):
    top.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r)}" fill="{fill}" '
               f'stroke="{color}" stroke-width="1.4"/>')


def tag(x, y, label, color, anchor="left", size=8.6):
    """Net-name tag; (x, y) is the attachment point (left edge / right edge, vertical centre)."""
    w = len(label) * (size * 0.61) + 10
    h = 16
    rx = x if anchor == "left" else x - w
    top.append(rect(rx, y - h / 2, w, h, fill=color, stroke=color, sw=0.8, rx=3))
    top.append(text(rx + w / 2, y + size * 0.36, label, size=size, fill="#ffffff",
                    weight="bold", anchor="middle"))
    return rx + w if anchor == "left" else rx


def gnd(x, y, color=C_GND, scale=1.0):
    top.append(line(x, y, x, y + 8 * scale, color, 1.5))
    top.append(line(x - 9 * scale, y + 8 * scale, x + 9 * scale, y + 8 * scale, color, 1.5))
    top.append(line(x - 6 * scale, y + 12 * scale, x + 6 * scale, y + 12 * scale, color, 1.5))
    top.append(line(x - 3 * scale, y + 16 * scale, x + 3 * scale, y + 16 * scale, color, 1.5))


def panel(x, y, w, h, title, sub=None):
    elems.append(rect(x, y, w, h, fill=PANEL_BG, stroke=PANEL_BD, sw=1.3, rx=8))
    elems.append(text(x + 16, y + 24, title, size=14, fill=INK, weight="bold"))
    if sub:
        elems.append(text(x + 16, y + 40, sub, size=9.4, fill=MUTED))


def tp(mm_x, mm_y):
    """Perfboard mm -> SVG px."""
    return BOARD_X + mm_x * PPM, BOARD_Y + mm_y * PPM


def hdr_row(x, y, n, orient="v", pitch=PITCH, color=BODY, pad="square", r=3.1):
    """Draw a header/pad row: n pads starting at (x, y) in px. Returns pad centres."""
    pts = []
    for i in range(n):
        px = x + (i * pitch if orient == "h" else 0)
        py = y + (i * pitch if orient == "v" else 0)
        pts.append((px, py))
        if pad == "square":
            top.append(rect(px - r, py - r, 2 * r, 2 * r, fill="#f6c85f", stroke="#a16207", sw=0.9, rx=0.8))
        elif pad == "round":
            pin(px, py, color="#a16207", r=r, fill="#f6c85f")
        else:
            pin(px, py, color=color, r=r)
    return pts


def module(x, y, w, h, title, sub=None, fill="#ffffff", stroke=BOX_BD, sw=1.4, rx=4,
           title_size=9.6, sub_size=7.9, title_y=15, sub_y=None, tcolor=INK, shadow=True, dash=None):
    """Draw a module body (px coords)."""
    if shadow:
        elems.append(rect(x + 3, y + 3, w, h, fill="#000000", stroke="none", sw=0, rx=rx, opacity=0.10))
    elems.append(rect(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=rx, dash=dash))
    elems.append(text(x + 8, y + title_y, title, size=title_size, fill=tcolor, weight="bold"))
    if sub:
        elems.append(text(x + 8, y + (sub_y if sub_y else title_y + 13), sub, size=sub_size, fill=MUTED))


# ================================================================ BACKGROUND
elems.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
elems.append(text(28, 34, "EE304 payload — physical assembly (perfboard build)", size=21,
                  fill=INK, weight="bold"))
elems.append(text(
    28, 56,
    "Top view, 138 × 100 mm perfboard at 6 px/mm · 2.54 mm grid · modules, headers, wiring harness and "
    "separate ground station · rev 2026-12-29",
    size=10.6, fill=MUTED))

# legend (signal classes match hardware/schematic.svg)
legend_items = [
    ("2S pack / switch in", C_PWR, None), ("5 V rail", C_5V, None), ("3.3 V / logic", C_3V3, None),
    ("GND (star)", C_GND, None), ("I2C1", C_I2C, None), ("SPI2", C_SPI, None),
    ("USART1 GPS", C_U1, None), ("USART2 E22", C_U2, None), ("GPIO / control / SWD", C_GPIO, None),
    ("RF 433 MHz", C_RF, None), ("offline (TP4056)", C_OFF, "5 3"),
]
elems.append(rect(880, 10, 1492, 54, fill="#f8fafc", stroke="#cbd5e1", sw=1.0, rx=6))
lx, ly = 898, 28
for name, col, dash in legend_items:
    if dash:
        elems.append(line(lx, ly, lx + 18, ly, col, 2.0, dash=dash))
    else:
        elems.append(line(lx, ly, lx + 18, ly, col, 2.2))
    elems.append(text(lx + 24, ly + 3, name, size=8.8, fill=BODY))
    lx += 24 + len(name) * 4.9 + 18
elems.append(text(898, 53,
                  "Crossings: the run on top has a board-coloured halo. Component refs C1–C10, J1–J15, "
                  "P1/P2 follow hardware/wiring.md; module pin order is illustrative (verify silkscreen).",
                  size=8.4, fill=MUTED))
elems.append(text(2310, 92, "TOP VIEW · not to scale for module ceramics", size=8.6,
                  fill=MUTED, anchor="end"))

panel(24, 80, 1410, 1040, "PAYLOAD — perfboard 138 × 100 mm (assumed), mounting holes @ 8/62/116 × 10/50/90 mm, M3 standoffs",
      "all in-build modules · J1–J15 headers · C1–C10 decoupling · LED PB0 + 330 Ω · buzzer PB7 · KEY PA0 · no separation servo / no servo header (PA5 free)")

# ================================================================ PERFBOARD
bx, by = BOARD_X, BOARD_Y
# shadow
elems.append(rect(bx + 6, by + 7, BOARD_W, BOARD_H, fill="#000000", stroke="none", sw=0, rx=6, opacity=0.12))
# board substrate (phenolic / FR-4 tan)
elems.append(rect(bx, by, BOARD_W, BOARD_H, fill="#f4e9d8", stroke="#8a6d3b", sw=1.8, rx=5))
# perfboard pad grid: 2.54 mm pitch, soldered side pattern (small dots)
nx = int(BOARD_W_MM / 2.54)
ny = int(BOARD_H_MM / 2.54)
grid_dots = []
for ix in range(nx + 1):
    for iy in range(ny + 1):
        gx = bx + 6.0 + ix * PITCH
        gy = by + 5.0 + iy * PITCH
        if gx > bx + BOARD_W - 6 or gy > by + BOARD_H - 6:
            continue
        grid_dots.append(f'<circle cx="{fmt(gx)}" cy="{fmt(gy)}" r="1.05" fill="#c9b48e"/>')
elems.append('<g id="pad-grid" opacity="0.9">')
elems.extend(grid_dots)
elems.append('</g>')
elems.append(text(bx + BOARD_W - 8, by + BOARD_H - 8, "138 × 100 mm perfboard · 2.54 mm grid",
                  size=9.2, fill="#7c6338", anchor="end", weight="bold"))

# mounting holes @ 8/62/116 x 10/50/90 mm  M3 standoffs
HOLES_MM = [(8, 10), (62, 10), (116, 10), (8, 50), (116, 50), (8, 90), (62, 90), (116, 90)]
for hx_mm, hy_mm in HOLES_MM:
    hx, hy = tp(hx_mm, hy_mm)
    elems.append(f'<circle cx="{fmt(hx)}" cy="{fmt(hy)}" r="11" fill="#d9c7a4" stroke="#8a6d3b" stroke-width="1.2"/>')
    elems.append(f'<circle cx="{fmt(hx)}" cy="{fmt(hy)}" r="6.5" fill="#ffffff" stroke="#8a6d3b" stroke-width="1.4"/>')
    # hex standoff hint
    for a in range(0, 360, 60):
        rad = math.radians(a)
        top.append(f'<circle cx="{fmt(hx + 8.5 * math.cos(rad))}" cy="{fmt(hy + 8.5 * math.sin(rad))}" r="1.0" fill="#8a6d3b"/>')
elems.append(text(tp(62, 10)[0], tp(62, 10)[1] + 26, "M3 standoff", size=7.4, fill="#7c6338", anchor="middle"))

# ================================================================ MODULE GEOMETRY
# ---- 2S 18650 holder: 64 x 78 mm @ (4, 4)
X, Y = tp(4, 4)
module(X, Y, 64 * PPM, 78 * PPM, "2S 18650 holder", "2× SERTEC 1500 mAh 20 C",
       fill="#e2e8f0", stroke="#475569")
# two cells, side by side horizontally (holder lies with cells vertical)
for i, cyc in enumerate([14, 44]):
    cx = X + cyc
    elems.append(rect(cx, Y + 16, 24, 66, fill="#38bdf8", stroke="#0369a1", sw=1.4, rx=5, opacity=0.85))
    elems.append(rect(cx + 8, Y + 10, 8, 8, fill="#cbd5e1", stroke="#64748b", sw=1.0, rx=1.2))
    elems.append(rect(cx + 8, Y + 82, 8, 5, fill="#cbd5e1", stroke="#64748b", sw=1.0, rx=1.2))
    elems.append(text(cx + 12, Y + 48, f"18650", size=7.6, fill="#0c4a6e", anchor="middle",
                      weight="bold", rot=-90))
# holder end caps / springs
elems.append(rect(X + 2, Y + 78, 60, 26, fill="#cbd5e1", stroke="#64748b", sw=1.0, rx=3))
elems.append(text(X + 6, Y + 94, "B+  ·  B1  ·  B−", size=8.0, fill=INK, weight="bold"))

# ---- 2S BMS on top of holder cover @ (36, 70) 36 x 18 mm
X, Y = tp(36, 70)
module(X, Y, 36 * PPM, 18 * PPM, "2S BMS", "5–10 A · OV/UV/short",
       fill="#fef2f2", stroke=C_PWR, sw=1.5, title_size=8.6, sub_size=7.0, title_y=12, sub_y=22)
# BMS pads B- B1 B+ P- P+
bms_pads = {}
for i, lab in enumerate(["B−", "B1", "B+", "P−", "P+"]):
    px = X + 14 + i * 31
    bms_pads[lab] = (px, Y + 92)
    pin(px, Y + 92, color=C_PWR, r=3.6, fill="#ffffff")
    elems.append(text(px, Y + 104, lab, size=7.0, fill=BODY, anchor="middle"))

# ---- DC131 DPST switch @ (4, 84) 36 x 14 mm (panel-mounted at edge)
X, Y = tp(4, 84)
module(X, Y, 36 * PPM, 14 * PPM, "DC131 DPST", "arm · 6 A · 0 µA off",
       fill="#fff1f2", stroke=C_PWR, sw=1.5, title_size=8.4, sub_size=7.0, title_y=13, sub_y=24)
# switch body + lever
elems.append(rect(X + 150, Y + 22, 34, 30, fill="#e2e8f0", stroke="#475569", sw=1.2, rx=3))
elems.append(line(X + 167, Y + 26, X + 167, Y + 48, C_PWR, 2.2))
dc_pads = {"IN+": (X + 70, Y + 84), "IN−": (X + 115, Y + 84),
           "OUT+": (X + 155, Y + 84), "OUT−": (X + 200, Y + 84)}
for lab, (px, py) in dc_pads.items():
    pin(px, py, color=C_PWR, r=3.4, fill="#ffffff")
    elems.append(text(px, py + 12, lab, size=6.8, fill=BODY, anchor="middle"))

# ---- L7805 TO-220 + heatsink @ (52, 72) 28 x 30 mm
X, Y = tp(52, 72)
HS_X, HS_Y, HS_W, HS_H = X - 4, Y - 4, 30 * PPM, 22 * PPM
elems.append(rect(HS_X + 2, HS_Y + 2, HS_W, HS_H, fill="#000000", stroke="none", sw=0, rx=3, opacity=0.10))
elems.append(rect(HS_X, HS_Y, HS_W, HS_H, fill="#94a3b8", stroke="#475569", sw=1.4, rx=3))
for i in range(11):
    fx = HS_X + 8 + i * 12.5
    elems.append(line(fx, HS_Y + 4, fx, HS_Y + HS_H - 4, "#64748b", 1.6))
elems.append(text(HS_X + 6, HS_Y + 13, "heatsink (~2.5 W pk)", size=7.2, fill="#0f172a", weight="bold"))
# TO-220 package
elems.append(rect(X + 8, Y + 60, 30 * PPM - 12, 20 * PPM, fill="#1f2937", stroke="#0f172a", sw=1.4, rx=4))
elems.append(rect(X + 20, Y + 50, 20, 12, fill="#cbd5e1", stroke="#475569", sw=1.0, rx=1.5))
elems.append(text(X + 8, Y + 76, "L7805", size=8.4, fill="#ffffff", weight="bold"))
elems.append(text(X + 8, Y + 88, "TO-220 · IN GND OUT", size=6.8, fill="#cbd5e1"))
l7805_pins = {
    "IN": (X + 8, Y + 60), "GND": (X + 8 + 30 * PPM - 18, Y + 60),
    "OUT": (X + 8 + 30 * PPM * 0.5, Y + 60),
}
# pins: draw three leads under package
for i, lab in enumerate(["IN", "GND", "OUT"]):
    px = X + 20 + i * 42
    pin(px, Y + 60, color="#0f172a", r=3.2, fill="#f6c85f")
    elems.append(text(px, Y + 48, lab, size=6.8, fill=BODY, anchor="middle"))
l7805_pins = {"IN": (X + 20, Y + 60), "GND": (X + 62, Y + 60), "OUT": (X + 104, Y + 60)}

# C1/C2/C3 near L7805
x1, y1 = tp(84, 76)
elems.append(rect(x1 - 8, y1 - 8, 16, 16, fill="#fde68a", stroke="#a16207", sw=1.0, rx=2))
elems.append(text(x1, y1 + 3, "C1", size=6.6, fill=INK, anchor="middle", weight="bold"))
x2, y2 = tp(86, 84)
elems.append(f'<circle cx="{fmt(x2)}" cy="{fmt(y2)}" r="10" fill="#fff7ed" stroke="#c2410c" stroke-width="1.4"/>')
elems.append(text(x2, y2 + 3, "C2", size=6.6, fill=INK, anchor="middle", weight="bold"))
x3, y3 = tp(86, 72)
elems.append(rect(x3 - 7, y3 - 7, 14, 14, fill="#fde68a", stroke="#a16207", sw=1.0, rx=2))
elems.append(text(x3, y3 + 3, "C3", size=6.6, fill=INK, anchor="middle", weight="bold"))

# ---- INA219 @ (92, 72) 20 x 28 mm
X, Y = tp(92, 72)
module(X, Y, 20 * PPM, 28 * PPM, "INA219", "0x40 · 5 V shunt",
       fill="#eff6ff", stroke=C_3V3, sw=1.4, title_size=8.4, sub_size=6.8, title_y=12, sub_y=22)
# 6-pin header along top edge
ina_hdr = {}
for i, lab in enumerate(["VCC", "GND", "SCL", "SDA", "A0", "A1"]):
    px = X + 12 + i * 17.5
    ina_hdr[lab] = (px, Y + 40)
    pin(px, Y + 40, color=C_3V3, r=2.7, fill="#ffffff")
    if lab in ("VCC", "SCL", "SDA"):
        elems.append(text(px, Y + 52, lab, size=5.6, fill=BODY, anchor="middle"))
# screw terminals VIN+ / VIN- on left
ina_vinp = (X - 6, Y + 100)
ina_vinn = (X - 6, Y + 128)
for (px, py), lab in [(ina_vinp, "VIN+"), (ina_vinn, "VIN−")]:
    elems.append(rect(px - 10, py - 6, 20, 12, fill="#22c55e", stroke="#166534", sw=1.0, rx=1.5))
    elems.append(text(px + 22, py + 2.5, lab, size=6.4, fill=BODY))
# shunt resistor hint
elems.append(rect(X + 74, Y + 70, 26, 14, fill="#cbd5e1", stroke="#475569", sw=1.0, rx=1.5))
elems.append(text(X + 74, Y + 62, "R100", size=5.8, fill=MUTED))

# ---- BlackPill V3.1 @ (68, 4) 53 x 21 mm with 2x20 headers
X, Y = tp(68, 4)
BB_W, BB_H = 53 * PPM, 21 * PPM
module(X, Y, BB_W, BB_H, "BlackPill V3.1 · STM32F411CEU6", None,
       fill="#ffffff", stroke="#1e293b", sw=1.7, title_size=9.4, title_y=14)
# left/right 20-pin headers, 2.54 mm pitch
bb_left = hdr_row(X + 10, Y + 22, 20, "v", pad="round")
bb_right = hdr_row(X + BB_W - 10, Y + 22, 20, "v", pad="round")
# USB-C at left end
elems.append(rect(X - 20, Y + 44, 20, 34, fill="#cbd5e1", stroke="#475569", sw=1.2, rx=4))
elems.append(text(X - 10, Y + 64, "USB-C", size=6.2, fill=BODY, anchor="middle", rot=-90))
# MCU + radio can hints
elems.append(rect(X + 92, Y + 64, 42, 42, fill="#1f2937", stroke="#0f172a", sw=1.0, rx=2))
elems.append(text(X + 113, Y + 88, "F411", size=6.6, fill="#e2e8f0", anchor="middle", weight="bold"))
elems.append(rect(X + 170, Y + 70, 46, 34, fill="#f1f5f9", stroke="#94a3b8", sw=1.0, rx=2))
elems.append(rect(X + 228, Y + 70, 34, 34, fill="#f1f5f9", stroke="#94a3b8", sw=1.0, rx=2))
elems.append(text(X + 113, Y + 118, "5V → onboard 250 mA LDO → 3V3", size=6.6, fill=C_5V, anchor="middle"))
elems.append(text(X + 200, Y + 118, "BOOT0 · NRST", size=6.2, fill=MUTED, anchor="middle"))
# pink silk labels for the used headers inside the bay (compact)
elems.append(text(X + 18, Y + 104, "5V GND NRST PA13 PA14 PA0 PA4 3V3", size=5.8, fill=MUTED))
elems.append(text(X + BB_W - 18, Y + 104, "PB8 PB9 PB12-15 PA9/10 PA2/3 PB4-7 PB0",
                  size=5.8, fill=MUTED, anchor="end"))

# pinned header name
elems.append(text(X + BB_W - 8, Y + 14, "J1 · 2×20 · 2.54 mm", size=7.2, fill=MUTED, anchor="end"))

# ---- BMI088 Shuttle 3.0 @ (105, 70) 24 x 26 mm
X, Y = tp(105, 70)
module(X, Y, 24 * PPM, 26 * PPM, "BMI088", "Shuttle 3.0 · 0x19/0x69",
       fill="#f5f3ff", stroke=C_I2C, sw=1.4, title_size=8.2, sub_size=6.5, title_y=12, sub_y=22)
# P1 (1x7) left, P2 (1x9) right
bmi_p1 = hdr_row(X + 10, Y + 38, 7, "v", pitch=12.2, pad="round", color=C_I2C, r=2.7)
bmi_p2 = hdr_row(X + 24 * PPM - 10, Y + 38, 9, "v", pitch=12.2, pad="round", color=C_I2C, r=2.7)
elems.append(text(X + 10, Y + 132, "P1", size=6.2, fill=MUTED, anchor="middle"))
elems.append(text(X + 24 * PPM - 10, Y + 132, "P2", size=6.2, fill=MUTED, anchor="middle"))
# sensor tin can
elems.append(rect(X + 30, Y + 110, 24, 24, fill="#e2e8f0", stroke="#64748b", sw=1.0, rx=2))
elems.append(text(X + 42, Y + 125, "BMA/BMG", size=5.2, fill=BODY, anchor="middle"))

# ---- MS5611 GY-63 @ (105, 34) 22 x 22 mm
X, Y = tp(105, 34)
module(X, Y, 22 * PPM, 22 * PPM, "MS5611", "GY-63 · 0x77",
       fill="#f5f3ff", stroke=C_I2C, sw=1.4, title_size=8.2, sub_size=6.5, title_y=12, sub_y=22)
ms_hdr = hdr_row(X + 12, Y + 40, 7, "h", pitch=15.2, pad="round", color=C_I2C, r=2.8)
elems.append(text(X + 12, Y + 54, "VCC GND SCL SDA CSB SDO PS", size=5.6, fill=MUTED))
# baro port
elems.append(f'<circle cx="{fmt(X + 66)}" cy="{fmt(Y + 100)}" r="6" fill="#cbd5e1" stroke="#64748b" stroke-width="1.0"/>')
elems.append(f'<circle cx="{fmt(X + 66)}" cy="{fmt(Y + 100)}" r="2.4" fill="#475569"/>')

# ---- microSD module @ (36, 24) 32 x 26 mm
X, Y = tp(36, 24)
module(X, Y, 32 * PPM, 26 * PPM, "microSD + card", "5 V · SPI2 · 16/32 GB",
       fill="#ecfeff", stroke=C_SPI, sw=1.4, title_size=8.4, sub_size=6.6, title_y=12, sub_y=22)
# card slot + inserted card (dashed outline = taped in)
elems.append(rect(X + 14, Y + 44, 132, 46, fill="#ffffff", stroke="#475569", sw=1.1, rx=3))
elems.append(rect(X + 124, Y + 52, 56, 30, fill="#fef3c7", stroke="#b45309", sw=1.1, rx=2, dash="4 2"))
elems.append(text(X + 152, Y + 71, "µSD card (tape in)", size=5.8, fill="#78350f", anchor="middle"))
elems.append(text(X + 14, Y + 102, "verify 74LVC125A level shift", size=6.2, fill=C_OFF))
# 1x6 header top
sd_hdr = hdr_row(X + 12, Y + 30, 6, "h", pitch=17.5, pad="round", color=C_SPI, r=2.8)
elems.append(text(X + 12, Y + 20, "VCC GND CS SCK MISO MOSI", size=5.6, fill=MUTED))

# C6/C7 at microSD
x6, y6 = tp(69, 34)
elems.append(f'<circle cx="{fmt(x6)}" cy="{fmt(y6)}" r="8.5" fill="#fff7ed" stroke="#c2410c" stroke-width="1.3"/>')
elems.append(text(x6, y6 + 2.6, "C6", size=6.0, fill=INK, anchor="middle", weight="bold"))
x7, y7 = tp(69, 39.5)
elems.append(rect(x7 - 6.5, y7 - 6.5, 13, 13, fill="#fde68a", stroke="#a16207", sw=1.0, rx=1.8))
elems.append(text(x7, y7 + 2.8, "C7", size=6.0, fill=INK, anchor="middle", weight="bold"))

# ---- GY-NEO7MV GPS @ (36, 52) 32 x 16 mm
X, Y = tp(36, 52)
module(X, Y, 32 * PPM, 16 * PPM, "GY-NEO7MV GPS", "5 V · USART1 9600 bps",
       fill="#ecfdf5", stroke=C_U1, sw=1.4, title_size=8.4, sub_size=6.4, title_y=12, sub_y=22)
# ceramic patch antenna
elems.append(rect(X + 132, Y + 30, 48, 48, fill="#e2e8f0", stroke="#64748b", sw=1.2, rx=3))
elems.append(rect(X + 140, Y + 38, 32, 32, fill="#f8fafc", stroke="#94a3b8", sw=0.9, rx=2))
elems.append(text(X + 156, Y + 57, "patch", size=5.8, fill=MUTED, anchor="middle"))
# 1x5 header
gps_hdr = hdr_row(X + 12, Y + 34, 5, "h", pitch=17.0, pad="round", color=C_U1, r=2.8)
elems.append(text(X + 12, Y + 26, "VCC GND TXD RXD PPS", size=5.6, fill=MUTED))
elems.append(text(X + 12, Y + 82, "MS621FE backup", size=5.8, fill=MUTED))

# C8/C9 at GPS
x8, y8 = tp(69, 56)
elems.append(f'<circle cx="{fmt(x8)}" cy="{fmt(y8)}" r="8.5" fill="#fff7ed" stroke="#c2410c" stroke-width="1.3"/>')
elems.append(text(x8, y8 + 2.6, "C8", size=6.0, fill=INK, anchor="middle", weight="bold"))
x9, y9 = tp(69, 61.5)
elems.append(rect(x9 - 6.5, y9 - 6.5, 13, 13, fill="#fde68a", stroke="#a16207", sw=1.0, rx=1.8))
elems.append(text(x9, y9 + 2.8, "C9", size=6.0, fill=INK, anchor="middle", weight="bold"))

# ---- E22-400T30D-V2 @ (112, 4) 22 x 28 mm
X, Y = tp(112, 4)
E22_W, E22_H = 22 * PPM, 28 * PPM
module(X, Y, E22_W, E22_H, "E22-400T30D-V2", "433 MHz · 30 dBm",
       fill="#fdf2f8", stroke=C_RF, sw=1.6, title_size=8.2, sub_size=6.5, title_y=12, sub_y=22)
# shield can
elems.append(rect(X + 16, Y + 34, 100, 52, fill="#e2e8f0", stroke="#64748b", sw=1.1, rx=3))
elems.append(text(X + 66, Y + 62, "E22 shield", size=6.2, fill=BODY, anchor="middle"))
# 1x7 header along bottom edge
e22_pins = {}
for i, lab in enumerate(["M0", "M1", "RXD", "TXD", "AUX", "VCC", "GND"]):
    px = X + 16 + i * 18.6
    e22_pins[lab] = (px, Y + 150)
    pin(px, Y + 150, color=C_RF, r=3.0, fill="#ffffff")
    elems.append(text(px, Y + 140, lab, size=5.6, fill=BODY, anchor="middle"))
# SMA-K edge connector on the right side, antenna cable
e22_sma = (X + E22_W, Y + 104)
elems.append(rect(e22_sma[0] - 16, e22_sma[1] - 11, 20, 22, fill="#cbd5e1", stroke="#475569", sw=1.1, rx=2))
elems.append(text(X + 108, Y + 124, "SMA-K", size=5.6, fill=MUTED, anchor="middle"))
# mounting holes
for hx, hy in [(X + 12, Y + 28), (X + E22_W - 12, Y + 28), (X + 12, Y + 134), (X + E22_W - 12, Y + 134)]:
    pin(hx, hy, color="#64748b", r=3.0, fill="#ffffff")

# C4/C5 near E22 bottom-left
x4, y4 = tp(108, 34)
elems.append(f'<circle cx="{fmt(x4)}" cy="{fmt(y4)}" r="9.5" fill="#fff7ed" stroke="#c2410c" stroke-width="1.4"/>')
elems.append(text(x4, y4 + 2.8, "C4", size=6.2, fill=INK, anchor="middle", weight="bold"))
x5, y5 = tp(108, 41)
elems.append(rect(x5 - 6.5, y5 - 6.5, 13, 13, fill="#fde68a", stroke="#a16207", sw=1.0, rx=1.8))
elems.append(text(x5, y5 + 2.8, "C5", size=6.0, fill=INK, anchor="middle", weight="bold"))

# ---- Antenna connector on board edge @ (136, 16), SMA bulkhead / pigtail
ant_x, ant_y = tp(136, 18)
elems.append(rect(ant_x - 12, ant_y - 18, 20, 36, fill="#cbd5e1", stroke="#475569", sw=1.3, rx=3))
elems.append(f'<circle cx="{fmt(ant_x + 6)}" cy="{fmt(ant_y)}" r="4.5" fill="#ffffff" stroke="#475569" stroke-width="1.2"/>')
elems.append(text(ant_x - 18, ant_y + 34, "SMA-J bulkhead", size=6.0, fill=MUTED, anchor="middle"))
# coax pigtail E22 SMA -> bulkhead (amber/pink RF)
wire([e22_sma, (e22_sma[0] + 44, e22_sma[1]), (ant_x - 30, ant_y), (ant_x - 12, ant_y)], C_RF, 2.8)
# antenna flex (13.5 cm) extending off the top-right edge, drawn as a curved whip
ant_tip = (ant_x + 62, 128)
elems.append(poly([(ant_x + 2, ant_y - 18), (ant_x + 28, 150), ant_tip,
                   (ant_tip[0] + 18, ant_tip[1] - 26)], C_RF, 3.2))
elems.append(text(ant_tip[0] + 26, ant_tip[1] - 30, "433 MHz 3 dBi flexible, 13.5 cm",
                  size=7.4, fill=C_RF, weight="bold"))
elems.append(text(ant_tip[0] + 26, ant_tip[1] - 18, "SMA male → E22 SMA-K · clear of metal",
                  size=6.8, fill=MUTED))
elems.append(text(ant_tip[0] + 26, ant_tip[1] - 6, "never TX without antenna",
                  size=6.8, fill=C_OFF, weight="bold"))

# ---- User I/O: LED + 330 Ω @ (110, 52), KEY @ (116, 72), Buzzer @ (112, 82)
# LED
X, Y = tp(109, 56)
led_x, led_y = X, Y
elems.append(f'<circle cx="{fmt(led_x)}" cy="{fmt(led_y)}" r="10" fill="#ef4444" stroke="#7f1d1d" stroke-width="1.4"/>')
elems.append(f'<circle cx="{fmt(led_x)}" cy="{fmt(led_y)}" r="4" fill="#fca5a5" stroke="#7f1d1d" stroke-width="0.8"/>')
elems.append(text(led_x, led_y + 24, "D1 status LED", size=6.8, fill=BODY, anchor="middle", weight="bold"))
elems.append(text(led_x, led_y + 34, "PB0 · ~4.5 mA", size=6.2, fill=MUTED, anchor="middle"))
# 330R resistor
r330_x, r330_y = led_x + 44, led_y - 14
elems.append(rect(r330_x - 16, r330_y - 6, 32, 12, fill="#fde68a", stroke="#a16207", sw=1.1, rx=2))
elems.append(text(r330_x, r330_y + 2.6, "330 Ω", size=6.2, fill=INK, anchor="middle", weight="bold"))
wire([led_x + 10, led_y, r330_x - 16, r330_y] if False else [(led_x + 10, led_y), (led_x + 18, led_y), (led_x + 18, r330_y), (r330_x - 16, r330_y)], C_GPIO, 1.6)

# KEY button
ky_x, ky_y = tp(118, 72)
elems.append(rect(ky_x - 12, ky_y - 12, 24, 24, fill="#e2e8f0", stroke="#334155", sw=1.3, rx=4))
elems.append(f'<circle cx="{fmt(ky_x)}" cy="{fmt(ky_y)}" r="7" fill="#1f2937" stroke="#0f172a" stroke-width="1.0"/>')
elems.append(text(ky_x + 18, ky_y + 2.5, "KEY (PA0)", size=6.8, fill=BODY, weight="bold"))
elems.append(text(ky_x, ky_y + 26, "EXTI0 · to GND", size=6.2, fill=MUTED, anchor="middle"))

# Buzzer module
X, Y = tp(112, 82)
module(X, Y, 16 * PPM, 14 * PPM, "buzzer", "PB7 · TIM4 PWM",
       fill="#f1f5f9", stroke=C_3V3, sw=1.3, title_size=7.8, sub_size=6.0, title_y=11, sub_y=20)
buz_x, buz_y = X + 46, Y + 58
elems.append(f'<circle cx="{fmt(buz_x)}" cy="{fmt(buz_y)}" r="14" fill="#1f2937" stroke="#0f172a" stroke-width="1.2"/>')
elems.append(f'<circle cx="{fmt(buz_x)}" cy="{fmt(buz_y)}" r="4" fill="#475569"/>')
buz_hdr = {}
for i, lab in enumerate(["VCC", "I/O", "GND"]):
    px = X + 100 + i * 16
    pin(px, Y + 40, color=C_3V3, r=2.6, fill="#ffffff")
    elems.append(text(px, Y + 32, lab, size=5.2, fill=BODY, anchor="middle"))
    buz_hdr[lab] = (px, Y + 40)

# ---- PA4 battery divider: 20 kΩ @ (100, 88), 10 kΩ @ (100, 96), C10 @ (106, 96)
r20_x, r20_y = tp(101, 90)
elems.append(rect(r20_x - 7, r20_y - 15, 14, 30, fill="#fde68a", stroke="#a16207", sw=1.1, rx=2))
elems.append(text(r20_x + 12, r20_y - 2, "R1 20 kΩ", size=6.2, fill=BODY, weight="bold"))
elems.append(text(r20_x + 12, r20_y + 8, "after DC131", size=5.8, fill=MUTED))
r10_x, r10_y = tp(101, 98)
elems.append(rect(r10_x - 7, r10_y - 15, 14, 30, fill="#fde68a", stroke="#a16207", sw=1.1, rx=2))
elems.append(text(r10_x + 12, r10_y - 2, "R2 10 kΩ", size=6.2, fill=BODY, weight="bold"))
c10_x, c10_y = tp(106, 97)
elems.append(rect(c10_x - 6.5, c10_y - 6.5, 13, 13, fill="#fde68a", stroke="#a16207", sw=1.0, rx=1.8))
elems.append(text(c10_x, c10_y + 2.8, "C10", size=5.8, fill=INK, anchor="middle", weight="bold"))
elems.append(text(c10_x, c10_y + 20, "100 nF", size=5.6, fill=MUTED, anchor="middle"))

# ---- ST-LINK V2 off-board J8 1x5 SWD header on the board top-left, near BlackPill left end
# (J8 pad row at mm 63..69, y=3) -- place below BlackPill left corner as 5-pin header
X, Y = tp(68, 27)
module(X, Y, 28 * PPM, 12 * PPM, "J8 SWD", "ST-LINK V2 (off-board, dupont)",
       fill="#f8fafc", stroke=C_GPIO, sw=1.2, title_size=7.6, sub_size=6.0, title_y=10, sub_y=19)
swd_hdr = {}
for i, lab in enumerate(["SWDIO", "SWCLK", "NRST", "GND", "3V3*"]):
    px = X + 12 + i * 30
    swd_hdr[lab] = (px, Y + 54)
    pin(px, Y + 54, color=C_GPIO, r=2.8, fill="#ffffff")
    elems.append(text(px, Y + 68, lab, size=5.4, fill=BODY, anchor="middle"))
elems.append(text(X + 8, Y + 82, "*3.3 V VAPP: connect only unpowered (NC when payload powered)",
                  size=5.4, fill=C_OFF))

# ---- bottom-edge labels: perfboard coordinate / zone hints
zone_labels = [
    (BOARD_X + 6, BOARD_Y - 8, "A", "POWER IN (left edge)"),
    (BOARD_X + 300, BOARD_Y - 8, "B", "MCU + E22 + RF (top edge)"),
    (BOARD_X + 560, BOARD_Y - 8, "C", "I/O + sense (right edge)"),
]
for zx, zy, zone, desc in zone_labels:
    elems.append(text(zx, zy, f"{zone} · {desc}", size=8.6, fill=MUTED, weight="bold"))
# mm scale ticks along top edge
for mm in range(0, 139, 10):
    tx = BOARD_X + mm * PPM
    elems.append(line(tx, BOARD_Y - 5, tx, BOARD_Y, "#8a6d3b", 1.2))
    elems.append(text(tx, BOARD_Y - 8 - (18 if mm % 20 else 0), f"{mm}", size=6.2,
                      fill="#7c6338", anchor="middle"))
for mm in range(0, 101, 10):
    ty = BOARD_Y + mm * PPM
    elems.append(line(BOARD_X - 5, ty, BOARD_X, ty, "#8a6d3b", 1.2))
    elems.append(text(BOARD_X - 8, ty + 2.4, f"{mm}", size=6.2, fill="#7c6338", anchor="end"))

# ================================================================ WIRING RUNS
# helper: points on board in mm
def M(mx, my):
    return tp(mx, my)

# ---- Power chain (red = switched/protected 2S, orange = 5 V, grey = GND)
# pack taps (2S holder bottom edge) -> BMS pads
wire([M(14, 76), M(14, 80), bms_pads["B−"]], C_GND, 2.4)
wire([M(20, 78), M(20, 82), bms_pads["B1"]], C_PWR, 2.2)
wire([M(26, 76), M(26, 84), bms_pads["B+"]], C_PWR, 2.4)
# BMS P+ / P− -> DC131 IN+ / IN−
wire([bms_pads["P+"], (bms_pads["P+"][0], M(0, 90)[1]) , dc_pads["IN+"]], C_PWR, 2.4)
wire([bms_pads["P−"], (bms_pads["P−"][0], M(0, 92)[1]), dc_pads["IN−"]], C_GND, 2.2)
# DC131 OUT+ -> L7805 IN ; OUT- -> star GND
wire([dc_pads["OUT+"], (dc_pads["OUT+"][0], M(0, 95)[1]), (l7805_pins["IN"][0] - 10, M(0, 95)[1]),
      (l7805_pins["IN"][0] - 10, l7805_pins["IN"][1] + 6), l7805_pins["IN"]], C_PWR, 2.6)
star = M(60, 97)
wire([l7805_pins["GND"], (l7805_pins["GND"][0], star[1]), star], C_GND, 2.4)
wire([dc_pads["OUT−"], (dc_pads["OUT−"][0], M(0, 97)[1]), star], C_GND, 2.2)
dot(star[0], star[1], C_GND, r=4.6)
gnd(star[0] + 2, star[1] + 6)
elems.append(text(star[0] + 20, star[1] + 8, "STAR GND (L7805 GND / BMS P−)", size=7.0, fill=C_GND, weight="bold"))

# L7805 decoupling: C1 on IN, C2 100 µF + C3 0.1 µF on OUT
c1x, c1y = M(84, 77)
c2x, c2y = M(86, 85)
c3x, c3y = M(86, 72)
wire([l7805_pins["IN"], (l7805_pins["IN"][0], c1y), (M(82, 77)[0], c1y), (c1x - 8, c1y)], C_PWR, 1.4)
wire([(c1x - 8, c1y), (c1x, c1y)], C_PWR, 1.2)
wire([(c1x, c1y + 8), (c1x, M(0, 90)[1])], C_GND, 1.3)
wire([l7805_pins["OUT"], (l7805_pins["OUT"][0], M(0, 67)[1]), (M(82, 67)[0], M(0, 67)[1]), (M(82, 67)[0], c3y),
      (c3x - 7, c3y)], C_5V, 1.5)
wire([(M(82, 67)[0], c3y), (c3x - 7, c3y)], C_5V, 1.5)
wire([(c3x - 7, c3y), (c3x, c3y)], C_5V, 1.2)
wire([(c3x, c3y + 8), (c3x, M(0, 90)[1])], C_GND, 1.2)
wire([(M(82, 67)[0], c3y), (M(82, 84)[0], c3y), (M(82, 84)[0], c2y), (c2x - 10, c2y)], C_5V, 1.5)
wire([(c2x - 10, c2y), (c2x, c2y)], C_5V, 1.2)
wire([(c2x, c2y + 10), (c2x, M(0, 90)[1])], C_GND, 1.3)
dot(M(82, 67)[0], c3y, C_5V)

# L7805 OUT -> INA219 VIN+ (top screw terminal)
wire([l7805_pins["OUT"], (l7805_pins["OUT"][0], M(0, 67)[1]), (M(90, 67)[0], M(0, 67)[1]),
      (M(90, 67)[0], ina_vinp[1]), (ina_vinp[0] + 8, ina_vinp[1]), ina_vinp], C_5V, 2.6)
# INA219 VIN− -> 5 V rail bus along y = 86 mm
bus_y = M(0, 86)[1]
wire([ina_vinn, (ina_vinn[0] - 14, ina_vinn[1]), (ina_vinn[0] - 14, bus_y), (M(135, 86)[0], bus_y)], C_5V, 2.8)
ina_bus_x = ina_vinn[0] - 14

# 5 V branch up to BlackPill 5V pin (left header pin 1), left side of the MCU bay
bb_5v = bb_left[0]
wire([(bb_5v[0] - 14, bb_5v[1]), (M(66, 0)[0], bb_5v[1]), (M(66, 0)[0], bus_y)], C_5V, 2.4)
dot(bb_5v[0] - 14, bb_5v[1], C_5V)
dot(M(66, 0)[0], bus_y, C_5V)

# 5 V branch to E22 VCC (pin 6), right side of E22
e22_vcc = e22_pins["VCC"]
wire([M(135, 86), (e22_vcc[0] + 12, bus_y) if False else M(135, 86)], C_5V, 2.4)
wire([M(135, 86), (M(135, 35)[0], M(135, 35)[1]), (e22_vcc[0] + 10, M(135, 35)[1]) if False else (e22_vcc[0], e22_vcc[1] + 16)], C_5V, 2.4)
wire([(e22_vcc[0], e22_vcc[1] + 16), (e22_vcc[0] + 10, e22_vcc[1] + 16), (e22_vcc[0] + 10, e22_vcc[1] + 8), e22_vcc], C_5V, 2.4)
# 5 V branch to microSD VCC (pad 0) via x = 33 mm ; to GPS VCC via x = 33 mm lower
sd_vcc = sd_hdr[0]
gps_vcc = gps_hdr[0]
wire([(sd_vcc[0], sd_vcc[1]), (sd_vcc[0], M(0, 21)[1]), (M(33, 21)[0], M(0, 21)[1]), (M(33, 21)[0], bus_y)], C_5V, 2.2)
wire([M(33, 86), (gps_vcc[0], M(33, 86)[1]) if False else M(33, 86)], C_5V, 1.0)
wire([M(33, 86), (M(33, 66)[0], M(33, 66)[1]), (gps_vcc[0] - 12, M(33, 66)[1]) if False else gps_vcc], C_5V, 2.2)
dot(sd_vcc[0], M(0, 21)[1], C_5V)
dot(M(33, 21)[0], M(0, 21)[1], C_5V)
dot(M(33, 21)[0], bus_y, C_5V)
dot(M(33, 66)[0], bus_y, C_5V)
dot(M(33, 66)[0], M(33, 66)[1], C_5V)
dot(M(33, 66)[0], gps_vcc[1], C_5V)

# decoupling cap 5 V stubs (C4–C9)
c4x, c4y = M(108, 34)
c5x, c5y = M(108, 41)
wire([(c4x + 10, c4y), (M(111, 34)[0], c4y), (M(111, 34)[0], e22_vcc[1] + 16), (e22_vcc[0] - 8, e22_vcc[1] + 16)], C_5V, 1.3)
wire([(c5x + 7, c5y), (M(111, 41)[0], c5y), (M(111, 41)[0], e22_vcc[1] + 16)], C_5V, 1.2)
dot(M(111, 41)[0], M(111, 34)[1] + 0, C_5V) if False else None
c6x, c6y = M(69, 34)
c7x, c7y = M(69, 39.5)
wire([(c6x + 9, c6y), (M(71, 34)[0], c6y), (M(71, 34)[0], M(0, 33)[1]), sd_hdr[0]], C_5V, 1.3) if False else None
wire([(c6x + 9, c6y), (M(71, 34)[0], c6y), (M(71, 34)[0], sd_vcc[1]), (sd_vcc[0], sd_vcc[1])], C_5V, 1.3)
wire([(c7x + 7, c7y), (M(71, 39.5)[0], c7y), (M(71, 39.5)[0], c6y)], C_5V, 1.2)
wire([(c7x, c7y + 7)], C_5V, 1.0) if False else None
c8x, c8y = M(69, 56)
c9x, c9y = M(69, 61.5)
wire([(c8x + 9, c8y), (M(71, 56)[0], c8y), (M(71, 56)[0], gps_vcc[1]), (gps_vcc[0], gps_vcc[1])], C_5V, 1.3)
wire([(c9x + 7, c9y), (M(71, 61.5)[0], c9y), (M(71, 61.5)[0], c8y)], C_5V, 1.2)

# ---- 3.3 V rail (blue): BlackPill 3V3 pin (left header pin 8) -> sensing row + buzzer
bb_3v3 = bb_left[7]
rail3_y = M(0, 47)[1]
rail3_x = M(65, 0)[0] - 18
wire([(bb_3v3[0] - 8, bb_3v3[1]), (rail3_x, bb_3v3[1]), (rail3_x, rail3_y), (M(108, 47)[0], rail3_y)], C_3V3, 2.2)
dot(bb_3v3[0] - 8, bb_3v3[1], C_3V3)
# BMI088 P1 VDD (pin 1) + VDDIO (pin 2)
bmi_vdd = bmi_p1[0]
bmi_vddio = bmi_p1[1]
wire([M(104, rail3_y / PPM - BOARD_Y / PPM)[1] if False else rail3_y], C_3V3, 0.1) if False else None
wire([(M(104, 0)[0], rail3_y), (M(104, 0)[0], bmi_vdd[1]), bmi_vdd], C_3V3, 1.6)
wire([(M(104, 0)[0], bmi_vdd[1]), (M(104, 0)[0], bmi_vddio[1]), bmi_vddio], C_3V3, 1.6)
dot(M(104, 0)[0], bmi_vdd[1], C_3V3)
dot(M(104, 0)[0], rail3_y, C_3V3)
# BMI SDO (P2 pin 3) -> 3V3
bmi_sdo = bmi_p2[2]
wire([(M(119.4, 0)[0], bmi_sdo[1]), bmi_sdo], C_3V3, 1.4) if False else None
wire([bmi_sdo, (M(118, 0)[0], bmi_sdo[1]), (M(118, 0)[0], rail3_y) if False else (M(118, 0)[0], bmi_sdo[1])], C_3V3, 1.4)
wire([(M(118, 0)[0], bmi_sdo[1]), (M(118, 0)[0], rail3_y)], C_3V3, 1.4)
dot(M(118, 0)[0], rail3_y, C_3V3)
# MS5611 VCC (pad 0) -> 3V3 ; PS (pad 6) -> 3V3 ; CSB (pad 4) -> GND
ms_vcc = ms_hdr[0]
ms_ps = ms_hdr[6]
ms_csb = ms_hdr[4]
wire([(ms_vcc[0], ms_vcc[1] - 10), (M(103, 0)[0], ms_vcc[1] - 10), (M(103, 0)[0], rail3_y)], C_3V3, 1.5)
dot(M(103, 0)[0], rail3_y, C_3V3)
wire([(ms_ps[0], ms_ps[1] - 10), (M(121, 0)[0], ms_ps[1] - 10), (M(121, 0)[0], rail3_y)], C_3V3, 1.3)
wire([(ms_csb[0], ms_csb[1] + 10), ms_csb], C_GND, 1.1) if False else None
wire([ms_csb, (ms_csb[0], ms_csb[1] - 6), (M(110, 0)[0], ms_csb[1] - 6), (M(110, 0)[0], M(0, 90)[1])], C_GND, 1.1)
# INA219 VCC (pad 0) -> 3V3
ina_vcc = ina_hdr["VCC"]
wire([(ina_vcc[0], ina_vcc[1] - 10), (M(90, 0)[0], ina_vcc[1] - 10), (M(90, 0)[0], rail3_y)], C_3V3, 1.4)
# buzzer VCC (pad 0) -> 3V3
bz_vcc = buz_hdr["VCC"]
wire([(bz_vcc[0], bz_vcc[1] - 12), (M(127, 0)[0], bz_vcc[1] - 12), (M(127, 0)[0], rail3_y)], C_3V3, 1.4)

# ---- GND returns: common ground bus along y = 94 mm, rising to the star
gnd_bus_y = M(0, 94)[1]
wire([star, (star[0], gnd_bus_y), (M(134, 94)[0], gnd_bus_y)], C_GND, 2.0)
sd_gnd = sd_hdr[1]
gps_gnd = gps_hdr[1]
wire([(sd_gnd[0], sd_gnd[1]), (sd_gnd[0], M(0, 22.4)[1]), (M(31, 22.4)[0], M(0, 22.4)[1]), (M(31, 22.4)[0], gnd_bus_y)], C_GND, 1.4)
wire([(gps_gnd[0], gps_gnd[1]), (gps_gnd[0], M(0, 67.4)[1]), (M(31, 67.4)[0], M(0, 67.4)[1]), (M(31, 67.4)[0], gnd_bus_y)], C_GND, 1.4)
bmi_gnd = bmi_p1[2]
wire([bmi_gnd, (M(101, 0)[0], bmi_gnd[1]), (M(101, 0)[0], gnd_bus_y)], C_GND, 1.4)
ina_gnd = ina_hdr["GND"]
ina_a0 = ina_hdr["A0"]
ina_a1 = ina_hdr["A1"]
wire([(ina_gnd[0], ina_gnd[1] - 8), (M(97, 0)[0], ina_gnd[1] - 8), (M(97, 0)[0], gnd_bus_y)], C_GND, 1.4)
wire([(ina_a0[0], ina_a0[1] - 12), (M(99, 0)[0], ina_a0[1] - 12), (M(99, 0)[0], gnd_bus_y)], C_GND, 1.2)
wire([(ina_a1[0], ina_a1[1] - 12), (M(100.5, 0)[0], ina_a1[1] - 12), (M(100.5, 0)[0], gnd_bus_y)], C_GND, 1.2)
e22_gnd = e22_pins["GND"]
wire([(e22_gnd[0] + 8, e22_gnd[1]), (e22_gnd[0] + 8, e22_gnd[1] + 10), (M(131, 0)[0], e22_gnd[1] + 10),
      (M(131, 0)[0], gnd_bus_y)], C_GND, 1.5)
bz_gnd = buz_hdr["GND"]
wire([(bz_gnd[0], bz_gnd[1] - 12), (M(129, 0)[0], bz_gnd[1] - 12), (M(129, 0)[0], gnd_bus_y)], C_GND, 1.2)
wire([(led_x - 6, led_y + 8), (M(106, 0)[0], led_y + 8), (M(106, 0)[0], gnd_bus_y)], C_GND, 1.2)
wire([(ky_x, ky_y + 12), (M(115, 0)[0], ky_y + 12), (M(115, 0)[0], gnd_bus_y)], C_GND, 1.2)
wire([(r10_x, r10_y + 15), (r10_x, gnd_bus_y)], C_GND, 1.3)
wire([(c10_x, c10_y + 7), (c10_x, gnd_bus_y)], C_GND, 1.1)
st_gnd = swd_hdr["GND"]
wire([(st_gnd[0], st_gnd[1] + 12), (st_gnd[0], M(0, 43)[1]), (M(67, 43)[0], M(0, 43)[1]), (M(67, 43)[0], gnd_bus_y)], C_GND, 1.2)
dot(M(67, 43)[0], gnd_bus_y, C_GND)

# ---- I2C1 (purple): PB8 SCL / PB9 SDA from BlackPill right header to BMI088, MS5611, INA219
bb_scl = bb_right[5]     # PB8
bb_sda = bb_right[6]     # PB9
i2c_y = M(0, 28)[1]
scl_x = M(123, 0)[0]
sda_x = M(124.6, 0)[0]
# SCL trunk: from PB8 right to x=123 then run down/up to all three devices
wire([bb_scl, (M(71, 28)[0], bb_scl[1]), (scl_x, M(0, 28)[1])], C_I2C, 1.8)
wire([bb_sda, (M(71, 29.2)[0], bb_sda[1]), (sda_x, M(0, 29.2)[1])], C_I2C, 1.8)
# BMI088 P2 pins: index 1 = SCK/SCL, index 3 = SDI/SDA
bmi_scl = bmi_p2[1]
bmi_sda = bmi_p2[3]
wire([bmi_scl, (M(119.4, 0)[0], bmi_scl[1]), (M(119.4, 0)[0], M(0, 28)[1])], C_I2C, 1.5) if False else None
wire([bmi_scl, (scl_x, bmi_scl[1])], C_I2C, 1.5)
wire([bmi_sda, (sda_x, bmi_sda[1])], C_I2C, 1.5)
# MS5611 pads 2 (SCL) / 3 (SDA)
ms_scl = ms_hdr[2]
ms_sda = ms_hdr[3]
wire([ms_scl, (scl_x, ms_scl[1] - 6), (scl_x, ms_scl[1] - 6)], C_I2C, 1.4)
wire([(ms_scl[0], ms_scl[1]), (ms_scl[0], ms_scl[1] - 8), (scl_x, ms_scl[1] - 8), (scl_x, ms_scl[1] - 8)], C_I2C, 1.4)
wire([ms_sda, (ms_sda[0], ms_sda[1] - 8), (sda_x, ms_sda[1] - 8)], C_I2C, 1.4)
# INA219 pads 2 (SCL) / 3 (SDA)
ina_scl = ina_hdr["SCL"]
ina_sda = ina_hdr["SDA"]
ina_y = ina_scl[1] - 8
wire([ina_scl, (ina_scl[0], ina_y), (scl_x, ina_y), (scl_x, M(0, 28)[1])], C_I2C, 1.5)
wire([ina_sda, (ina_sda[0], ina_y + 6), (sda_x, ina_y + 6), (sda_x, M(0, 29.2)[1])], C_I2C, 1.4)
dot(scl_x, bmi_scl[1], C_I2C)
dot(sda_x, bmi_sda[1], C_I2C)
dot(scl_x, ms_scl[1] - 8, C_I2C)
dot(sda_x, ms_sda[1] - 8, C_I2C)
dot(scl_x, ina_y, C_I2C)
dot(sda_x, ina_y + 6, C_I2C)

# ---- SPI2 (teal): PB12 CS / PB13 SCK / PB14 MISO / PB15 MOSI -> microSD CS SCK MISO MOSI
bb_cs, bb_sck, bb_miso, bb_mosi = bb_right[7], bb_right[8], bb_right[9], bb_right[10]
sd_cs, sd_sck, sd_miso, sd_mosi = sd_hdr[2], sd_hdr[3], sd_hdr[4], sd_hdr[5]
spi_y = M(0, 23)[1]
for i, (src, dst) in enumerate([(bb_cs, sd_cs), (bb_sck, sd_sck), (bb_miso, sd_miso), (bb_mosi, sd_mosi)]):
    lane_x = M(69.5, 0)[0] + i * 8
    wire([src, (M(69.5, 0)[0] + i * 8, src[1]), (lane_x, spi_y + i * 6),
          (M(36.5, 0)[0] - 18 + i * 4, spi_y + i * 6), (dst[0], sd_cs[1]) if False else (dst[0], dst[1])], C_SPI, 1.5)
    # approach pad from above
# redo cleanly: each lane runs horizontally at its own y, then straight down into its pad column
# (the above wires end at dst y already; they are overlapped by the cleaner route below)
for i, (src, dst) in enumerate([(bb_cs, sd_cs), (bb_sck, sd_sck), (bb_miso, sd_miso), (bb_mosi, sd_mosi)]):
    lane_y = M(0, 23)[1] + i * 7
    top_x = M(69.5, 0)[0] + i * 8
    left_x = M(34, 0)[0] - 6 + i * 6
    wire([src, (top_x, src[1]), (top_x, lane_y), (left_x, lane_y), (left_x, lane_y),
          (left_x, sd_cs[1]), (dst[0], dst[1])] if i == 0 else
         [src, (top_x, src[1]), (top_x, lane_y), (left_x, lane_y), (left_x, dst[1]), dst], C_SPI, 1.5)

# ---- USART1 (green): PA9 TX -> GPS RXD ; GPS TXD -> PA10 RX
bb_pa9, bb_pa10 = bb_right[11], bb_right[12]
gps_txd, gps_rxd = gps_hdr[2], gps_hdr[3]
u1_y = M(0, 49)[1]
wire([bb_pa9, (M(70, 0)[0] + 36, bb_pa9[1]), (M(70, 0)[0] + 36, u1_y), (gps_rxd[0], u1_y), gps_rxd], C_U1, 1.7)
wire([gps_txd, (gps_txd[0], gps_txd[1] + 10), (M(35, 0)[0] - 14, gps_txd[1] + 10) if False else (gps_txd[0], gps_txd[1] + 10),
      ], C_U1, 1.7) if False else None
wire([gps_txd, (gps_txd[0], M(0, 51.5)[1]), (M(70, 0)[0] + 28, M(0, 51.5)[1]), (M(70, 0)[0] + 28, bb_pa10[1]), bb_pa10], C_U1, 1.7)
# PPS stub (NC)
gps_pps = gps_hdr[4]
wire([gps_pps, (gps_pps[0], gps_pps[1] - 10)], C_GPIO, 1.2, dash="3 2")
tag(gps_pps[0] + 6, gps_pps[1] - 14, "PPS_NC", C_GPIO, anchor="left", size=7.0)

# ---- USART2 + E22 control: PA2 TX -> RXD, PA3 RX <- TXD, PB4 M0, PB5 M1, PB6 AUX
bb_pa2, bb_pa3, bb_pb4, bb_pb5, bb_pb6 = bb_right[13], bb_right[14], bb_right[15], bb_right[16], bb_right[17]
e22_m0, e22_m1, e22_aux = e22_pins["M0"], e22_pins["M1"], e22_pins["AUX"]
u2_pairs = [(bb_pa2, e22_pins["RXD"], C_U2), (bb_pa3, e22_pins["TXD"], C_U2),
            (bb_pb4, e22_m0, C_GPIO), (bb_pb5, e22_m1, C_GPIO), (bb_pb6, e22_aux, C_GPIO)]
for i, (src, dst, col) in enumerate(u2_pairs):
    lane_y = M(0, 9.5)[1] + i * 6.5
    top_x = M(70, 0)[0] + 44 + i * 7
    wire([src, (top_x, src[1]), (top_x, lane_y), (dst[0], lane_y), dst], col, 1.5)

# ---- Control ties: PB0 -> 330 Ω -> LED ; PB7 -> buzzer I/O ; PA0 <- KEY ; PA4 <- divider ; SWD
bb_pb0 = bb_right[18]
bb_pb7 = bb_right[19]
pb0_lane_y = M(0, 45)[1]
wire([bb_pb0, (M(70, 0)[0] + 88, bb_pb0[1]), (M(70, 0)[0] + 88, pb0_lane_y),
      (M(104, 0)[0] - 6, pb0_lane_y), (M(104, 0)[0] - 6, r330_y), (r330_x, r330_y), ], C_GPIO, 1.5)
bb_pb7 = bb_right[19]
bz_io = buz_hdr["I/O"]
pb7_lane_y = M(0, 97.5)[1]
wire([bb_pb7, (M(70, 0)[0] + 96, bb_pb7[1]), (M(70, 0)[0] + 96, pb7_lane_y),
      (bz_io[0] + 8, pb7_lane_y), (bz_io[0] + 8, bz_io[1]), bz_io], C_GPIO, 1.5)
# 330 Ω -> LED anode (draw explicit lead)
wire([(r330_x, r330_y), (r330_x, led_y - 18), (led_x + 12, led_y - 18), (led_x + 12, led_y)], C_GPIO, 1.5) if False else None
# PA0 -> KEY (left header pin 6); route under MCU bay along y=99 mm
pa0_src = bb_left[5]
wire([pa0_src, (M(66, 0)[0] - 14, pa0_src[1]), (M(66, 0)[0] - 14, M(0, 98.4)[1]), (ky_x, M(0, 98.4)[1]),
      (ky_x, ky_y + 12)], C_GPIO, 1.4)
# PA4 -> ADC_BAT node at divider mid
adc_node = M(104, 94)
wire([bb_left[6], (M(66, 0)[0] - 6, bb_left[6][1]), (M(66, 0)[0] - 6, M(0, 95.4)[1]),
      (adc_node[0], M(0, 95.4)[1]), adc_node], C_GPIO, 1.4)
# SWD: NRST (pin 3), PA13 (pin 4), PA14 (pin 5) -> J8 header
swdio_h, swclk_h, nrst_h = swd_hdr["SWDIO"], swd_hdr["SWCLK"], swd_hdr["NRST"]
for pin_i, dst in [(2, nrst_h), (3, swdio_h), (4, swclk_h)]:
    src = bb_left[pin_i]
    lx = M(67, 0)[0] - 22 - (pin_i * 6)
    wire([src, (M(67, 0)[0] - 4 - pin_i * 2, src[1]), (M(67, 0)[0] - 4 - pin_i * 2, dst[1] + 10),
          (dst[0], dst[1] + 10), dst], C_GPIO, 1.2)
st_3v3 = swd_hdr["3V3*"]
wire([st_3v3, (st_3v3[0], st_3v3[1] + 12)], C_OFF, 1.2, dash="3 2")
# GND left header pin 2 -> gnd rail at M(64, *)? use vertical down to gnd_bus
bb_gnd = bb_left[1]
wire([bb_gnd, (M(65, 0)[0] - 24, bb_gnd[1]), (M(65, 0)[0] - 24, M(0, 93)[1]) if False else (M(65, 0)[0] - 24, gnd_bus_y)], C_GND, 1.3)

# ---- PB0 wire actually needs to reach 330R; simplify: drop the earlier PB0 route and draw a clean one
# PB0 comes from the last right-header pin: go down right edge of BlackPill bay, then right to 330R.
wire([bb_pb0, (M(70, 0)[0] + 92, bb_pb0[1]), (M(70, 0)[0] + 92, M(0, 44)[1]),
      (r330_x, M(0, 44)[1]), (r330_x, r330_y)], C_GPIO, 1.5)

# ================================================================ GROUND STATION SIDE BOX
GS_X, GS_Y, GS_W, GS_H = 1460, 80, 916, 1040
panel(GS_X, GS_Y, GS_W, GS_H,
      "GROUND STATION — off-payload (separate assembly, not on the payload perfboard)",
      "second E22-400T30D-V2 + second 3 dBi antenna → E15-USB-T2 USB-TTL → PC · RF link only, shares no ground wire with payload")

# ground antenna
ga_x, ga_y = GS_X + 60, GS_Y + 190
elems.append(poly([(ga_x, ga_y), (ga_x - 8, ga_y - 80), (ga_x + 10, ga_y - 160),
                   (ga_x - 4, ga_y - 230)], C_RF, 3.4))
elems.append(f'<circle cx="{fmt(ga_x)}" cy="{fmt(ga_y)}" r="7" fill="#cbd5e1" stroke="#475569" stroke-width="1.3"/>')
elems.append(text(ga_x + 26, ga_y - 150, "Ground antenna", size=10.2, fill=INK, weight="bold"))
elems.append(text(ga_x + 26, ga_y - 134, "3 dBi flexible · 433 MHz omni", size=8.6, fill=BODY))
elems.append(text(ga_x + 26, ga_y - 119, "SMA male → ground E22 SMA-K", size=8.6, fill=BODY))
elems.append(text(ga_x + 26, ga_y - 104, "13.5 cm · clear of metal", size=8.6, fill=MUTED))

# ground E22
ge_x, ge_y = GS_X + 260, GS_Y + 170
module(ge_x, ge_y, 220, 260, "E22-400T30D-V2 — ground RX", "433 MHz · 30 dBm TX · same channel, 9.6 kbps",
       fill="#fdf2f8", stroke=C_RF, sw=1.6, title_size=10.0, sub_size=7.8, title_y=16, sub_y=29)
elems.append(rect(ge_x + 40, ge_y + 46, 120, 58, fill="#e2e8f0", stroke="#64748b", sw=1.1, rx=3))
elems.append(text(ge_x + 100, ge_y + 80, "E22 shield", size=7.6, fill=BODY, anchor="middle"))
# 1x7 header along bottom
ge_pins = {}
for i, lab in enumerate(["M0", "M1", "RXD", "TXD", "AUX", "VCC", "GND"]):
    px = ge_x + 22 + i * 29
    ge_pins[lab] = (px, ge_y + 200)
    pin(px, ge_y + 200, color=C_RF, r=3.0, fill="#ffffff")
    elems.append(text(px, ge_y + 216, lab, size=6.6, fill=BODY, anchor="middle"))
# SMA-K on top edge
ge_sma = (ge_x + 110, ge_y)
elems.append(rect(ge_sma[0] - 13, ge_sma[1] - 16, 26, 16, fill="#cbd5e1", stroke="#475569", sw=1.1, rx=2))
wire([ge_sma, (ge_sma[0], ge_y - 40), (ga_x, ge_y - 40), (ga_x, ga_y)], C_RF, 2.6)
elems.append(text(ge_x + 140, ge_y - 24, "RF_433_GND · SMA", size=7.6, fill=C_RF, weight="bold"))

# external 5 V 2 A supply
ps_x, ps_y = ge_x + 20, ge_y + 320
module(ps_x, ps_y, 250, 100, "External 5 V 2 A supply", "not USB-powered (TX 515 mA > 500 mA)",
       fill="#fff7ed", stroke=C_5V, sw=1.4, title_size=9.2, sub_size=7.6, title_y=16, sub_y=30)
ps_pos = (ps_x + 60, ps_y + 100)
ps_neg = (ps_x + 190, ps_y + 100)
pin(ps_pos[0], ps_pos[1], color=C_5V, r=3.4)
pin(ps_neg[0], ps_neg[1], color=C_GND, r=3.4)
elems.append(text(ps_pos[0], ps_pos[1] + 16, "+", size=9.0, fill=C_5V, anchor="middle", weight="bold"))
elems.append(text(ps_neg[0], ps_neg[1] + 16, "−", size=9.0, fill=C_GND, anchor="middle", weight="bold"))

# E15-USB-T2
e15_x, e15_y = ge_x + 300, GS_Y + 390
module(e15_x, e15_y, 250, 190, "E15-USB-T2", "USB-TTL · replaces CP2102",
       fill="#eff6ff", stroke=C_U2, sw=1.4, title_size=10.2, sub_size=7.8, title_y=16, sub_y=30)
e15_pins = {}
for i, lab in enumerate(["GND", "RXD", "TXD"]):
    px = e15_x + 22 + i * 30
    e15_pins[lab] = (px, e15_y + 150)
    pin(px, e15_y + 150, color=C_GPIO, r=3.0)
    elems.append(text(px, e15_y + 168, lab, size=6.8, fill=BODY, anchor="middle"))
e15_usb = (e15_x + 250, e15_y + 90)
elems.append(rect(e15_usb[0] - 12, e15_usb[1] - 10, 22, 20, fill="#cbd5e1", stroke="#475569", sw=1.1, rx=2))
elems.append(text(e15_x + 125, e15_y + 104, "PC USB 5 V in", size=7.6, fill=MUTED, anchor="middle"))

# PC
pc_x, pc_y = e15_x + 330, GS_Y + 390
module(pc_x, pc_y, 230, 190, "PC", "Python viewer + CSV logger",
       fill="#ffffff", stroke="#1e293b", sw=1.5, title_size=10.2, sub_size=7.8, title_y=16, sub_y=30)
pc_usb = (pc_x + 40, pc_y + 90)
elems.append(rect(pc_usb[0] - 12, pc_usb[1] - 10, 24, 20, fill="#cbd5e1", stroke="#475569", sw=1.1, rx=2))
elems.append(text(pc_x + 8, pc_y + 140, "USB serial 115200 · 5 Hz view", size=7.6, fill=BODY))
elems.append(text(pc_x + 8, pc_y + 156, "loss < 2 % · match air rate", size=7.6, fill=MUTED))

# ground wiring
ge_txd = ge_pins["TXD"]
ge_rxd = ge_pins["RXD"]
ge_gnd = ge_pins["GND"]
ge_vcc = ge_pins["VCC"]
wire([ge_vcc, (ge_vcc[0], ge_y + 240), (ps_pos[0], ge_y + 240), ps_pos], C_5V, 2.2)
wire([ge_gnd, (ge_gnd[0], ge_y + 230), (ps_neg[0], ge_y + 230), ps_neg], C_GND, 2.0)
# E22 TXD -> E15 RXD; E15 TXD -> E22 RXD; grounds common
wire([ge_txd, (ge_txd[0], ge_y + 260), (e15_pins["RXD"][0], ge_y + 260), e15_pins["RXD"]], C_U2, 2.0)
wire([e15_pins["TXD"], (e15_pins["TXD"][0], ge_y + 270), (ge_rxd[0], ge_y + 270), ge_rxd], C_U2, 2.0)
wire([ge_gnd, (ge_gnd[0], ge_y + 230), (e15_pins["GND"][0], ge_y + 230), e15_pins["GND"]], C_GND, 1.8)
# E15 USB -> PC USB
wire([e15_usb, (pc_usb[0], e15_usb[1]), pc_usb], C_U2, 2.0)
# labels on ground UART
elems.append(text(e15_x + 10, ge_y + 252, "GS_UART_TX / GS_UART_RX · 3.3 V TTL", size=7.6, fill=C_U2, weight="bold"))
elems.append(text(pc_usb[0] - 8, e15_usb[1] - 14, "GS_USB", size=7.4, fill=C_U2, weight="bold", anchor="end"))

# notes box in ground station
notes_x, notes_y = GS_X + 40, GS_Y + 690
elems.append(rect(notes_x, notes_y, GS_W - 80, 300, fill="#ffffff", stroke="#cbd5e1", sw=1.1, rx=5))
elems.append(text(notes_x + 14, notes_y + 24, "Ground station notes", size=11.0, fill=INK, weight="bold"))
gnotes = [
    "RF link: payload antenna ↔ ground antenna (433 MHz, 3 dBi each) — RF only, no payload ground wire.",
    "Ground E22 needs external 5 V 2 A: TX 515 mA exceeds USB 500 mA.",
    "E15-USB-T2: PC USB 5 V in; UART 3.3 V; common ground with ground E22 only (GND_GS).",
    "Ground E22 M0/M1: strapped at bench to match payload air rate (not payload wiring).",
    "USB serial 115200 to PC · live 5 Hz view · CSV log · loss < 2 %.",
    "This assembly is NOT on the payload perfboard and shares no ground with it.",
]
for i, ln in enumerate(gnotes):
    elems.append(text(notes_x + 14, notes_y + 52 + i * 24, f"•  {ln}", size=8.8, fill=BODY))
# simple ground-station block sketch divider
elems.append(text(notes_x + 14, notes_y + 210, "Block order:", size=9.6, fill=INK, weight="bold"))
elems.append(text(notes_x + 14, notes_y + 232,
                  "Ground antenna (3 dBi) → ground E22-400T30D-V2 → E15-USB-T2 → PC",
                  size=9.0, fill=C_RF, weight="bold"))
elems.append(text(notes_x + 14, notes_y + 256,
                  "External 5 V 2 A → ground E22 VCC/GND; PC USB → E15 USB.",
                  size=8.8, fill=BODY))
elems.append(text(notes_x + 14, notes_y + 280,
                  "No TP4056, no batteries, no payload modules in this box.",
                  size=8.8, fill=C_OFF))

# ================================================================ CLEARANCE / CONFLICT NOTES
# side panel bottom-left under board
notes2_x, notes2_y = 24, 1140
elems.append(rect(notes2_x, notes2_y, 1410, 36, fill="#fffbeb", stroke="#d97706", sw=1.0, rx=5))
elems.append(text(notes2_x + 12, notes2_y + 23,
                  "Clearance checks: 2S holder occupies left 64 mm, BMS raised on holder cover (4 mm stand-off); "
                  "L7805 heatsink 30 × 22 mm at (48–78, 68–90) keeps ≥ 8 mm to DC131 body; E22 antenna at right edge "
                  "clears 1.2 m minimum? no — mount antenna clear of metal; SMA bulkhead at (136, 18) on board edge.",
                  size=8.2, fill="#78350f"))

# ================================================================ FOOTER
elems.append(text(28, 1584,
                  "Generated by hardware/make_assembly.py from hardware/wiring.md, hardware/schematic.svg and "
                  "docs/blueprint.canvas (38 nodes = 6 groups + 32 text cards, 26 edges) — do not hand-edit. "
                  "Perfboard build (#48): status LED PB0 + 330 Ω and buzzer PB7 in build; separation servo deferred (#67), PA5 free; "
                  "TP4056 ×3 offline only.",
                  size=8.6, fill="#64748b"))

# ================================================================ ASSEMBLE
svg = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="svgTitle svgDesc">',
    '<title id="svgTitle">EE304 payload physical assembly — perfboard build (issue #74)</title>',
    '<desc id="svgDesc">Top-view physical assembly of the EE304 payload on a 138 x 100 mm perfboard: 2S 18650 holder, 2S BMS, DC131 DPST switch, L7805 TO-220 with heatsink and C1-C3, INA219, STM32F411CEU6 BlackPill V3.1 with 2x20 headers and SWD header, BMI088 Shuttle 3.0, MS5611 GY-63, microSD module, GY-NEO7MV GPS, E22-400T30D-V2 with SMA bulkhead and 433 MHz antenna, status LED with 330 ohm on PB0, active buzzer on PB7, KEY on PA0, PA4 battery divider, C1-C10 decoupling, and a separate ground station box (second E22, 3 dBi antenna, external 5 V 2 A supply, E15-USB-T2, PC). Colour-coded wiring runs match hardware/wiring.md. Generated by hardware/make_assembly.py.</desc>',
    '<g id="background-and-panels">',
    *elems,
    '</g>',
    '<g id="wiring-runs">',
    *wires,
    '</g>',
    '<g id="pads-pins-tags">',
    *top,
    '</g>',
    '</svg>',
]

out = Path(__file__).resolve().parent / "assembly.svg"
out.write_text("\n".join(svg) + "\n", encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
