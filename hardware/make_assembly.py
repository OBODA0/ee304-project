#!/usr/bin/env python3
"""Generate hardware/assembly.svg — physical assembly of the EE304 payload (perfboard build).

Sources of truth:
  - hardware/wiring.md (nets, pins, refs, power tree, ground-station box)
  - hardware/schematic.svg / hardware/make_schematic.py (palette and signal classes)
  - hardware/assembly.md (documented geometry; keep in sync)
  - issue #74

Run from the repo root:  python3 hardware/make_assembly.py
Output is deterministic (no timestamps), so `git diff` shows real changes only.

Geometry: assumed 180 x 120 mm perfboard at 6 px/mm, 2.54 mm grid. All module
rectangles are in mm from the board's top-left corner. The script self-checks that
module boxes never overlap, stay inside the board outline, and clear the mounting
holes before writing the SVG.
"""

from pathlib import Path
from xml.sax.saxutils import escape

# ---------------------------------------------------------------- canvas / board
W, H = 2500, 1640
FONT = "DejaVu Sans, Liberation Sans, Arial, Helvetica, sans-serif"
PPM = 6.0
BW, BH = 180.0, 120.0                       # board size, mm
BX, BY = 80.0, 260.0                        # board top-left, px
PITCH = 2.54

INK = "#0f172a"
BODY = "#334155"
MUTED = "#475569"
PANEL_BG = "#f8fafc"
PANEL_BD = "#94a3b8"
BOX_BD = "#334155"
C_PWR = "#dc2626"
C_5V = "#ea580c"
C_3V3 = "#1d4ed8"
C_GND = "#64748b"
C_I2C = "#7c3aed"
C_SPI = "#0e7490"
C_U1 = "#059669"
C_U2 = "#4d7c0f"
C_GPIO = "#334155"
C_RF = "#db2777"
C_OFF = "#b45309"

bg = []
body = []
wires = []
top = []


def fmt(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"


def esc(s):
    return escape(str(s))


def text(x, y, s, size=10, fill=BODY, weight="normal", anchor="start", rot=None):
    a = [f'x="{fmt(x)}"', f'y="{fmt(y)}"', f'font-family="{FONT}"',
         f'font-size="{fmt(size)}"', f'fill="{fill}"', f'text-anchor="{anchor}"']
    if weight != "normal":
        a.append(f'font-weight="{weight}"')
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


def line(x1, y1, x2, y2, color, width=1.4, dash=None):
    a = [f'x1="{fmt(x1)}"', f'y1="{fmt(y1)}"', f'x2="{fmt(x2)}"', f'y2="{fmt(y2)}"',
         f'stroke="{color}"', f'stroke-width="{fmt(width)}"', f'stroke-linecap="round"']
    if dash:
        a.append(f'stroke-dasharray="{dash}"')
    return f'<line {" ".join(a)}/>'


def poly(points, color, width=1.8, dash=None):
    pts = " ".join(f"{fmt(x)},{fmt(y)}" for x, y in points)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<polyline points="{pts}" fill="none" stroke="{color}" '
            f'stroke-width="{fmt(width)}" stroke-linejoin="round" '
            f'stroke-linecap="round"{d}/>')


def T(mx, my, s, size=6.4, fill=BODY, weight="normal", anchor="start", rot=None):
    return text(BX + mx * PPM, BY + my * PPM, s, size=size, fill=fill, weight=weight,
                anchor=anchor, rot=rot)


def R(mx, my, mw, mh, **kw):
    return rect(BX + mx * PPM, BY + my * PPM, mw * PPM, mh * PPM, **kw)


def L(mx1, my1, mx2, my2, color, width=1.4, dash=None):
    return line(BX + mx1 * PPM, BY + my1 * PPM, BX + mx2 * PPM, BY + my2 * PPM,
                color, width, dash=dash)


SEGMENTS = []   # (x1, y1, x2, y2, color, stub) in mm, for connectivity self-checks


def wire(points_mm, color, width=1.5, dash=None, stub=False):
    pts = [(BX + x * PPM, BY + y * PPM) for x, y in points_mm]
    for (x1, y1), (x2, y2) in zip(points_mm, points_mm[1:]):
        SEGMENTS.append((x1, y1, x2, y2, color, stub))
    if dash:
        wires.append(poly(pts, color, width, dash=dash))
    else:
        wires.append(poly(pts, "#f4e9d8", width + 2.8))
        wires.append(poly(pts, color, width))


def pad(mx, my, color=BODY, r_px=2.7):
    x, y = BX + mx * PPM, BY + my * PPM
    top.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r_px)}" fill="#ffffff" '
               f'stroke="{color}" stroke-width="1.4"/>')


def dot(mx, my, color, r_px=3.0):
    x, y = BX + mx * PPM, BY + my * PPM
    top.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r_px)}" fill="{color}" '
               f'stroke="#ffffff" stroke-width="1.0"/>')


def tag(mx, my, label, color, anchor="left", size=6.0):
    x, y = BX + mx * PPM, BY + my * PPM
    w = len(label) * size * 0.60 + 8
    h = 13
    rx = x if anchor == "left" else x - w
    top.append(rect(rx, y - h / 2, w, h, fill=color, stroke=color, sw=0.7, rx=3))
    top.append(text(rx + w / 2, y + size * 0.36, label, size=size, fill="#ffffff",
                    weight="bold", anchor="middle"))
    return (rx + w) if anchor == "left" else rx


def gnd_symbol(mx, my, color=C_GND, scale=0.9):
    x, y = BX + mx * PPM, BY + my * PPM
    top.append(line(x, y, x, y + 8 * scale, color, 1.4))
    top.append(line(x - 8 * scale, y + 8 * scale, x + 8 * scale, y + 8 * scale, color, 1.4))
    top.append(line(x - 5 * scale, y + 12 * scale, x + 5 * scale, y + 12 * scale, color, 1.4))
    top.append(line(x - 2 * scale, y + 16 * scale, x + 2 * scale, y + 16 * scale, color, 1.4))


MODULE_BOXES = []


def box(name, x, y, w, h):
    MODULE_BOXES.append((name, x, y, w, h))


# ================================================================ BACKGROUND
bg.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
bg.append(text(28, 36, "EE304 payload — physical assembly (perfboard build)", size=22,
               fill=INK, weight="bold"))
bg.append(text(28, 60, "Top view · assumed 180 × 120 mm perfboard at 6 px/mm · 2.54 mm grid · "
                       "module layout, harness and separate ground station · rev 2026-12-29",
               size=10.2, fill=MUTED))

legend_items = [
    ("2S / switch in", C_PWR, None), ("5 V rail", C_5V, None), ("3.3 V / logic", C_3V3, None),
    ("GND (star)", C_GND, None), ("I2C1", C_I2C, None), ("SPI2", C_SPI, None),
    ("USART1 GPS", C_U1, None), ("USART2 E22", C_U2, None), ("GPIO / control / SWD", C_GPIO, None),
    ("RF 433 MHz", C_RF, None), ("offline / NC", C_OFF, "4 2"),
]
bg.append(rect(830, 12, 1646, 54, fill="#f8fafc", stroke="#cbd5e1", sw=1.0, rx=6))
lx, ly = 848, 30
for name, col, dash in legend_items:
    bg.append(line(lx, ly, lx + 16, ly, col, 2.0, dash=dash))
    bg.append(text(lx + 21, ly + 3, name, size=8.2, fill=BODY))
    lx += 21 + len(name) * 4.6 + 14
bg.append(text(848, 54, "Crossings: the run on top carries a board-coloured halo. Component refs "
                        "follow hardware/wiring.md. Pin order is illustrative — verify silkscreen.",
               size=8.0, fill=MUTED))

bg.append(rect(24, 80, 1280, 1080, fill=PANEL_BG, stroke=PANEL_BD, sw=1.3, rx=8))
bg.append(text(44, 106, "PAYLOAD — perfboard 180 × 120 mm (assumed), 7 mounting holes, M3 standoffs",
               size=14.5, fill=INK, weight="bold"))
bg.append(text(44, 124, "in-build modules · J1–J15 headers · C1–C10 decoupling · LED1 PB0 + LED2 PB1 "
                        "(330 Ω each) · buzzer PB7 · onboard KEY PA0 · SWD 3-pin, no NRST · no servo (PA5 free)",
               size=8.8, fill=MUTED))
bg.append(rect(1328, 80, 1148, 1080, fill=PANEL_BG, stroke=PANEL_BD, sw=1.3, rx=8))
bg.append(text(1348, 106, "GROUND STATION — off-payload (separate side box, not on the payload board)",
               size=14.5, fill=INK, weight="bold"))
bg.append(text(1348, 124, "second E22-400T30D-V2 + 3 dBi antenna → E15-USB-T2 → PC · RF link only, "
                          "shares no ground wire with the payload",
               size=8.8, fill=MUTED))

# ================================================================ PERFBOARD
bx, by = BX, BY
bpx, bpy = BW * PPM, BH * PPM
body.append(rect(bx + 6, by + 7, bpx, bpy, fill="#000000", stroke="none", sw=0, rx=6, opacity=0.12))
body.append(rect(bx, by, bpx, bpy, fill="#f4e9d8", stroke="#8a6d3b", sw=1.8, rx=5))
grid = []
nx = int(BW / PITCH)
ny = int(BH / PITCH)
for ix in range(nx + 1):
    for iy in range(ny + 1):
        gx = bx + 5.0 + ix * PITCH * PPM
        gy = by + 5.0 + iy * PITCH * PPM
        if gx > bx + bpx - 5 or gy > by + bpy - 5:
            continue
        grid.append(f'<circle cx="{fmt(gx)}" cy="{fmt(gy)}" r="1.0" fill="#c9b48e"/>')
body.append('<g id="pad-grid" opacity="0.85">' + "".join(grid) + "</g>")

HOLES = [(75, 10), (140, 16), (48, 68), (88, 68), (88, 104), (166, 112), (170, 104)]
for hx_mm, hy_mm in HOLES:
    hx, hy = bx + hx_mm * PPM, by + hy_mm * PPM
    body.append(f'<circle cx="{fmt(hx)}" cy="{fmt(hy)}" r="11" fill="#d9c7a4" '
                f'stroke="#8a6d3b" stroke-width="1.2"/>')
    body.append(f'<circle cx="{fmt(hx)}" cy="{fmt(hy)}" r="6.2" fill="#ffffff" '
                f'stroke="#8a6d3b" stroke-width="1.4"/>')

for mm in range(0, 181, 10):
    tx = bx + mm * PPM
    bg.append(line(tx, by - 5, tx, by, "#8a6d3b", 1.1))
    bg.append(text(tx, by - 8, f"{mm}", size=6.2, fill="#7c6338", anchor="middle"))
for mm in range(0, 121, 10):
    ty = by + mm * PPM
    bg.append(line(bx - 5, ty, bx, ty, "#8a6d3b", 1.1))
    bg.append(text(bx - 8, ty + 2.4, f"{mm}", size=6.2, fill="#7c6338", anchor="end"))
bg.append(text(bx, by - 28, "A · 2S pack + BMS + DC131 (power in)", size=8.4, fill=MUTED, weight="bold"))
bg.append(text(bx + 380, by - 28, "B · MCU + microSD + GPS + E22 (top edge)", size=8.4, fill=MUTED, weight="bold"))
bg.append(text(bx + 760, by - 28, "C · sensors + 5 V + user I/O", size=8.4, fill=MUTED, weight="bold"))
# off-board 433 MHz whip on the SMA-J bulkhead + callout in the top margin
antx, anty = bx + 178 * PPM, by
bg.append(poly([(antx, anty), (antx - 18, 215), (antx + 8, 180), (antx - 6, 150)], C_RF, 3.0))
bg.append(text(1162, 174, "SMA-J bulkhead at (176, 0)", size=6.4, fill=MUTED, weight="bold"))
bg.append(text(1162, 188, "433 MHz 3 dBi flexible, 13.5 cm", size=7.2, fill=C_RF, weight="bold"))
bg.append(text(1162, 202, "SMA male → bulkhead · clear of metal", size=6.4, fill=MUTED))
bg.append(text(1162, 215, "never TX without antenna", size=6.4, fill=C_OFF, weight="bold"))

# ================================================================ MODULES
# ---- microSD (J3) (4,4,32,24) — 1x6 header on bottom edge y=28
box("microSD", 4, 4, 32, 24)
body.append(R(4, 4, 32, 24, fill="#ecfeff", stroke=C_SPI, sw=1.4))
body.append(T(6, 8.8, "microSD (J3)", size=7.2, fill=INK, weight="bold"))
body.append(T(6, 11.7, "5 V · SPI2 · 16/32 GB", size=5.4, fill=MUTED))
body.append(T(6, 14.4, "verify 74LVC125A", size=5.2, fill=C_OFF))
body.append(R(8, 16.5, 24, 7, fill="#ffffff", stroke="#475569", sw=1.0, rx=2))
body.append(R(21, 18, 9, 4, fill="#fef3c7", stroke="#b45309", sw=1.0, rx=1.5, dash="3 1.5"))
body.append(T(16, 21.4, "card taped in", size=4.8, fill="#78350f", anchor="middle"))
sd_pads = [(17, "VCC"), (20, "CS"), (23, "SCK"), (26, "MISO"), (29, "MOSI"), (32, "GND")]

# ---- GPS (J4) (40,4,32,14) — header bottom edge y=18
box("GPS", 40, 4, 32, 14)
body.append(R(40, 4, 32, 14, fill="#ecfdf5", stroke=C_U1, sw=1.4))
body.append(T(42, 8.6, "GY-NEO7MV GPS (J4)", size=7.2, fill=INK, weight="bold"))
body.append(T(42, 11.4, "5 V · USART1 9600", size=5.6, fill=MUTED))
body.append(R(64, 9.2, 6, 6, fill="#e2e8f0", stroke="#64748b", sw=1.0, rx=1.5))
body.append(T(67, 12.8, "patch", size=4.2, fill=MUTED, anchor="middle"))
gps_xs = [44, 49, 54, 59, 64]
gps_lab = ["VCC", "GND", "TXD", "RXD", "PPS"]

# ---- J8 SWD (42,40,26,10) — pads bottom edge y=50
box("J8_SWD", 42, 40, 18, 10)
body.append(R(42, 40, 18, 10, fill="#f8fafc", stroke=C_GPIO, sw=1.2))
body.append(T(44, 43.6, "J8 SWD · 3-pin", size=6.4, fill=INK, weight="bold"))
body.append(T(44, 46.4, "no NRST · no 3V3", size=4.6, fill=MUTED))
swd_xs = [44, 49, 54]
swd_lab = ["SWDIO", "SWCLK", "GND"]

# ---- DC131 (J14) (4,34,36,14) — pads bottom edge y=48
box("DC131", 4, 34, 36, 14)
body.append(R(4, 34, 36, 14, fill="#fff1f2", stroke=C_PWR, sw=1.5))
body.append(T(6, 37.6, "DC131 DPST (J14)", size=7.0, fill=INK, weight="bold"))
body.append(T(6, 40.4, "arm · 6 A · 0 µA off", size=5.4, fill=MUTED))
body.append(R(31, 35.6, 4.5, 4.5, fill="#e2e8f0", stroke="#475569", sw=1.0, rx=1))
dc_xs = [10, 18, 26, 34]
dc_lab = ["OUT−", "IN−", "IN+", "OUT+"]

# ---- BMS (J13) (4,52,36,18)
box("BMS", 4, 52, 36, 18)
body.append(R(4, 52, 36, 18, fill="#fef2f2", stroke=C_PWR, sw=1.5))
body.append(T(6, 57.0, "2S BMS (J13)", size=7.4, fill=INK, weight="bold"))
body.append(T(6, 60.0, "5–10 A · OV/UV/short", size=5.6, fill=MUTED))
bms_top = {"P-": 18, "P+": 26}
bms_bot = {"B-": 10, "B1": 18, "B+": 26}

# ---- 2S holder (J12) (4,74,78,40) — horizontal cells
box("2S_holder", 4, 74, 78, 40)
body.append(R(4, 74, 78, 40, fill="#e2e8f0", stroke="#475569", sw=1.5))
body.append(T(32, 78.4, "2S 18650 holder (J12)", size=7.6, fill=INK, weight="bold"))
body.append(T(32, 81.8, "2× SERTEC 1500 mAh 20 C", size=5.8, fill=MUTED))
for cy in (90.8, 103.4):
    body.append(R(8, cy - 5.2, 68, 10.4, fill="#38bdf8", stroke="#0369a1", sw=1.2, rx=5, opacity=0.75))
    body.append(T(42, cy + 1.6, "18650 cell", size=5.6, fill="#0c4a6e", anchor="middle", weight="bold"))
holder_xs = {"B-": 10, "B1": 18, "B+": 26}

# ---- BlackPill V3.1 (J1) (78,4,21,53) — headers left/right, 2.54 mm pitch
box("BlackPill", 78, 4, 21, 53)
body.append(R(78, 4, 21, 53, fill="#ffffff", stroke="#1e293b", sw=1.6))
body.append(T(86.0, 48, "BlackPill V3.1 · STM32F411CEU6", size=7.2, fill=INK,
              weight="bold", anchor="start", rot=-90))
body.append(T(89.6, 48, "USB-C · 2×20 @ 2.54 mm", size=5.2, fill=MUTED, anchor="start", rot=-90))
body.append(R(85, 2.2, 7, 2.2, fill="#cbd5e1", stroke="#475569", sw=0.9, rx=1))
bp_left = ["5V", "PB10*", "PC13*", "NRST", "SWO*", "PA1", "PA13", "PA14",
           "PB12", "PB13", "PB14", "PB15", "PA9", "PA10", "PB1", "PA15*",
           "PA6*", "VBAT", "PA5*", "GND"]
bp_right = ["PA7*", "PA6*", "PA2", "PA3", "PB4", "PB5", "PB6", "PB8",
            "PB9", "PB0", "PB7", "PB11*", "PB2*", "PB3", "PA4", "GND",
            "PA8", "PA0", "3V3", "5V"]
bp_y = [7 + i * PITCH for i in range(20)]
for i, (lab, y) in enumerate(zip(bp_left, bp_y)):
    top.append(T(80.2, y + 0.7, lab, size=4.4, fill=BODY))
for i, (lab, y) in enumerate(zip(bp_right, bp_y)):
    top.append(T(96.8, y + 0.7, lab, size=4.4, fill=BODY, anchor="end"))

# ---- E22-400T30D-V2 (J2) (104,4,22,28) — header left edge
box("E22", 104, 4, 22, 28)
body.append(R(104, 4, 22, 28, fill="#fdf2f8", stroke=C_RF, sw=1.6))
body.append(T(112.5, 8.2, "E22-400T30D", size=6.6, fill=INK, weight="bold"))
body.append(T(112.5, 10.8, "433 MHz · 30 dBm", size=5.2, fill=MUTED))
body.append(R(117.5, 12.5, 6.5, 9, fill="#e2e8f0", stroke="#64748b", sw=1.0, rx=1.5))
body.append(T(120.7, 17.5, "E22", size=4.8, fill=BODY, anchor="middle"))
body.append(T(124.8, 25.2, "SMA-K", size=4.6, fill=MUTED, anchor="end"))
e22_lab = ["M0", "M1", "RXD", "TXD", "AUX", "VCC", "GND"]
e22_y = [10 + i * PITCH for i in range(7)]
for lab, y in zip(e22_lab, e22_y):
    top.append(T(106.2, y + 0.7, lab, size=4.8, fill=BODY))

# ---- MS5611 GY-63 (J6) (156,4,22,22) — header bottom edge y=26
box("MS5611", 156, 4, 22, 22)
body.append(R(156, 4, 22, 22, fill="#f5f3ff", stroke=C_I2C, sw=1.4))
body.append(T(158, 8.4, "MS5611 GY-63 (J6)", size=6.8, fill=INK, weight="bold"))
body.append(T(158, 11.0, "0x77 · 3.3 V · I2C", size=5.2, fill=MUTED))
body.append(f'<circle cx="{fmt(BX + 175 * PPM)}" cy="{fmt(BY + 16 * PPM)}" r="5" '
            f'fill="#cbd5e1" stroke="#64748b" stroke-width="1.0"/>')
ms_xs = [159, 162, 165, 168, 171, 174, 177]
ms_lab = ["VCC", "GND", "SCL", "SDA", "CSB", "SDO", "PS"]

# ---- BMI088 Shuttle 3.0 (J5) (131,30,24,26) — P2 left, P1 right
box("BMI088", 131, 30, 24, 26)
top.append(T(131.5, 28.8, "INT1 → PA8 · INT2 → PB3 (#80)", size=4.0, fill=MUTED, weight="bold"))
body.append(R(131, 30, 24, 26, fill="#f5f3ff", stroke=C_I2C, sw=1.4))
body.append(T(140.8, 52, "BMI088 Shuttle 3.0", size=6.6, fill=INK, weight="bold",
              anchor="start", rot=-90))
body.append(T(144.4, 52, "0x19 accel · 0x69 gyro", size=5.0, fill=MUTED, anchor="start", rot=-90))
bmi_p2 = ["CS", "SCK/SCL", "SDO", "SDI/SDA", "GPIO4", "GPIO5", "GPIO6", "GPIO7", "PROM_RW"]
bmi_p1 = ["VDD", "VDDIO", "GND", "GPIO0", "GPIO1", "GPIO2/INT1", "GPIO3/INT2"]
bmi_p2_y = [32 + i * PITCH for i in range(9)]
bmi_p1_y = [34 + i * PITCH for i in range(7)]
for lab, y in zip(bmi_p2, bmi_p2_y):
    top.append(T(133.2, y + 0.65, lab, size=4.2, fill=BODY))
for lab, y in zip(bmi_p1, bmi_p1_y):
    top.append(T(152.8, y + 0.65, lab, size=4.2, fill=BODY, anchor="end"))

# ---- INA219 (J7) (131,66,20,28) — header top edge y=66; terminals left edge
box("INA219", 131, 66, 20, 28)
body.append(R(131, 66, 20, 28, fill="#eff6ff", stroke=C_3V3, sw=1.4))
body.append(T(133, 73.8, "INA219 (J7)", size=7.0, fill=INK, weight="bold"))
body.append(T(133, 76.6, "0x40 · 5 V shunt", size=5.4, fill=MUTED))
body.append(R(129.4, 87.4, 1.5, 2.2, fill="#22c55e", stroke="#166534", sw=0.9, rx=0.7))
body.append(R(129.4, 90.8, 1.5, 2.2, fill="#22c55e", stroke="#166534", sw=0.9, rx=0.7))
box("INA_VIN+_term", 129.4, 87.4, 1.5, 2.2)
box("INA_VIN-_term", 129.4, 90.8, 1.5, 2.2)
body.append(T(133.6, 89.2, "VIN+", size=4.8, fill=BODY))
body.append(T(133.6, 92.6, "VIN−", size=4.8, fill=BODY))
ina_xs = [134, 137, 140, 143, 146, 149]
ina_lab = ["VCC", "GND", "SCL", "SDA", "A0", "A1"]

# ---- L7805 TO-220 + heatsink (J15) (98,64,30,22)
box("L7805_heatsink", 98, 64, 30, 22)
body.append(R(98, 64, 30, 22, fill="#94a3b8", stroke="#475569", sw=1.5, rx=3))
for i in range(12):
    fx = 99.0 + i * 2.4
    body.append(L(fx, 64.6, fx, 85.4, "#64748b", 1.3))
body.append(R(104.6, 67.2, 12.6, 14.4, fill="#1f2937", stroke="#0f172a", sw=1.4, rx=3))
body.append(T(110.9, 73.4, "L7805", size=7.2, fill="#ffffff", weight="bold", anchor="middle"))
body.append(T(110.9, 76.2, "TO-220", size=5.2, fill="#cbd5e1", anchor="middle"))
body.append(T(110.9, 79.2, "heatsink", size=5.0, fill="#94a3b8", anchor="middle", weight="bold"))
l78_pins = {"IN": (105, 86), "GND": (108, 86), "OUT": (112, 86)}

# ---- capacitors C1, C3, C2 below L7805 (explicitly wired)
box("C1", 99, 89, 4, 4)
body.append(R(99, 89, 4, 4, fill="#fde68a", stroke="#a16207", sw=1.0, rx=1.2))
body.append(T(101, 91.7, "C1", size=5.0, fill=INK, anchor="middle", weight="bold"))
box("C3", 117, 89, 3, 3)
body.append(R(117, 89, 3, 3, fill="#fde68a", stroke="#a16207", sw=1.0, rx=1.0))
body.append(T(118.5, 91.4, "C3", size=4.4, fill=INK, anchor="middle", weight="bold"))
box("C2", 110, 89, 4, 4)
body.append(f'<circle cx="{fmt(BX + 112 * PPM)}" cy="{fmt(BY + 91 * PPM)}" r="11" '
            f'fill="#fff7ed" stroke="#c2410c" stroke-width="1.3"/>')
body.append(T(112, 92.3, "C2", size=5.0, fill=INK, anchor="middle", weight="bold"))

# ---- decoupling caps near E22 (C4/C5), microSD (C6/C7), GPS (C8/C9)
for name, x, y, w, h, kind in [
        ("C4", 108, 36.5, 4, 4, "e"), ("C5", 114, 36.5, 4, 4, "c"),
        ("C6", 5, 29, 3.5, 3.5, "e"), ("C7", 10, 29, 3.5, 3.5, "c"),
        ("C8", 45, 19, 3.5, 3.5, "e"), ("C9", 50, 19, 3.5, 3.5, "c")]:
    box(name, x, y, w, h)
    if kind == "e":
        body.append(f'<circle cx="{fmt(BX + (x + w / 2) * PPM)}" cy="{fmt(BY + (y + h / 2) * PPM)}" '
                    f'r="{fmt(w * PPM / 2)}" fill="#fff7ed" stroke="#c2410c" stroke-width="1.2"/>')
    else:
        body.append(R(x, y, w, h, fill="#fde68a", stroke="#a16207", sw=1.0, rx=1.0))
    body.append(T(x + w / 2, y + h / 2 + 0.55, name, size=4.0, fill=INK, anchor="middle", weight="bold"))

# ---- user I/O: LED1 (D1 + 330 Ω) on PB0, LED2 (D2 + 330 Ω) on PB1, buzzer, PA4 divider.
#      KEY is the onboard BlackPill button on PA0 — no external part, no net (#80).
box("D1_LED", 156.3, 80.3, 3.4, 3.4)
body.append(f'<circle cx="{fmt(BX + 158 * PPM)}" cy="{fmt(BY + 82 * PPM)}" r="10" '
            f'fill="#ef4444" stroke="#7f1d1d" stroke-width="1.3"/>')
body.append(f'<circle cx="{fmt(BX + 158 * PPM)}" cy="{fmt(BY + 82 * PPM)}" r="4" '
            f'fill="#fca5a5" stroke="#7f1d1d" stroke-width="0.8"/>')
body.append(T(158, 87.6, "D1 LED", size=5.0, fill=BODY, anchor="middle", weight="bold"))
box("R330", 162, 84, 5, 2)
body.append(R(162, 84, 5, 2, fill="#fde68a", stroke="#a16207", sw=1.0, rx=1))
body.append(T(164.5, 82.8, "330 Ω", size=4.8, fill=INK, anchor="middle", weight="bold"))
box("D2_LED", 159.3, 92.3, 3.4, 3.4)
body.append(f'<circle cx="{fmt(BX + 161 * PPM)}" cy="{fmt(BY + 94 * PPM)}" r="10" '
            f'fill="#ef4444" stroke="#7f1d1d" stroke-width="1.3"/>')
body.append(f'<circle cx="{fmt(BX + 161 * PPM)}" cy="{fmt(BY + 94 * PPM)}" r="4" '
            f'fill="#fca5a5" stroke="#7f1d1d" stroke-width="0.8"/>')
body.append(T(161, 100.4, "D2 LED", size=5.0, fill=BODY, anchor="middle", weight="bold"))
box("R330_2", 165, 95, 5, 2)
body.append(R(165, 95, 5, 2, fill="#fde68a", stroke="#a16207", sw=1.0, rx=1))
body.append(T(167.5, 93.8, "330 Ω", size=4.8, fill=INK, anchor="middle", weight="bold"))
box("buzzer", 136, 98, 16, 14)
body.append(R(136, 98, 16, 14, fill="#f1f5f9", stroke=C_3V3, sw=1.3))
body.append(f'<circle cx="{fmt(BX + 145 * PPM)}" cy="{fmt(BY + 108.5 * PPM)}" r="13" '
            f'fill="#1f2937" stroke="#0f172a" stroke-width="1.1"/>')
body.append(f'<circle cx="{fmt(BX + 145 * PPM)}" cy="{fmt(BY + 108.5 * PPM)}" r="4" fill="#475569"/>')
body.append(T(136.8, 102.6, "buzzer", size=5.4, fill=INK, weight="bold"))
body.append(T(136.8, 105.2, "J11 · PB7", size=4.4, fill=MUTED))
box("R1", 125, 96, 3, 8)
body.append(R(125, 96, 3, 8, fill="#fde68a", stroke="#a16207", sw=1.0, rx=1))
body.append(T(128.6, 99.4, "R1 20k", size=4.4, fill=BODY, anchor="start", weight="bold"))
box("R2", 125, 107, 3, 8)
body.append(R(125, 107, 3, 8, fill="#fde68a", stroke="#a16207", sw=1.0, rx=1))
body.append(T(124.3, 112.0, "R2 10k", size=4.4, fill=BODY, anchor="end", weight="bold"))
box("C10", 132, 110, 3, 3)
body.append(R(132, 110, 3, 3, fill="#fde68a", stroke="#a16207", sw=1.0, rx=1))
body.append(T(133.5, 112.05, "C10", size=3.8, fill=INK, anchor="middle", weight="bold"))

# ---- RF bulkhead at top edge x=176
body.append(R(176.0, 0.0, 4.0, 3.6, fill="#cbd5e1", stroke="#475569", sw=1.2, rx=1))
body.append(f'<circle cx="{fmt(BX + 178 * PPM)}" cy="{fmt(BY + 1.8 * PPM)}" r="4" '
            f'fill="#ffffff" stroke="#475569" stroke-width="1.1"/>')
box("SMA_bulkhead", 176.0, 0.0, 4.0, 3.6)


# ================================================================ WIRING
# ---- RF coax E22 SMA-K → top-edge bulkhead
wire([(126, 20), (128, 20), (128, 2.5), (176, 2.5), (176, 1.5)], C_RF, 2.6)

# ---- H1: holder → BMS
for lab, col in (("B-", C_GND), ("B1", C_PWR), ("B+", C_PWR)):
    x = holder_xs[lab]
    wire([(x, 74), (x, 70)], col, 2.0, stub=(lab == "B-"))   # B- is a cell tap, not star GND
# ---- H2: BMS → DC131; DC131 OUT+ → L7805 IN + R1 top; OUT− → star
wire([(26, 52), (26, 48)], C_PWR, 2.2)
wire([(18, 52), (18, 48)], C_GND, 2.0, stub=True)   # pre-switch negative return
wire([(34, 48), (34, 50.2), (42, 50.2), (42, 72), (84, 72), (84, 95.5), (126.5, 95.5), (126.5, 96)], C_PWR, 2.2)
dot(34, 48, C_PWR)
dot(84, 88.0, C_PWR)
dot(126.5, 95.5, C_PWR)
wire([(10, 48), (2.5, 48)], C_GND, 1.8)
wire([(96, 116.5), (170, 116.5)], C_GND, 1.8)
dot(10, 48, C_GND)
dot(2.5, 48, C_GND)
wire([(84, 88.0), (105, 88.0), (105, 86)], C_PWR, 1.6)
wire([(101, 89), (101, 88.0)], C_PWR, 1.3)
wire([(101, 93), (101, 93.4), (96, 93.4)], C_GND, 1.3)
wire([(108, 86), (108, 87.2), (96, 87.2), (96, 116.5)], C_GND, 1.6)
wire([(112, 86), (112, 89)], C_5V, 1.6)
wire([(112, 86.6), (118.5, 86.6), (118.5, 89)], C_5V, 1.4)
wire([(112, 86.6), (130.15, 86.6), (130.15, 87.4)], C_5V, 1.8)
dot(112, 86.6, C_5V)
dot(118.5, 86.6, C_5V)
wire([(112, 93), (112, 93.4), (96, 93.4)], C_GND, 1.3)
wire([(118.5, 92), (118.5, 93.4), (112, 93.4)], C_GND, 1.3)

# ---- H3: 5 V bus from INA219 VIN−; branches to BlackPill, E22, microSD, GPS
wire([(129.4, 91.9), (129.05, 91.9), (129.05, 61.5), (103.3, 61.5)], C_5V, 2.2)
dot(129.4, 91.9, C_5V)
wire([(99, bp_y[19]), (103.3, bp_y[19]), (103.3, 61.5)], C_5V, 1.8)
dot(103.3, 61.5, C_5V)
# BlackPill 5V left i0 → top lane → microSD VCC / C6-C7 / GPS VCC / C8-C9
wire([(78, bp_y[0]), (77.2, bp_y[0]), (77.2, 1.4), (1.2, 1.4), (1.2, 28.8), (17, 28.8)], C_5V, 1.8)
wire([(17, 28), (17, 28.8)], C_5V, 1.2)
dot(17, 28.8, C_5V)
wire([(6.75, 28.8), (6.75, 29)], C_5V, 1.1)
wire([(11.75, 28.8), (11.75, 29)], C_5V, 1.1)
wire([(37.3, 1.4), (37.3, 18.8), (53.5, 18.8)], C_5V, 1.5)
dot(37.3, 1.4, C_5V)
wire([(44, 18.8), (44, 18)], C_5V, 1.4)
wire([(46.75, 18.8), (46.75, 19)], C_5V, 1.0)
wire([(51.75, 18.8), (51.75, 19)], C_5V, 1.0)
dot(37.3, 18.8, C_5V)
dot(44, 18.8, C_5V)
# E22 VCC → C4/C5 top rail → bus
wire([(104, 22.7), (103.1, 22.7), (103.1, 35.5), (122, 35.5)], C_5V, 1.5)
wire([(110, 35.5), (110, 36.5)], C_5V, 1.1)
wire([(116, 35.5), (116, 36.5)], C_5V, 1.1)
wire([(122, 35.5), (122, 61.5)], C_5V, 1.6)
dot(122, 61.5, C_5V)
dot(110, 35.5, C_5V)
dot(116, 35.5, C_5V)

# ---- H4: 3V3 rail from BlackPill right i18 → sensors, INA, buzzer
wire([(99, bp_y[18]), (102.5, bp_y[18]), (102.5, 60.0), (177, 60.0)], C_3V3, 2.0)
wire([(155, bmi_p1_y[0]), (157, bmi_p1_y[0]), (157, 60.0)], C_3V3, 1.4)
wire([(155, bmi_p1_y[1]), (158.2, bmi_p1_y[1]), (158.2, 60.0)], C_3V3, 1.4)
wire([(131, bmi_p2_y[2]), (129.8, bmi_p2_y[2]), (129.8, 60.0)], C_3V3, 1.3)
# BMI088 CS + GPIO5 I2C-mode straps → 3V3 (verify on Shuttle board)
wire([(131, bmi_p2_y[0]), (127.6, bmi_p2_y[0]), (127.6, 60.0)], C_3V3, 1.3)
wire([(131, bmi_p2_y[5]), (127.6, bmi_p2_y[5])], C_3V3, 1.3)
dot(127.6, bmi_p2_y[5], C_3V3)
dot(127.6, 60.0, C_3V3)
wire([(159, 26), (159, 60.0)], C_3V3, 1.4)
wire([(177, 26), (177, 60.0)], C_3V3, 1.3)
wire([(134, 66), (134, 60.0)], C_3V3, 1.4)
wire([(153, 60.0), (153, 95.7), (139, 95.7), (139, 98)], C_3V3, 1.4)
for x in (129.8, 134, 139, 153, 157, 158.2, 159, 177):
    dot(x, 60.0, C_3V3)

# ---- H5: I2C1 PB8/PB9 → BMI088, MS5611, INA219
wire([(99, bp_y[7]), (100.3, bp_y[7]), (100.3, 57.3), (165, 57.3)], C_I2C, 1.4)
wire([(99, bp_y[8]), (101.0, bp_y[8]), (101.0, 58.0), (168, 58.0)], C_I2C, 1.4)
wire([(131, bmi_p2_y[1]), (128.4, bmi_p2_y[1]), (128.4, 57.3)], C_I2C, 1.3)
wire([(131, bmi_p2_y[3]), (129.2, bmi_p2_y[3]), (129.2, 58.0)], C_I2C, 1.3)
wire([(165, 26), (165, 57.3)], C_I2C, 1.3)
wire([(168, 26), (168, 58.0)], C_I2C, 1.3)
wire([(140, 66), (140, 57.3)], C_I2C, 1.3)
wire([(143, 66), (143, 58.0)], C_I2C, 1.3)
for x in (128.4, 140, 165):
    dot(x, 57.3, C_I2C)
for x in (129.2, 143, 168):
    dot(x, 58.0, C_I2C)

# ---- BMI088 interrupts (#80): INT1 (P1 pin 6) → PA8, INT2 (P1 pin 7) → PB3.
#      Control nets, drawn as labelled stubs at both ends; H13 names the two ends.
wire([(155, bmi_p1_y[5]), (160.4, bmi_p1_y[5])], C_GPIO, 1.2)
tag(160.6, bmi_p1_y[5], "INT1", C_GPIO, anchor="left", size=4.4)
wire([(155, bmi_p1_y[6]), (160.4, bmi_p1_y[6])], C_GPIO, 1.2)
tag(160.6, bmi_p1_y[6], "INT2", C_GPIO, anchor="left", size=4.4)

# ---- H6: SPI2 PB12–PB15 (left pins 8..11) → microSD pads CS/SCK/MISO/MOSI
spi_dst = {"CS": 20, "SCK": 23, "MISO": 26, "MOSI": 29}
for i, (idx, name) in enumerate([(8, "CS"), (9, "SCK"), (10, "MISO"), (11, "MOSI")]):
    px = spi_dst[name]
    pin_y = bp_y[idx]
    lane_y = 30.2 + i * 0.8
    vx = 70.0 + i * 0.8
    wire([(px, 28), (px, lane_y), (vx, lane_y), (vx, pin_y), (78, pin_y)], C_SPI, 1.4)

# ---- H7: USART1 PA9/PA10 (left pins 12/13) → GPS RXD (59,18) / TXD (54,18)
wire([(78, bp_y[12]), (73.2, bp_y[12]), (73.2, 20.6), (59, 20.6), (59, 18)], C_U1, 1.5)
wire([(78, bp_y[13]), (74.0, bp_y[13]), (74.0, 21.4), (54, 21.4), (54, 18)], C_U1, 1.5)
# GPS PPS pad (64,18) → PA1 (left pin 5) — #80
wire([(64, 18), (64, 19.7), (78, 19.7)], C_GPIO, 1.4)

# ---- H8: USART2 + E22 control: PA2→RXD, PA3←TXD, PB4 M0, PB5 M1, PB6 AUX
for idx, dy, vx, col in [
        (2, 15.08, 103.6, C_U2), (3, 17.62, 103.0, C_U2),
        (4, 10.00, 102.2, C_GPIO), (5, 12.54, 101.4, C_GPIO), (6, 20.16, 100.6, C_GPIO)]:
    sy = bp_y[idx]
    wire([(99, sy), (vx, sy), (vx, dy), (104, dy)], col, 1.4)

# ---- H9: SWD 3-pin header — PA13 SWDIO, PA14 SWCLK, GND; no NRST, no 3V3 VAPP (#80)
wire([(78, bp_y[6]), (76.0, bp_y[6]), (76.0, 51.3), (44, 51.3), (44, 50)], C_GPIO, 1.4)
wire([(78, bp_y[7]), (76.8, bp_y[7]), (76.8, 52.3), (49, 52.3), (49, 50)], C_GPIO, 1.4)
wire([(54, 50), (54, 58.8)], C_GND, 1.4)

# ---- H10: user I/O — labelled stubs + local wires
wire([(162, 85), (160, 85), (160, 82), (159.7, 82)], C_GPIO, 1.4)
wire([(156.3, 82), (154.2, 82), (154.2, 84.2)], C_GND, 1.3, stub=True)
tag(154.2, 84.2, "GND", C_GND, anchor="right", size=4.4)
wire([(167, 85), (169.2, 85)], C_GPIO, 1.3)
tag(169.2, 85, "PB0", C_GPIO, anchor="left", size=4.4)
wire([(165, 96), (163, 96), (163, 94), (162.7, 94)], C_GPIO, 1.4)       # R330_2 → D2 anode
wire([(159.3, 94), (158.2, 94), (158.2, 96.0)], C_GND, 1.3, stub=True)   # D2 cathode → GND tag
tag(158.2, 96.0, "GND", C_GND, anchor="right", size=4.4)
wire([(170, 96), (172.2, 96)], C_GPIO, 1.3)
tag(172.2, 96, "PB1", C_GPIO, anchor="left", size=4.4)
wire([(78, bp_y[14]), (75.6, bp_y[14])], C_GPIO, 1.2)                     # BlackPill PB1 stub
tag(75.6, bp_y[14], "PB1", C_GPIO, anchor="right", size=4.4)
wire([(147, 98), (153.5, 98), (153.5, 116.5)], C_GND, 1.3)
wire([(143, 98), (143, 97.0)], C_GPIO, 1.2)
top.append(T(144.2, 96.8, "PB7", size=4.0, fill=C_GPIO, weight="bold"))
for idx, lab in ((9, "PB0"), (10, "PB7"), (13, "INT2"), (16, "INT1")):
    wire([(99, bp_y[idx]), (102.8, bp_y[idx])], C_GPIO, 1.2)
    tag(102.9, bp_y[idx], lab, C_GPIO, anchor="left", size=4.4)

# ---- H11: PA4 divider
wire([(126.5, 104), (126.5, 107)], C_PWR, 1.5)
wire([(126.5, 105.5), (133.5, 105.5), (133.5, 110)], C_GPIO, 1.4)
wire([(133.5, 113), (133.5, 116.5)], C_GND, 1.3)
wire([(126.5, 115), (126.5, 116.5)], C_GND, 1.5)
wire([(99, bp_y[14]), (105.5, bp_y[14]), (105.5, 63.0), (94.5, 63.0),
      (94.5, 94.4), (123.5, 94.4), (123.5, 105.5), (126.5, 105.5)], C_GPIO, 1.5)
dot(126.5, 105.5, C_GPIO)

# ---- H12: GND distribution
wire([(96, 116.5), (2.5, 116.5), (2.5, 2.6), (38.9, 2.6), (38.9, 33.2)], C_GND, 2.0)
wire([(32, 28), (32, 33.2)], C_GND, 1.3)
wire([(6.75, 32.5), (6.75, 33.2)], C_GND, 1.1)
wire([(11.75, 32.5), (11.75, 33.2)], C_GND, 1.1)
wire([(2.5, 33.2), (38.9, 33.2)], C_GND, 1.3)
# GPS GND rail y=23.2
wire([(49, 18), (49, 23.2)], C_GND, 1.3)
wire([(38.9, 23.2), (53.5, 23.2)], C_GND, 1.4)
wire([(46.75, 22.5), (46.75, 23.2)], C_GND, 1.0)
wire([(51.75, 22.5), (51.75, 23.2)], C_GND, 1.0)
wire([(38.9, 23.2), (38.9, 33.2)], C_GND, 1.2)
dot(38.9, 23.2, C_GND)
dot(38.9, 33.2, C_GND)
# E22 GND → C4/C5 bottom rail → GND lane
wire([(104, 25.24), (103.7, 25.24), (103.7, 41.5), (123, 41.5)], C_GND, 1.5)
wire([(110, 41.5), (110, 40.5)], C_GND, 1.1)
wire([(116, 41.5), (116, 40.5)], C_GND, 1.1)
wire([(123, 41.5), (123, 58.8)], C_GND, 1.4)
dot(123, 58.8, C_GND)
dot(110, 41.5, C_GND)
dot(116, 41.5, C_GND)
# GND lane y=58.8 from J8 GND (54,50) through spine x=96 to right margin
wire([(54, 58.8), (171, 58.8)], C_GND, 1.8)
wire([(96, 58.8), (96, 87.2)], C_GND, 1.8)
wire([(78, bp_y[19]), (75.8, bp_y[19]), (75.8, 58.8)], C_GND, 1.4)   # BlackPill left GND
wire([(99, bp_y[15]), (101.7, bp_y[15]), (101.7, 58.8)], C_GND, 1.4)  # BlackPill right GND
wire([(162, 26), (162, 58.8)], C_GND, 1.3)      # MS GND
wire([(171, 26), (171, 58.8)], C_GND, 1.3)      # MS CSB → GND
wire([(155, bmi_p1_y[2]), (156.2, bmi_p1_y[2]), (156.2, 58.8)], C_GND, 1.3)
wire([(137, 66), (137, 58.8)], C_GND, 1.3)
wire([(146, 66), (146, 58.8)], C_GND, 1.2)
wire([(149, 66), (149, 58.8)], C_GND, 1.2)
dot(96, 58.8, C_GND)
for x in (123, 137, 146, 149, 156.2, 162, 171):
    dot(x, 58.8, C_GND)
# star
dot(96, 112, C_GND, r_px=4.4)
gnd_symbol(96, 113.5, scale=0.9)
top.append(T(98, 115.2, "STAR GND (L7805 GND / BMS P−)", size=5.2, fill=C_GND, weight="bold"))

# ================================================================ PADS & PINS (top group)
for x, lab in sd_pads:
    pad(x, 28, color=C_SPI)
    top.append(T(x, 26.6, lab, size=4.0, fill=BODY, anchor="middle"))
for x, lab in zip(gps_xs, gps_lab):
    pad(x, 18, color=C_U1)
    top.append(T(x, 16.7, lab, size=4.2, fill=BODY, anchor="middle"))
for x, lab in zip(swd_xs, swd_lab):
    pad(x, 50, color=C_GPIO)
    top.append(T(x, 47.9, lab, size=4.0, fill=BODY, anchor="middle"))
for x, lab in zip(dc_xs, dc_lab):
    pad(x, 48, color=C_PWR)
    top.append(T(x, 45.9, lab, size=4.2, fill=BODY, anchor="middle"))
for lab, x in bms_top.items():
    pad(x, 52, color=C_PWR)
    top.append(T(x, 54.4, lab, size=4.2, fill=BODY, anchor="middle"))
for lab, x in bms_bot.items():
    pad(x, 70, color=C_GND if lab == "B-" else C_PWR)
    top.append(T(x, 68.8, lab, size=4.2, fill=BODY, anchor="middle"))
for lab, x in holder_xs.items():
    pad(x, 74, color=C_GND if lab == "B-" else C_PWR)
for i, y in enumerate(bp_y):
    pad(78, y, color=BODY, r_px=2.4)
    pad(99, y, color=BODY, r_px=2.4)
for y in e22_y:
    pad(104, y, color=C_RF)
for x, lab in zip(ms_xs, ms_lab):
    pad(x, 26, color=C_I2C)
    top.append(T(x, 24.7, lab, size=3.8, fill=BODY, anchor="middle"))
for y in bmi_p2_y:
    pad(131, y, color=C_I2C)
for y in bmi_p1_y:
    pad(155, y, color=C_I2C)
for x, lab in zip(ina_xs, ina_lab):
    pad(x, 66, color=C_3V3)
    top.append(T(x, 69.0, lab, size=3.8, fill=BODY, anchor="middle"))
for lab, (x, y) in l78_pins.items():
    pad(x, y, color=INK, r_px=3.0)
    top.append(T(x, 84.7, lab, size=4.2, fill=BODY, anchor="middle"))
for x, lab in ((139, "VCC"), (143, "I/O"), (147, "GND")):
    pad(x, 98, color=C_3V3, r_px=2.4)
    top.append(T(x, 100.4, lab, size=3.8, fill=BODY, anchor="middle"))
pad(159.7, 82, color="#7f1d1d", r_px=2.2)
pad(156.3, 82, color="#7f1d1d", r_px=2.2)
pad(162.7, 94, color="#7f1d1d", r_px=2.2)
pad(159.3, 94, color="#7f1d1d", r_px=2.2)

# ================================================================ HARNESS SCHEDULE
sx, sy, sw_, sh_ = 44, 994, 1240, 146
bg.append(rect(sx, sy, sw_, sh_, fill="#ffffff", stroke="#cbd5e1", sw=1.1, rx=5))
bg.append(text(sx + 12, sy + 18, "Harness schedule — net labels and colour classes (every wiring.md net)",
               size=9.2, fill=INK, weight="bold"))
sched = [
    ("H1", "2S pack", "holder B−/B1/B+ → BMS B−/B1/B+ (drawn)"),
    ("H2", "switched 2S", "BMS P± → DC131 IN±; OUT+ → L7805 IN + C1 + R1; OUT− → star (drawn)"),
    ("H3", "5 V rail", "L7805 OUT → C2/C3 → INA VIN+→VIN− → 5 V bus → BlackPill/E22/SD/GPS (drawn)"),
    ("H4", "3.3 V rail", "BlackPill 3V3 → BMI VDD/VDDIO/SDO/CS/GPIO5, MS5611 VCC/PS, INA VCC, buzzer (drawn)"),
    ("H5", "I2C1", "PB8/PB9 → BMI, MS5611, INA SCL/SDA; BMI CS+GPIO5→3V3; A0/A1→GND (drawn)"),
    ("H6", "SPI2", "PB12 CS, PB13 SCK, PB14 MISO, PB15 MOSI → microSD (drawn; verify 74LVC125A)"),
    ("H7", "USART1 GPS", "PA9→GPS RXD, GPS TXD→PA10, GPS PPS→PA1 (#80) (drawn)"),
    ("H8", "USART2 + E22 ctrl", "PA2→RXD, PA3←TXD, PB4 M0, PB5 M1, PB6 AUX (drawn)"),
    ("H9", "SWD", "3-pin J8: PA13 SWDIO, PA14 SWCLK, GND → star; no NRST, no 3V3 VAPP (drawn)"),
    ("H10", "user I/O", "PB0→330 Ω→LED1→GND; PB1→330 Ω→LED2→GND; PB7→buzzer I/O; buzzer VCC→3V3"),
    ("H11", "PA4 divider", "DC131 OUT+→R1→PA4 node→R2→GND; C10 node→GND; PA4 trace→node (drawn)"),
    ("H12", "GND / offline", "star (96,112); GND bus/spines; TP4056×3 offline; PA5 free; SD card taped"),
    ("H13", "IMU INT / KEY", "BMI088 INT1→PA8, INT2→PB3 (#80, labelled stubs); PA0 = onboard KEY, no external net"),
]
col_w = 408
SCHED_ERRORS = []
for i, (ref, title, desc) in enumerate(sched):
    c, r = divmod(i, 6)
    cx = sx + 12 + c * col_w
    cy = sy + 38 + r * 17.2
    bg.append(rect(cx, cy - 9, 24, 12, fill=C_GPIO, stroke=C_GPIO, sw=0.6, rx=2))
    bg.append(text(cx + 12, cy, ref, size=6.4, fill="#ffffff", weight="bold", anchor="middle"))
    line_txt = f"{title}: {desc}"
    bg.append(text(cx + 29, cy, line_txt, size=6.0, fill=BODY))
    tw = len(line_txt) * 6.0 * 0.62
    if cx + 29 + tw > cx + col_w - 6:
        SCHED_ERRORS.append(f"schedule {ref} text overflows column: {tw:.0f}px > {col_w - 35}px")

bg.append(text(44, 1154, "Pads: open circle = header pin / module pad; ring = M3 mounting hole. "
                         "RF coax is a direct SMA pigtail; keep the antenna clear of metal. "
                         "Pin order is illustrative — verify silkscreen before soldering.", size=7.2, fill=MUTED))

# ================================================================ GROUND STATION
GSX, GSY = 1328, 80
ga_x, ga_y = 2420, 360
bg.append(poly([(ga_x, ga_y), (ga_x - 8, ga_y - 70), (ga_x + 10, ga_y - 140),
                (ga_x - 4, ga_y - 210)], C_RF, 3.0))
bg.append(f'<circle cx="{ga_x}" cy="{ga_y}" r="7" fill="#cbd5e1" stroke="#475569" stroke-width="1.3"/>')
bg.append(text(2080, 235, "Ground antenna", size=10.0, fill=INK, weight="bold"))
bg.append(text(2080, 250, "3 dBi flexible · 433 MHz omni", size=8.2, fill=BODY))
bg.append(text(2080, 264, "SMA male → ground E22 SMA-K", size=8.2, fill=BODY))
bg.append(text(2080, 278, "13.5 cm · clear of metal", size=8.0, fill=MUTED))

ge_x, ge_y, ge_w, ge_h = 1390, 200, 230, 230
bg.append(rect(ge_x + 3, ge_y + 3, ge_w, ge_h, fill="#000000", stroke="none", sw=0, rx=4, opacity=0.10))
bg.append(rect(ge_x, ge_y, ge_w, ge_h, fill="#fdf2f8", stroke=C_RF, sw=1.6, rx=4))
bg.append(text(ge_x + 10, ge_y + 20, "E22-400T30D-V2 — ground RX", size=9.6, fill=INK, weight="bold"))
bg.append(text(ge_x + 10, ge_y + 35, "433 MHz · 30 dBm TX · same channel, 9.6 kbps", size=7.2, fill=MUTED))
bg.append(rect(ge_x + 34, ge_y + 52, 124, 58, fill="#e2e8f0", stroke="#64748b", sw=1.1, rx=3))
bg.append(text(ge_x + 96, ge_y + 86, "E22 shield", size=7.4, fill=BODY, anchor="middle"))
ge_pins = {}
for i, lab in enumerate(["M0", "M1", "RXD", "TXD", "AUX", "VCC", "GND"]):
    px = ge_x + 22 + i * 30
    ge_pins[lab] = (px, ge_y + ge_h)
    bg.append(f'<circle cx="{fmt(px)}" cy="{fmt(ge_y + ge_h)}" r="3.0" fill="#ffffff" '
              f'stroke="{C_RF}" stroke-width="1.4"/>')
    bg.append(text(px, ge_y + ge_h - 7, lab, size=5.8, fill=BODY, anchor="middle"))
ge_sma = (ge_x + 115, ge_y)
bg.append(rect(ge_sma[0] - 12, ge_sma[1] - 14, 24, 14, fill="#cbd5e1", stroke="#475569", sw=1.1, rx=2))
bg.append(poly([ge_sma, (ge_sma[0], ge_y - 30), (ga_x - 30, ge_y - 30), (ga_x, ga_y - 40), (ga_x, ga_y)], C_RF, 2.4))
bg.append(text(ge_x + 140, ge_y - 34, "RF_433_GND · SMA", size=7.2, fill=C_RF, weight="bold"))

ps_x, ps_y, ps_w, ps_h = 1390, 500, 240, 90
bg.append(rect(ps_x + 3, ps_y + 3, ps_w, ps_h, fill="#000000", stroke="none", sw=0, rx=4, opacity=0.08))
bg.append(rect(ps_x, ps_y, ps_w, ps_h, fill="#fff7ed", stroke=C_5V, sw=1.4, rx=4))
bg.append(text(ps_x + 10, ps_y + 20, "External 5 V 2 A supply", size=9.0, fill=INK, weight="bold"))
bg.append(text(ps_x + 10, ps_y + 34, "not USB-powered (TX 515 mA > 500 mA)", size=7.0, fill=MUTED))
bg.append(text(ps_x + 120, ps_y - 6, "+", size=9.0, fill=C_5V, anchor="middle", weight="bold"))
bg.append(text(ps_x + 205, ps_y - 6, "−", size=9.0, fill=C_GND, anchor="middle", weight="bold"))

e15_x, e15_y, e15_w, e15_h = 1680, 480, 240, 170
bg.append(rect(e15_x + 3, e15_y + 3, e15_w, e15_h, fill="#000000", stroke="none", sw=0, rx=4, opacity=0.08))
bg.append(rect(e15_x, e15_y, e15_w, e15_h, fill="#eff6ff", stroke=C_U2, sw=1.4, rx=4))
bg.append(text(e15_x + 10, e15_y + 20, "E15-USB-T2", size=9.6, fill=INK, weight="bold"))
bg.append(text(e15_x + 10, e15_y + 35, "USB-TTL · replaces CP2102", size=7.2, fill=MUTED))
e15_pins = {}
for lab, py in (("TXD", 540), ("RXD", 575), ("GND", 610)):
    e15_pins[lab] = (e15_x, py)
    bg.append(f'<circle cx="{fmt(e15_x)}" cy="{fmt(py)}" r="3.0" fill="#ffffff" '
              f'stroke="{C_GPIO}" stroke-width="1.4"/>')
    bg.append(text(e15_x + 8, py + 3, lab, size=6.2, fill=BODY, anchor="start"))
e15_usb = (e15_x + e15_w, 620)
bg.append(rect(e15_usb[0] - 10, e15_usb[1] - 9, 20, 18, fill="#cbd5e1", stroke="#475569", sw=1.1, rx=2))
bg.append(text(e15_x + 120, e15_y + 100, "PC USB 5 V in", size=7.0, fill=MUTED, anchor="middle"))

pc_x, pc_y, pc_w, pc_h = 1980, 480, 220, 170
bg.append(rect(pc_x + 3, pc_y + 3, pc_w, pc_h, fill="#000000", stroke="none", sw=0, rx=4, opacity=0.08))
bg.append(rect(pc_x, pc_y, pc_w, pc_h, fill="#ffffff", stroke="#1e293b", sw=1.5, rx=4))
bg.append(text(pc_x + 10, pc_y + 20, "PC", size=9.6, fill=INK, weight="bold"))
bg.append(text(pc_x + 10, pc_y + 35, "Python viewer + CSV logger", size=7.2, fill=MUTED))
pc_usb = (pc_x, 620)
bg.append(rect(pc_usb[0] - 10, pc_usb[1] - 9, 20, 18, fill="#cbd5e1", stroke="#475569", sw=1.1, rx=2))
bg.append(text(pc_x + 26, pc_y + 128, "USB serial 115200 · 5 Hz view", size=7.0, fill=BODY))
bg.append(text(pc_x + 26, pc_y + 144, "loss < 2 % · CSV log", size=7.0, fill=MUTED))
GS_PLUGS = [("GS_USB plug", 1970, 611, 20, 18), ("E15 USB plug", 1910, 611, 20, 18)]
GS_TEXTS = [
    ("PC line 1", pc_x + 26, pc_y + 128, "USB serial 115200 · 5 Hz view", 7.0, "start"),
    ("PC line 2", pc_x + 26, pc_y + 144, "loss < 2 % · CSV log", 7.0, "start"),
    ("PC USB in", e15_x + 120, e15_y + 100, "PC USB 5 V in", 7.0, "middle"),
    ("GS_USB", 1950, 600, "GS_USB", 7.0, "middle"),
    ("GS_UART", 1420, 625, "GS_UART_TX / GS_UART_RX · 3.3 V TTL", 8.0, "start"),
]


def gwire(points, color, width=1.8, dash=None):
    if dash:
        bg.append(poly(points, color, width, dash=dash))
    else:
        bg.append(poly(points, "#ffffff", width + 2.4))
        bg.append(poly(points, color, width))


ge_txd, ge_rxd, ge_gnd, ge_vcc = (ge_pins["TXD"], ge_pins["RXD"], ge_pins["GND"], ge_pins["VCC"])
ps_pos = (ps_x + 120, ps_y)
ps_neg = (ps_x + 205, ps_y)
gwire([ge_vcc, (ge_vcc[0], 470), (ps_pos[0], 470), ps_pos], C_5V, 2.0)
gwire([ge_gnd, (ge_gnd[0], 470), (ps_neg[0], 470), ps_neg], C_GND, 1.8)
gwire([ge_txd, (ge_txd[0], 460), (1660, 460), (1660, 575), e15_pins["RXD"]], C_U2, 1.8)
gwire([e15_pins["TXD"], (1640, 540), (1640, 445), (ge_rxd[0], 445), ge_rxd], C_U2, 1.8)
gwire([e15_pins["GND"], (1648, 610), (1648, 470), (ps_neg[0], 470), ps_neg], C_GND, 1.6)
gwire([e15_usb, pc_usb], C_U2, 1.8)
bg.append(text(1420, 625, "GS_UART_TX / GS_UART_RX · 3.3 V TTL", size=8.0, fill=C_U2, weight="bold"))
bg.append(text(1950, 600, "GS_USB", size=7.0, fill=C_U2, weight="bold", anchor="middle"))

nx, ny, nw, nh = 1360, 700, 1080, 420
bg.append(rect(nx, ny, nw, nh, fill="#ffffff", stroke="#cbd5e1", sw=1.1, rx=5))
bg.append(text(nx + 14, ny + 26, "Ground station notes", size=10.6, fill=INK, weight="bold"))
gnotes = [
    "RF link: payload antenna ↔ ground antenna (433 MHz, 3 dBi each) — RF only, no payload ground wire.",
    "Ground E22 needs external 5 V 2 A: TX 515 mA exceeds USB 500 mA.",
    "E15-USB-T2: PC USB 5 V in; UART 3.3 V TTL; common ground with ground E22 only (GND_GS).",
    "Ground E22 M0/M1 strapped at bench to match payload air rate (not payload wiring).",
    "USB serial 115200 to PC · live 5 Hz view · CSV log · loss < 2 %.",
    "This assembly is NOT on the payload perfboard and shares no ground with it.",
]
for i, ln in enumerate(gnotes):
    bg.append(text(nx + 16, ny + 56 + i * 24, f"•  {ln}", size=8.4, fill=BODY))
bg.append(text(nx + 16, ny + 226, "Block order:", size=9.4, fill=INK, weight="bold"))
bg.append(text(nx + 16, ny + 250, "Ground antenna (3 dBi) → ground E22-400T30D-V2 → E15-USB-T2 → PC",
               size=8.8, fill=C_RF, weight="bold"))
bg.append(text(nx + 16, ny + 274, "External 5 V 2 A → ground E22 VCC/GND; PC USB → E15 USB.",
               size=8.4, fill=BODY))
bg.append(text(nx + 16, ny + 300, "No TP4056, no batteries, no payload modules in this box.",
               size=8.4, fill=C_OFF))

# ================================================================ BOTTOM NOTE BOXES
notes = [
    (24, "Mounting & clearance",
     ["7 × M3 mounting holes: (75,10) (140,16) (48,68) (88,68) (88,104) (166,112) (170,104) mm.",
      "Module boxes are non-overlapping and inside the 180 × 120 mm outline (self-checked by the generator).",
      "L7805 heatsink (98–128, 64–86) clears BMS, holder and INA219; caps C1–C3 sit below the heatsink.",
      "E22 coax runs along the top margin to the SMA-J bulkhead at (176, 0); antenna off-board, clear of metal.",
      "Measure board, module footprints and pin order before drilling/soldering — see assembly.md."]),
    (840, "Grounding, power & offline",
     ["Single star GND at L7805 GND / BMS P− (96, 112); bottom bus y = 116.5 mm, left spine x = 2.5 mm.",
      "2S pack → BMS → DC131 DPST → L7805 → INA219 shunt → 5 V bus; 3V3 from BlackPill LDO.",
      "TP4056 ×3 are offline bench cell chargers only — never wired to pack, BMS, DC131 or board GND.",
      "No separation servo: no servo wiring, no servo power, no servo header; PA5 is free (#67).",
      "Ground station is a separate side box on external 5 V 2 A; RF link only, no shared ground wire."]),
    (1656, "Harness & build checks",
     ["Harness schedule H1–H13 lists every wiring.md net; detailed routes are drawn for power, divider, I2C and SPI.",
      "User I/O and control nets are labelled stubs: PB0→330 Ω→LED1, PB1→330 Ω→LED2, PB7→buzzer (H10); PA0 is the onboard KEY button — no external part or net (#80).",
      "Verify L7805 thermals (≈2.5 W peak) and dropout (~2 V) before first power-up; record in docs/bench/.",
      "Verify microSD 74LVC125A level shifting and BMI088 straps (SDO→3V3 selects 0x69).",
      "Regenerate with: python3 hardware/make_assembly.py (deterministic, no timestamps)."]),
]
for bx0, title, lines in notes:
    bg.append(rect(bx0, 1180, 800, 400, fill="#ffffff", stroke="#cbd5e1", sw=1.1, rx=5))
    bg.append(text(bx0 + 14, 1206, title, size=10.4, fill=INK, weight="bold"))
    for i, ln in enumerate(lines):
        bg.append(text(bx0 + 16, 1236 + i * 24, f"•  {ln}", size=7.8, fill=BODY))
# offline-only TP4056 block (drawn element, dashed amber: never wired to the pack)
bg.append(rect(1430, 1448, 196, 96, fill="#fffbeb", stroke=C_OFF, sw=1.3, rx=4, dash="5 3"))
bg.append(text(1442, 1470, "TP4056 ×3 — offline only", size=8.4, fill=C_OFF, weight="bold"))
bg.append(text(1442, 1488, "bench cell chargers (5 V USB in)", size=7.4, fill=BODY))
bg.append(text(1442, 1506, "one cell each · not wired to", size=7.4, fill=BODY))
bg.append(text(1442, 1524, "pack / BMS / DC131 / board GND", size=7.4, fill=BODY))

bg.append(text(28, 1620,
               "Generated by hardware/make_assembly.py from hardware/wiring.md, hardware/schematic.svg and "
               "hardware/assembly.md — do not hand-edit. Perfboard build (#48): LED1 PB0 + LED2 PB1 (330 Ω each) and "
               "buzzer PB7 in build; onboard KEY PA0; SWD 3-pin without NRST (#80); separation servo deferred (#67), "
               "PA5 free; TP4056 ×3 offline only.",
               size=8.2, fill="#64748b"))

# ================================================================ LAYOUT SELF-CHECK
def _overlap(a, b, gap=0.05):
    _, ax, ay, aw, ah = a
    _, bx_, by_, bw_, bh_ = b
    return not (ax + aw + gap <= bx_ or bx_ + bw_ + gap <= ax or
                ay + ah + gap <= by_ or by_ + bh_ + gap <= ay)


def _check_layout():
    errs = []
    for name, x, y, w, h in MODULE_BOXES:
        if x < 0 or y < 0 or x + w > BW or y + h > BH:
            errs.append(f"{name} outside board: ({x},{y},{w},{h})")
    for i in range(len(MODULE_BOXES)):
        for j in range(i + 1, len(MODULE_BOXES)):
            if _overlap(MODULE_BOXES[i], MODULE_BOXES[j]):
                errs.append(f"overlap: {MODULE_BOXES[i][0]} vs {MODULE_BOXES[j][0]}")
    for hx, hy in HOLES:
        if hx < 2 or hy < 2 or hx > BW - 2 or hy > BH - 2:
            errs.append(f"hole outside safe margin: ({hx},{hy})")
        for name, x, y, w, h in MODULE_BOXES:
            if x - 2.1 < hx < x + w + 2.1 and y - 2.1 < hy < y + h + 2.1:
                errs.append(f"hole ({hx},{hy}) too close to {name}")
    return errs


def _pt_on_seg(px, py, s, tol=0.03):
    x1, y1, x2, y2 = s[0], s[1], s[2], s[3]
    if abs(x1 - x2) <= tol:
        return abs(px - x1) <= tol and min(y1, y2) - tol <= py <= max(y1, y2) + tol
    if abs(y1 - y2) <= tol:
        return abs(py - y1) <= tol and min(x1, x2) - tol <= px <= max(x1, x2) + tol
    return False


def _seg_touch(a, b):
    return (_pt_on_seg(a[0], a[1], b) or _pt_on_seg(a[2], a[3], b) or
            _pt_on_seg(b[0], b[1], a) or _pt_on_seg(b[2], b[3], a))


def _check_gnd():
    """Every non-stub GND wire must reach the star point (96, 112) through touching segments."""
    g = [s for s in SEGMENTS if s[4] == C_GND and not s[5]]
    star = [i for i, s in enumerate(g) if _pt_on_seg(96, 112, s)]
    if not star:
        return ["GND: no segment passes through star (96, 112)"]
    seen, stack = set(), [star[0]]
    while stack:
        i = stack.pop()
        if i in seen:
            continue
        seen.add(i)
        for j, s in enumerate(g):
            if j not in seen and _seg_touch(g[i], s):
                stack.append(j)
    errs = [f"GND disconnected: segment {s[:4]}" for i, s in enumerate(g) if i not in seen]
    if not any(_pt_on_seg(96, 58.8, s) for s in g):
        errs.append("GND: lane y=58.8 not tied to spine at (96,58.8)")
    if not any(_pt_on_seg(11.75, 33.2, s) for s in g):
        errs.append("GND: C7 bottom lead not on GND rail y=33.2")
    return errs


TERMINAL_BOXES = [("VIN+", 129.4, 87.4, 1.5, 2.2), ("VIN-", 129.4, 90.8, 1.5, 2.2)]


def _seg_inside_box(x1, y1, x2, y2, bx_, by_, bw_, bh_, eps=0.03):
    """True if an orthogonal wire segment passes through the strict interior of a box."""
    ix1, iy1, ix2, iy2 = bx_ + eps, by_ + eps, bx_ + bw_ - eps, by_ + bh_ - eps
    if abs(y1 - y2) <= eps:  # horizontal
        return iy1 < y1 < iy2 and max(x1, x2) > ix1 and min(x1, x2) < ix2
    if abs(x1 - x2) <= eps:  # vertical
        return ix1 < x1 < ix2 and max(y1, y2) > iy1 and min(y1, y2) < iy2
    return False


def _check_wire_terminals():
    errs = []
    for name, tx, ty, tw, th in TERMINAL_BOXES:
        for x1, y1, x2, y2, col, stub in SEGMENTS:
            if _seg_inside_box(x1, y1, x2, y2, tx, ty, tw, th):
                errs.append(f"wire ({x1},{y1})-({x2},{y2}) crosses INA terminal {name}")
    return errs


def _check_gs_text():
    errs = []
    for name, x, y, s, size, anchor in GS_TEXTS:
        w = len(s) * size * 0.62
        x1 = x if anchor == "start" else x - w / 2
        x2 = x1 + w
        y1, y2 = y - size * 0.8, y + size * 0.25
        for pname, px_, py_, pw_, ph_ in GS_PLUGS:
            if x2 > px_ and x1 < px_ + pw_ and y2 > py_ and y1 < py_ + ph_:
                errs.append(f"ground-station text {name} overlaps {pname}")
    return errs


LAYOUT_ERRORS = _check_layout() + _check_gnd() + _check_wire_terminals() + SCHED_ERRORS + _check_gs_text()

# ================================================================ ASSEMBLE
svg = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
    f'role="img" aria-labelledby="svgTitle svgDesc">',
    '<title id="svgTitle">EE304 payload physical assembly — perfboard build (issue #74)</title>',
    '<desc id="svgDesc">Top-view physical assembly of the EE304 payload on an assumed 180 x 120 mm '
    'perfboard (2.54 mm pitch, 7 M3 mounting holes): 2S 18650 holder, 2S BMS, DC131 DPST switch, L7805 '
    'TO-220 with heatsink and C1-C3, INA219, STM32F411CEU6 BlackPill V3.1, BMI088 Shuttle 3.0, MS5611 '
    'GY-63, microSD module, GY-NEO7MV GPS, E22-400T30D-V2 with SMA-K coax to a top-edge SMA-J bulkhead '
    'and 433 MHz antenna, status LEDs with 330 ohm each on PB0 and PB1, buzzer on PB7, onboard BlackPill '
    'KEY on PA0 (no external net), BMI088 INT1 on PA8 and INT2 on PB3, GPS PPS on PA1, 3-pin SWD header '
    'without NRST, PA4 divider with C10, '
    'decoupling C1-C10, and a separate ground station side box (second E22, antenna, external 5 V 2 A, '
    'E15-USB-T2, PC). Colour-coded wiring follows hardware/wiring.md (pin map per issue #80); harness '
    'schedule H1-H13. '
    'Generated by hardware/make_assembly.py.</desc>',
    '<g id="background-and-panels">' + "\n".join(bg) + '</g>',
    '<g id="board-and-modules">' + "\n".join(body) + '</g>',
    '<g id="wiring-runs">' + "\n".join(wires) + '</g>',
    '<g id="pads-pins-tags">' + "\n".join(top) + '</g>',
    '</svg>',
]

print(f"layout check: {len(MODULE_BOXES)} boxes, {len(HOLES)} holes, {len(LAYOUT_ERRORS)} problems")
for e in LAYOUT_ERRORS:
    print("  !", e)
if LAYOUT_ERRORS:
    raise SystemExit(1)
out = Path(__file__).resolve().parent / "assembly.svg"
out.write_text("\n".join(svg) + "\n", encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
