#!/usr/bin/env python3
"""Generate hardware/schematic.svg for the EE304 payload build.

Sources of truth:
  - docs/blueprint.canvas (38 nodes = 6 groups + 32 text cards, 26 edges)
  - issue #48 resolution (perfboard build + final pin map)
  - issue #64 acceptance criteria
Re-run from the repo root:  python3 hardware/make_schematic.py
Output is deterministic (no timestamps), so `git diff` shows real changes only.
"""

from pathlib import Path
from xml.sax.saxutils import escape

W, H = 2000, 1320
FONT = "DejaVu Sans, Liberation Sans, Arial, Helvetica, sans-serif"

# palette
INK = "#0f172a"
BODY = "#334155"
MUTED = "#475569"
PANEL_BG = "#f8fafc"
PANEL_BD = "#94a3b8"
BOX_BD = "#334155"
C_PWR = "#dc2626"     # 2S pack power
C_5V = "#ea580c"      # 5 V rail
C_3V3 = "#1d4ed8"     # 3.3 V rail
C_GND = "#64748b"     # ground
C_I2C = "#7c3aed"     # I2C1
C_SPI = "#0e7490"     # SPI2
C_U1 = "#059669"      # USART1
C_U2 = "#4d7c0f"      # USART2
C_GPIO = "#334155"    # GPIO / control
C_RF = "#db2777"      # 433 MHz RF
C_OFF = "#b45309"     # offline / not in pack

elems = []   # static elements (background, panels, boxes, text)
wires = []   # wires (drawn in order, with white halo so crossings read as hops)
top = []     # dots, symbols, tags, pin labels


def fmt(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def esc(s):
    return escape(s)


def text(x, y, s, size=10, fill=BODY, weight="normal", anchor="start", rot=None, ls=None):
    a = [f'x="{fmt(x)}"', f'y="{fmt(y)}"', f'font-family="{FONT}"',
         f'font-size="{size}"', f'fill="{fill}"', f'text-anchor="{anchor}"']
    if weight != "normal":
        a.append(f'font-weight="{weight}"')
    if ls:
        a.append(f'letter-spacing="{ls}"')
    if rot is not None:
        a.append(f'transform="rotate({rot} {fmt(x)} {fmt(y)})"')
    return f'<text {" ".join(a)}>{esc(s)}</text>'


def rect(x, y, w, h, fill="#ffffff", stroke=BOX_BD, sw=1.2, rx=4, dash=None, opacity=None):
    a = [f'x="{fmt(x)}"', f'y="{fmt(y)}"', f'width="{fmt(w)}"', f'height="{fmt(h)}"',
         f'rx="{rx}"', f'fill="{fill}"', f'stroke="{stroke}"', f'stroke-width="{sw}"']
    if dash:
        a.append(f'stroke-dasharray="{dash}"')
    if opacity is not None:
        a.append(f'fill-opacity="{opacity}"')
    return f'<rect {" ".join(a)}/>'


def line(x1, y1, x2, y2, color, width=1.6, dash=None, cap="round"):
    a = [f'x1="{fmt(x1)}"', f'y1="{fmt(y1)}"', f'x2="{fmt(x2)}"', f'y2="{fmt(y2)}"',
         f'stroke="{color}"', f'stroke-width="{width}"', f'stroke-linecap="{cap}"']
    if dash:
        a.append(f'stroke-dasharray="{dash}"')
    return f'<line {" ".join(a)}/>'


def poly(points, color, width=1.8, dash=None):
    pts = " ".join(f"{fmt(x)},{fmt(y)}" for x, y in points)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<polyline points="{pts}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"{d}/>')


def wire(points, color, width=1.9, dash=None):
    if dash:
        wires.append(poly(points, color, width, dash))
    else:
        wires.append(poly(points, "#ffffff", width + 3.2))
        wires.append(poly(points, color, width))


def dot(x, y, color, r=3.4):
    top.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{r}" fill="{color}" stroke="#ffffff" stroke-width="1.2"/>')


def pin(x, y, dirn, color=BODY):
    """Small hollow pin circle on a block edge."""
    top.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="2.8" fill="#ffffff" stroke="{color}" stroke-width="1.4"/>')


def tag(x, y, label, color, anchor="left", size=8.8):
    """Net-name tag. y is vertical centre; x is left edge (anchor=left) or right edge."""
    w = len(label) * (size * 0.605) + 10
    h = 16
    rx = x if anchor == "left" else x - w
    top.append(rect(rx, y - h / 2, w, h, fill=color, stroke=color, sw=0.8, rx=3))
    top.append(text(rx + w / 2, y + size * 0.36, label, size=size, fill="#ffffff",
                    weight="bold", anchor="middle"))
    return rx + w if anchor == "left" else rx


def gnd(x, y, color=C_GND):
    top.append(line(x, y, x, y + 9, color, 1.5))
    top.append(line(x - 9, y + 9, x + 9, y + 9, color, 1.5))
    top.append(line(x - 6, y + 13, x + 6, y + 13, color, 1.5))
    top.append(line(x - 3, y + 17, x + 3, y + 17, color, 1.5))


def cap_v(x, y_center, color=BODY, label=None, label_side="below"):
    top.append(line(x, y_center - 14, x, y_center - 2, color, 1.5))
    top.append(line(x - 8, y_center - 2, x + 8, y_center - 2, color, 2.2))
    top.append(line(x - 8, y_center + 2, x + 8, y_center + 2, color, 2.2))
    top.append(line(x, y_center + 2, x, y_center + 14, color, 1.5))
    if label:
        if label_side == "below":
            top.append(text(x, y_center + 28, label, size=8.6, fill=BODY, anchor="middle"))
        else:
            top.append(text(x + 12, y_center + 3, label, size=8.6, fill=BODY))


def resistor_v(x, y1, y2, color=BODY, label=None):
    top.append(line(x, y1, x, y1 + 4, color, 1.5))
    top.append(rect(x - 4, y1 + 4, 8, y2 - y1 - 8, fill="#ffffff", stroke=color, sw=1.4, rx=1))
    top.append(line(x, y2 - 4, x, y2, color, 1.5))
    if label:
        top.append(text(x + 10, (y1 + y2) / 2 + 3, label, size=8.6, fill=BODY))


def resistor_h(x1, x2, y, color=BODY, label=None):
    top.append(line(x1, y, x1 + 4, y, color, 1.5))
    top.append(rect(x1 + 4, y - 4, x2 - x1 - 8, 8, fill="#ffffff", stroke=color, sw=1.4, rx=1))
    top.append(line(x2 - 4, y, x2, y, color, 1.5))
    if label:
        top.append(text((x1 + x2) / 2, y - 9, label, size=8.6, fill=BODY, anchor="middle"))


def led_h(x, y, color=BODY):
    # anode at x, cathode at x+26
    top.append(f'<polygon points="{fmt(x)},{fmt(y-8)} {fmt(x)},{fmt(y+8)} {fmt(x+22)},{fmt(y)}" '
               f'fill="#ffffff" stroke="{color}" stroke-width="1.5"/>')
    top.append(line(x + 22, y - 8, x + 22, y + 8, color, 1.8))
    top.append(line(x + 22, y, x + 34, y, color, 1.5))
    # light arrows
    top.append(line(x + 8, y - 12, x + 15, y - 20, color, 1.2))
    top.append(line(x + 14, y - 18, x + 15, y - 20, color, 1.2))
    top.append(line(x + 14, y - 13, x + 21, y - 21, color, 1.2))
    top.append(line(x + 20, y - 19, x + 21, y - 21, color, 1.2))


def button_h(x1, x2, y, color=BODY):
    top.append(line(x1, y, x1 + 8, y, color, 1.5))
    top.append(f'<circle cx="{fmt(x1+11)}" cy="{fmt(y)}" r="3" fill="#ffffff" stroke="{color}" stroke-width="1.4"/>')
    top.append(f'<circle cx="{fmt(x2-11)}" cy="{fmt(y)}" r="3" fill="#ffffff" stroke="{color}" stroke-width="1.4"/>')
    top.append(line(x1 + 10, y - 9, x2 - 8, y - 11, color, 1.6))
    top.append(line(x2 - 8, y, x2, y, color, 1.5))


def box(x, y, w, h, title=None, lines=None, tfont=12.5, tfill=INK, fill="#ffffff",
        stroke=BOX_BD, dash=None, pad=14, tdy=22, lstart=42, lstep=14.5, lsize=9.3,
        lfill=BODY, tx=None, lx=None, title_lines=None, rx=5):
    elems.append(rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.3, rx=rx, dash=dash))
    if title:
        elems.append(text(x + pad, y + tdy, title, size=tfont, fill=tfill, weight="bold"))
    if title_lines:
        for i, tl in enumerate(title_lines):
            elems.append(text(x + pad, y + tdy + i * 13, tl, size=tfont, fill=tfill, weight="bold"))
    for i, ln in enumerate(lines or []):
        elems.append(text(tx if tx is not None else x + pad,
                          y + lstart + i * lstep, ln, size=lsize, fill=lfill))


def pinlabel(x, y, label, side, color=BODY, size=9.2):
    if side == "left":
        top.append(text(x + 9, y + 3.2, label, size=size, fill=color))
    else:
        top.append(text(x - 9, y + 3.2, label, size=size, fill=color, anchor="end"))


def panel(x, y, w, h, title, sub=None):
    elems.append(rect(x, y, w, h, fill=PANEL_BG, stroke=PANEL_BD, sw=1.3, rx=8))
    elems.append(text(x + 16, y + 24, title, size=14, fill=INK, weight="bold"))
    if sub:
        elems.append(text(x + 16, y + 40, sub, size=9.2, fill=MUTED))


# ---------------------------------------------------------------- background
elems.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
elems.append(text(28, 34, "EE304 payload — hardware schematic", size=20, fill=INK, weight="bold"))
elems.append(text(28, 55,
                  "STM32F411CEU6 BlackPill V3.1 · perfboard (#48) · 2S 18650 → 2S BMS → DC131 → L7805 → INA219 → 5 V → onboard LDO 3.3 V · rev 2026-12-29",
                  size=10.6, fill=MUTED))

# legend
elems.append(rect(1280, 8, 696, 56, fill="#f8fafc", stroke="#cbd5e1", sw=1.0, rx=6))
legend_rows = [
    [("Power / 2S", C_PWR), ("5 V rail", C_5V), ("3.3 V rail", C_3V3), ("GND", C_GND), ("I2C1", C_I2C)],
    [("SPI2", C_SPI), ("USART1", C_U1), ("USART2", C_U2), ("GPIO / ctrl", C_GPIO),
     ("RF 433 MHz", C_RF), ("offline (TP4056)", C_OFF)],
]
for row_i, row in enumerate(legend_rows):
    lx = 1294
    ly = 26 + row_i * 22
    for name, col in row:
        if name.startswith("offline"):
            elems.append(line(lx, ly, lx + 18, ly, col, 2.0, dash="4 2"))
        else:
            elems.append(line(lx, ly, lx + 18, ly, col, 2.2))
        elems.append(text(lx + 24, ly + 3, name, size=8.8, fill=BODY))
        lx += 24 + len(name) * 4.9 + 16

# ---------------------------------------------------------------- panels
panel(24, 76, 516, 940, "POWER — 2S pack → 5 V → 3.3 V",
      "TP4056 chargers are OFFLINE ONLY — never in the pack circuit")
panel(564, 76, 790, 440, "MCU — STM32F411CEU6 BlackPill V3.1",
      "100 MHz · 512 KB flash · 128 KB SRAM · 25 MHz HSE / 32 kHz LSE · bare-metal CMSIS, no HAL")
panel(1380, 76, 596, 440, "SENSING — IMU · barometer", "I2C1: PB8 SCL / PB9 SDA · no extra pull-ups")
panel(564, 546, 850, 470, "5 V MODULES — LoRa TX · microSD · GPS",
      "5 V rail after INA219 · 100 nF + bulk cap at each VCC · USART/SPI 3.3 V logic")
panel(1434, 546, 542, 470, "USER I/O — LED · buzzer · KEY · battery sense",
      "status LED + buzzer in build · separation servo deferred (#67)")
panel(24, 1036, 1952, 266, "GROUND STATION — off-payload (separate board; not part of payload perfboard)",
      "second E22-400T30D-V2 + 3 dBi antenna → E15-USB-T2 USB-TTL → PC · external 5 V 2 A for ground E22 · common ground")

# ================================================================ POWER PANEL
# 2S pack
box(40, 132, 250, 120, "2S Li-ion pack (2× SERTEC 18650)",
    ["7.4 V nom / 8.4 V full", "1500 mAh · 20 C · 11.1 Wh",
     "in 2-cell holder · 2 cells", "≈ 8.3 h @ 20 % TX · 4.7 h @ 50 %"],
    tfont=11.4, lstart=42, lstep=15.5, lsize=9.2)
elems.append(text(88, 245, "+", size=12, fill=C_PWR, weight="bold", anchor="middle"))
elems.append(text(208, 245, "−", size=12, fill=C_PWR, weight="bold", anchor="middle"))

# TP4056 offline
box(316, 132, 208, 140, "TP4056 ×3 — OFFLINE ONLY",
    ["one 1S cell at a time", "cell removed from holder",
     "5 V USB → 4.2 V CC/CV", "never wired to 2S pack", "not in pack circuit"],
    tfont=11.0, tfill=C_OFF, fill="#fffbeb", stroke=C_OFF, dash="5 3",
    lstart=42, lstep=15, lsize=9.0, lfill="#78350f")
wire([(290, 190), (316, 190)], C_OFF, 1.8, dash="4 3")
elems.append(text(303, 212, "1S", size=8.0, fill=C_OFF, anchor="middle"))

# 2S BMS
box(40, 290, 250, 96, "2S BMS — mandatory (5–10 A)",
    ["cell taps B− / B1 / B+", "protected 6.0–8.4 V out (P+ / P−)",
     "over-charge · over-discharge · short"],
    tfont=11.4, lstart=42, lstep=15, lsize=9.0)
elems.append(text(100, 281, "B+", size=8.2, fill=C_PWR, anchor="middle"))
elems.append(text(220, 281, "B−", size=8.2, fill=C_PWR, anchor="middle"))
elems.append(text(100, 381, "P+", size=8.2, fill=C_PWR, anchor="middle"))
elems.append(text(220, 381, "P−", size=8.2, fill=C_PWR, anchor="middle"))

# DC131
box(40, 424, 250, 84, "DC131 DPST — arm / master switch",
    ["6 A DPST · 0 µA cutoff when off", "protected 2S + in → switched 2S + out"],
    tfont=11.4, lstart=42, lstep=15, lsize=9.0)
elems.append(text(100, 416, "IN+", size=8.2, fill=C_PWR, anchor="middle"))
elems.append(text(220, 416, "IN−", size=8.2, fill=C_PWR, anchor="middle"))
elems.append(text(100, 502, "OUT+", size=8.2, fill=C_PWR, anchor="middle"))
elems.append(text(220, 502, "OUT−", size=8.2, fill=C_PWR, anchor="middle"))

# L7805
box(40, 545, 250, 130, "L7805 — 5 V linear regulator",
    ["TO-220 + heatsink · ~2.5 W peak", "0.33 µF IN · 100 µF + 0.1 µF OUT",
     "dropout ~2 V → verify at 6.0–6.4 V", "5 V rail → INA219 VIN+"],
    tfont=11.4, lstart=42, lstep=15, lsize=9.0)

# L7805 decoupling card
box(316, 290, 208, 210, "L7805 decoupling", fill="#fff7ed", stroke="#c2410c", tfill="#9a3412")
for cx, lab, val in [(352, "IN", "0.33 µF"), (414, "OUT", "100 µF"), (476, "OUT", "0.1 µF")]:
    elems.append(text(cx, 330, lab, size=8.2, fill="#9a3412", anchor="middle"))
    top.append(line(cx, 336, cx, 350, BODY, 1.5))
    cap_v(cx, 352, color="#9a3412")
    gnd(cx, 366, color=C_GND)
    elems.append(text(cx, 400, val, size=8.0, fill=BODY, anchor="middle"))
elems.append(text(330, 426, "C1 0.33 µF at L7805 IN", size=8.6, fill=BODY))
elems.append(text(330, 441, "C2 100 µF + C3 0.1 µF at OUT", size=8.6, fill=BODY))
elems.append(text(330, 456, "close to pins; TO-220 tab → heatsink", size=8.4, fill=MUTED))
elems.append(text(330, 473, "C1 on IN · C2/C3 on L7805 OUT", size=8.4, fill=MUTED))

# INA219
box(40, 725, 300, 160, "INA219 — 5 V bus monitor (high side)",
    ["VIN+ ← L7805 OUT (5.0 V)", "VIN− → 5 V rail",
     "VCC 3V3 · I2C1 0x40 (A0→GND)", "optional 2nd INA219 0x41 (A0→3V3)",
     "1 mA max · shunt on breakout"],
    tfont=11.4, lstart=42, lstep=15, lsize=9.0)
for py, lab in [(755, "VCC"), (775, "SCL"), (795, "SDA"), (815, "A0"), (835, "GND")]:
    pinlabel(340, py, lab, "right", size=8.8)

# power notes
box(40, 920, 480, 76, "Grounding",
    ["Single star point at L7805 GND pin / BMS P−.",
     "All module GNDs, BlackPill GND, ST-LINK GND and pack − return here.",
     "TP4056 chargers share no pack ground."],
    tfont=10.5, lstart=40, lstep=13.5, lsize=8.7)

# ================================================================ MCU PANEL
# LDO
box(580, 300, 190, 96, "BlackPill LDO (onboard)",
    ["250 mA · 5 V → 3.3 V", "37.3 mA typ / 72.6 mA pk", "29 % of 250 mA"],
    tfont=10.8, lstart=58, lstep=13, lsize=8.2)
elems.append(text(590, 340, "5 V", size=8.2, fill=C_5V))
elems.append(text(760, 340, "3.3 V", size=8.2, fill=C_3V3, anchor="end"))

# ST-LINK
box(580, 410, 190, 96, "ST-LINK V2 — SWD",
    ["PC USB", "3V3 VAPP: NC when powered"],
    tfont=10.8, tdy=20, lstart=38, lstep=14, lsize=8.4)
for py, lab in [(432, "SWDIO"), (450, "SWCLK"), (468, "NRST")]:
    pinlabel(770, py, lab, "right", size=8.6)
elems.append(text(606, 480, "PA13 / PA14 / NRST", size=8.2, fill=MUTED))

# BlackPill
box(860, 132, 400, 340, "STM32F411CEU6 BlackPill V3.1", fill="#ffffff", stroke="#1e293b")
elems.append(text(874, 170, "100 MHz · 512 KB flash · 128 KB SRAM · 25 MHz HSE / 32 kHz LSE",
                  size=8.5, fill=MUTED))
elems.append(text(874, 452, "free: PA5–PA7 · PA15 · PB10 · PB1 · PC13",
                  size=8.6, fill=MUTED))
elems.append(text(874, 464, "PA5 held for future servo (#67); no servo wiring now",
                  size=7.8, fill=MUTED))

bb_left = [(182, "5V"), (205, "GND"), (235, "NRST"), (257, "PA13 · SWDIO"),
           (279, "PA14 · SWCLK"), (300, "PA0 · EXTI0"), (325, "PA4 · ADC1_IN4"), (348, "3V3")]
for py, lab in bb_left:
    pinlabel(860, py, lab, "left", size=8.8)
bb_right = [(182, "PB8 · SCL"), (200, "PB9 · SDA"), (217, "PB12 · CS"), (235, "PB13 · SCK"),
            (252, "PB14 · MISO"), (270, "PB15 · MOSI"), (287, "PA9 · TX"), (305, "PA10 · RX"),
            (322, "PA2 · TX"), (340, "PA3 · RX"), (357, "PB4 · M0"), (375, "PB5 · M1"),
            (392, "PB6 · AUX"), (410, "PB0 · LED"), (427, "PB7 · BUZ")]
for py, lab in bb_right:
    pinlabel(1260, py, lab, "right", size=8.8)

# ================================================================ SENSING PANEL
box(1404, 124, 280, 185, "BMI088 Shuttle 3.0 — IMU",
    ["accel ±24 g · 0x19", "gyro ±2000 dps · 0x69", "no magnetometer",
     "wake: 7C=00 · 7D=04 · 41=03", "SDO → 3V3 = 0x69 (low → 0x68)",
     "CS/GPIO5 straps: verify I2C"],
    tfont=11.0, lstart=44, lstep=14.2, lsize=8.7, tx=1472)
for py, lab in [(150, "VCC"), (182, "SCL"), (200, "SDA")]:
    pinlabel(1404, py, lab, "left", size=8.8)
pinlabel(1684, 170, "SDO", "right", size=8.8)
pinlabel(1684, 260, "GND", "right", size=8.8)

box(1404, 330, 280, 160, "GY-63 MS5611 — barometer",
    ["24-bit pressure 10–1200 mbar", "10 cm altitude",
     "PROM load · D1/D2 9.04 ms", "PS → 3V3 · CSB → GND", "I2C 0x77"],
    tfont=11.0, lstart=42, lstep=14.2, lsize=8.7, tx=1472)
for py, lab in [(372, "VCC"), (410, "SCL"), (430, "SDA")]:
    pinlabel(1404, py, lab, "left", size=8.8)
pinlabel(1684, 410, "GND", "right", size=8.8)

box(1740, 124, 226, 190, "I2C1 bus notes",
    ["BMI088: 0x19 accel / 0x69 gyro", "MS5611: 0x77",
     "INA219: 0x40 (A0→GND)", "optional INA219: 0x41 (A0→3V3)",
     "no extra pull-ups: R_eq", "1.8 kΩ (1 INA) / 1.53 kΩ (2 INA)",
     "INA219 taps I2C1 in power panel", "BMI088 SDO → 3V3 = 0x69",
     "MS5611 PS → 3V3, CSB → GND"],
    tfont=10.2, fill="#f5f3ff", stroke="#8b5cf6", lstart=40, lstep=14.5, lsize=8.4)
box(1740, 330, 226, 160, "Level / variant checks",
    ["BMI088 VDD + VDDIO → 3V3", "MS5611 VCC → 3V3 per canvas",
     "verify GY-63 regulator variant", "I2C1 shared: 0x19/69, 0x77, 0x40"],
    tfont=10.2, fill="#fffbeb", stroke="#d97706", lstart=42, lstep=14.5, lsize=8.4)

# ================================================================ 5 V MODULES PANEL
box(646, 596, 330, 204, "E22-400T30D-V2 — payload TX",
    ["433 MHz · 30 dBm · 515 mA TX pk", "14 mA RX · VCC 5 V · 3.3 V UART",
     "USART2: RXD←PA2 · TXD→PA3", "M0←PB4 · M1←PB5 · AUX→PB6",
     "470 µF 16 V + 100 nF at VCC"],
    tfont=11.2, lstart=44, lstep=14.6, lsize=8.8, tx=712)
for py, lab in [(648, "VCC"), (668, "GND"), (694, "RXD"), (713, "TXD"),
                (739, "M0"), (758, "M1"), (777, "AUX")]:
    pinlabel(646, py, lab, "left", size=8.6)

box(1000, 596, 200, 88, "Payload antenna",
    ["433 MHz · 3 dBi flexible", "SMA male → E22 SMA-K",
     "13.5 cm · clear of metal", "never TX without antenna"],
    tfont=10.4, tdy=20, lstart=36, lstep=12.6, lsize=8.2)

box(646, 818, 330, 176, "SPI microSD module + 16/32 GB card",
    ["5 V MANDATORY · 25 mA typ / 100 mA pk", "SPI2 PB12–PB15 · FAT32 CSV blocks",
     "verify 3.3 V level shifting (74LVC125A)", "100 µF + 100 nF at VCC · tape card"],
    tfont=11.2, lstart=44, lstep=14.6, lsize=8.8, tx=712)
for py, lab in [(862, "VCC"), (880, "GND"), (900, "CS"), (918, "SCK"), (936, "MISO"), (954, "MOSI")]:
    pinlabel(646, py, lab, "left", size=8.6)

box(1000, 700, 400, 210, "GY-NEO7MV — GPS",
    ["5 V · MS621FE backup · 67 mA", "USART1 9600 bps · NMEA/UBX",
     "3.3 V TTL UART", "TXD→PA10 (RX) · RXD→PA9 (TX)",
     "PPS optional — not wired", "100 µF + 100 nF at VCC"],
    tfont=11.2, lstart=44, lstep=14.6, lsize=8.8, tx=1064)
for py, lab in [(744, "VCC"), (762, "GND"), (786, "TXD"), (804, "RXD"), (828, "PPS")]:
    pinlabel(1000, py, lab, "left", size=8.6)

box(1000, 925, 400, 75, "5 V decoupling (draw at module VCC–GND)",
    ["E22: 470 µF 16 V + 100 nF · microSD: 100 µF + 100 nF",
     "GPS: 100 µF + 100 nF · L7805: 0.33 µF IN, 100 µF + 0.1 µF OUT"],
    tfont=9.8, tdy=20, lstart=38, lstep=13.5, lsize=8.4)

# ================================================================ USER I/O PANEL
box(1450, 600, 240, 150, "Status LED — PB0 / TIM3_CH3 PWM",
    ["3.3 V domain · ~4.5 mA", "PWM brightness (course PWM requirement)",
     "anode ← 330 Ω ← PB0; cathode → GND"],
    tfont=10.8, tdy=22, lstart=104, lstep=14, lsize=8.4)

box(1760, 600, 200, 150, "Buzzer — PB7 · TIM4 PWM",
    ["3.3 V module", "< 1 mA trigger", "alarm tone", "recovery beacon"],
    tfont=10.6, lstart=44, lstep=14.2, lsize=8.6, tx=1804)
for py, lab in [(644, "VCC"), (674, "I/O"), (704, "GND")]:
    pinlabel(1760, py, lab, "left", size=8.6)

box(1450, 770, 240, 140, "KEY button — PA0 / EXTI0",
    ["PA0 → GND · internal pull-up", "EXTI0 · debounced in firmware", "mode cycle to FSM"],
    tfont=10.8, tdy=22, lstart=106, lstep=13, lsize=8.4)

box(1760, 770, 200, 240, None,
    ["8.4 V → 2.80 V max", "Vbat = ADC/4095 × 3.3 × 3"],
    lstart=202, lstep=14, lsize=8.4)
elems.append(text(1774, 790, "Battery sense", size=10.8, fill=INK, weight="bold"))
elems.append(text(1774, 804, "PA4 · ADC1_IN4", size=9.6, fill=INK, weight="bold"))
elems.append(text(1774, 818, "2S + after DC131", size=8.6, fill=C_PWR))

# ================================================================ GROUND STATION PANEL
box(40, 1100, 190, 100, "Ground antenna",
    ["3 dBi flexible · 433 MHz", "SMA male → ground E22", "clear of metal"],
    tfont=10.6, lstart=42, lstep=15, lsize=8.8)

box(270, 1092, 300, 160, "E22-400T30D-V2 — ground RX",
    ["external 5 V 2 A (TX 515 mA)", "not USB-powered",
     "same channel · 9.6 kbps air", "UART 3.3 V"],
    tfont=10.8, lstart=42, lstep=15, lsize=8.8)
for py, lab in [(1126, "VCC"), (1150, "GND"), (1174, "TXD"), (1198, "RXD")]:
    pinlabel(570, py, lab, "right", size=8.8)

box(650, 1092, 280, 160, "E15-USB-T2 — USB-TTL",
    ["PC USB 5 V in", "ground E22 UART (3.3 V)", "USB serial → PC", "replaces CP2102"],
    tfont=10.8, lstart=42, lstep=15, lsize=8.8, tx=702)
for py, lab in [(1150, "GND"), (1174, "RXD"), (1198, "TXD")]:
    pinlabel(650, py, lab, "left", size=8.8)
pinlabel(930, 1174, "USB", "right", size=8.8)

box(1000, 1092, 300, 160, "PC — Python viewer + CSV logger",
    ["USB serial 115200", "live 5 Hz view · CSV log", "loss < 2 %",
     "match channel + 9.6 kbps both ends"],
    tfont=10.8, lstart=42, lstep=15, lsize=8.8, tx=1042)
pinlabel(1000, 1174, "USB", "left", size=8.8)

box(1340, 1092, 620, 160, "Ground station notes",
    ["• RF link: payload antenna ↔ ground antenna (433 MHz, 3 dBi each)",
     "• Ground E22 needs external 5 V 2 A — TX 515 mA exceeds USB 500 mA",
     "• E15-USB-T2: PC USB 5 V in, 3.3 V UART, common ground with E22",
     "• Ground E22 M0/M1: set at bench to match payload air rate (not payload wiring)",
     "• Payload and ground share no ground wire — RF link only"],
    tfont=10.4, lstart=42, lstep=18, lsize=8.8)

# ================================================================ WIRES
# ---- power chain (red = 2S pack, orange = 5 V, gray = GND)
wire([(100, 252), (100, 290)], C_PWR, 2.2)          # pack B+ -> BMS B+
wire([(220, 252), (220, 290)], C_GND, 2.2)          # pack B- -> BMS B-
wire([(100, 386), (100, 424)], C_PWR, 2.2)          # BMS P+ -> DC131 IN+
wire([(220, 386), (220, 424)], C_GND, 2.2)          # BMS P- -> DC131 IN-
wire([(100, 508), (100, 545)], C_PWR, 2.2)          # DC131 OUT+ -> L7805 IN
wire([(220, 508), (220, 516)], C_GND, 2.0)          # DC131 OUT- -> GND
wire([(120, 675), (120, 725)], C_5V, 2.2)           # L7805 OUT -> INA219 VIN+
wire([(210, 675), (210, 692)], C_GND, 2.0)          # L7805 GND -> GND
wire([(120, 885), (120, 905), (552, 905)], C_5V, 2.4)  # INA219 VIN- -> 5V bus
elems.append(text(232, 283, "2S 6.0–8.4 V · cell taps", size=8.4, fill=MUTED))
elems.append(text(232, 410, "protected 2S +", size=8.4, fill=C_PWR))
elems.append(text(112, 530, "switched 6.0–8.4 V", size=8.4, fill=C_PWR))

# ---- 5 V bus
wire([(552, 182), (552, 980)], C_5V, 2.6)           # 5 V rail vertical bus
wire([(552, 182), (860, 182)], C_5V, 2.2)           # bus -> BlackPill 5V pin
wire([(552, 348), (580, 348)], C_5V, 2.0)           # bus -> LDO IN
elems.append(text(600, 176, "5 V rail", size=8.8, fill=C_5V))
elems.append(text(300, 897, "5 V rail → modules / LDO", size=8.6, fill=C_5V, anchor="middle"))

# ---- 3.3 V rail
wire([(770, 348), (860, 348)], C_3V3, 2.2)          # LDO OUT -> BlackPill 3V3
wire([(820, 348), (820, 492), (1367, 492), (1367, 150)], C_3V3, 2.2)  # -> sensors bus
wire([(1367, 150), (1404, 150)], C_3V3, 2.0)       # BMI088 VCC
wire([(1367, 372), (1404, 372)], C_3V3, 2.0)       # MS5611 VCC
elems.append(text(1000, 484, "3.3 V rail → sensors (3V3 tags: INA219, buzzer)", size=8.6, fill=C_3V3))

# ---- I2C1
wire([(1260, 182), (1404, 182)], C_I2C, 2.0)        # PB8 SCL -> BMI088 SCL
wire([(1388, 182), (1388, 410), (1404, 410)], C_I2C, 2.0)  # SCL branch -> MS5611
wire([(1260, 200), (1404, 200)], C_I2C, 2.0)        # PB9 SDA -> BMI088 SDA
wire([(1396, 200), (1396, 430), (1404, 430)], C_I2C, 2.0)  # SDA branch -> MS5611

# ---- RF
wire([(976, 638), (1000, 638)], C_RF, 2.4)          # E22 SMA -> payload antenna
wire([(230, 1150), (270, 1150)], C_RF, 2.4)         # ground antenna -> ground E22
elems.append(text(250, 1142, "RF", size=8.0, fill=C_RF, anchor="middle"))

# ---- ground station UART / USB
wire([(570, 1150), (650, 1150)], C_GND, 1.9)        # E22 GND <-> E15 GND
wire([(570, 1174), (650, 1174)], C_RF, 2.0)         # E22 TXD -> E15 RXD
wire([(570, 1198), (650, 1198)], C_RF, 2.0)         # E22 RXD <- E15 TXD
wire([(930, 1174), (1000, 1174)], C_U2, 2.0)        # E15 USB -> PC
wire([(570, 1126), (586, 1126)], C_5V, 2.0)         # external 5 V to ground E22

# ---- local user I/O circuits
# LED circuit (y=662)
wire([(1510, 662), (1524, 662)], C_GPIO, 1.9)
wire([(1566, 662), (1590, 662)], C_GPIO, 1.9)
wire([(1624, 662), (1650, 662)], C_GND, 1.9)
# KEY circuit (y=836)
wire([(1510, 836), (1538, 836)], C_GPIO, 1.9)
wire([(1572, 836), (1610, 836)], C_GND, 1.9)
# divider (node x=1796, cap branch x=1836)
wire([(1796, 824), (1796, 828)], C_PWR, 1.9)
wire([(1796, 856), (1796, 878)], C_PWR, 1.9)
wire([(1796, 878), (1796, 888)], C_PWR, 1.9)
wire([(1796, 916), (1796, 942)], C_GND, 1.9)
wire([(1796, 878), (1836, 878), (1836, 892)], C_GPIO, 1.7)
wire([(1836, 920), (1836, 942), (1796, 942)], C_GND, 1.7)
wire([(1836, 878), (1866, 878)], C_GPIO, 1.7)

# ---- GND / pin-to-tag links
wire([(860, 205), (846, 205)], C_GND, 1.8)          # BlackPill GND pin -> symbol
wire([(660, 506), (660, 524)], C_GND, 1.8)          # ST-LINK GND pin -> symbol
wire([(1684, 260), (1698, 260)], C_GND, 1.8)        # BMI088 GND -> symbol
wire([(1684, 410), (1698, 410)], C_GND, 1.8)        # MS5611 GND -> symbol
wire([(646, 668), (628, 668)], C_GND, 1.8)          # E22 GND -> symbol
wire([(646, 880), (628, 880)], C_GND, 1.8)          # microSD GND -> symbol
wire([(1000, 762), (982, 762)], C_GND, 1.8)         # GPS GND -> symbol
wire([(1760, 704), (1740, 704)], C_GND, 1.8)        # buzzer GND -> symbol
# INA219 A0 tied to GND pin -> single ground symbol (address 0x40)
wire([(340, 815), (350, 815), (350, 835), (340, 835)], C_GND, 1.8)
# INA219 right-side tags
wire([(340, 755), (346, 755)], C_3V3, 1.8)
wire([(340, 775), (346, 775)], C_I2C, 1.8)
wire([(340, 795), (346, 795)], C_I2C, 1.8)
# BMI088 SDO strap
wire([(1684, 170), (1702, 170)], C_3V3, 1.8)
# MCU left-side tags
for py in [235, 257, 279, 300, 325]:
    wire([(850, py), (860, py)], C_GPIO, 1.7)
# MCU right-side tags
mcu_right = [(217, C_SPI), (235, C_SPI), (252, C_SPI), (270, C_SPI),
             (287, C_U1), (305, C_U1), (322, C_U2), (340, C_U2),
             (357, C_GPIO), (375, C_GPIO), (392, C_GPIO), (410, C_GPIO), (427, C_GPIO)]
for py, col in mcu_right:
    wire([(1260, py), (1272, py)], col, 1.7)
# ST-LINK tags
for py in [432, 450, 468]:
    wire([(770, py), (790, py)], C_GPIO, 1.7)
# E22 tags
for py, col in [(648, C_5V), (694, C_U2), (713, C_U2), (739, C_GPIO), (758, C_GPIO), (777, C_GPIO)]:
    wire([(640, py), (646, py)], col, 1.7)
# microSD tags
for py, col in [(862, C_5V), (900, C_SPI), (918, C_SPI), (936, C_SPI), (954, C_SPI)]:
    wire([(640, py), (646, py)], col, 1.7)
# GPS tags
for py, col in [(744, C_5V), (786, C_U1), (804, C_U1), (828, C_GPIO)]:
    wire([(994, py), (1000, py)], col, 1.7)
# Buzzer tags
wire([(1754, 644), (1760, 644)], C_3V3, 1.7)
wire([(1754, 674), (1760, 674)], C_GPIO, 1.7)

# ================================================================ SYMBOLS & DOTS
# junction dots
dot(552, 348, C_5V)
dot(552, 905, C_5V)
dot(820, 348, C_3V3)
dot(1367, 372, C_3V3)
dot(1388, 182, C_I2C)
dot(1396, 200, C_I2C)
dot(1796, 878, C_PWR)
dot(1836, 878, C_GPIO)
dot(1836, 942, C_GND)
dot(1796, 942, C_GND)

# ground symbols
gnd(220, 516)                # DC131 OUT- return
gnd(210, 692)                # L7805 GND
gnd(350, 835)                # INA219 A0 + GND (0x40)
gnd(846, 205)                # BlackPill GND pin
gnd(660, 524)                # ST-LINK GND
gnd(1698, 260)               # BMI088 GND
gnd(1698, 410)               # MS5611 GND
gnd(628, 668)                # E22 GND
gnd(982, 762)                # GPS GND
gnd(628, 880)                # microSD GND
gnd(1650, 662)               # LED cathode -> GND
gnd(1610, 836)               # KEY -> GND
gnd(1796, 942)               # divider bottom -> GND
gnd(1740, 704)               # buzzer GND

# pin circles on block edges (drawn after wires)
for px, py in [(100, 252), (220, 252), (100, 290), (220, 290), (100, 386), (220, 386),
               (100, 424), (220, 424), (100, 508), (220, 508), (100, 545), (120, 675),
               (210, 675), (120, 725), (120, 885), (340, 755), (340, 775), (340, 795),
               (340, 815), (340, 835), (552, 348), (552, 182)]:
    pin(px, py, "auto", C_PWR if px < 300 and py < 700 else BODY)
pin(580, 348, "left", C_5V)   # LDO IN
pin(770, 348, "right", C_3V3)  # LDO OUT
pin(660, 506, "bottom", C_GND)  # ST-LINK GND

for py in [182, 205, 235, 257, 279, 300, 325, 348]:
    pin(860, py, "left")
for py in [182, 200, 217, 235, 252, 270, 287, 305, 322, 340, 357, 375, 392, 410, 427]:
    pin(1260, py, "right")
for py in [432, 450, 468]:
    pin(770, py, "right")
for py in [150, 182, 200, 260]:
    pin(1404 if py != 260 else 1684, py, "left" if py != 260 else "right")
for py in [372, 410, 430]:
    pin(1404, py, "left")
for py in [648, 668, 694, 713, 739, 758, 777]:
    pin(646, py, "left")
for py in [862, 880, 900, 918, 936, 954]:
    pin(646, py, "left")
for py in [744, 762, 786, 804, 828]:
    pin(1000, py, "left")
for py in [644, 674, 704]:
    pin(1760, py, "left")
for py in [1126, 1150, 1174, 1198]:
    pin(570, py, "right")
for py in [1150, 1174, 1198]:
    pin(650, py, "left")
pin(1684, 170, "right")  # BMI SDO
pin(930, 1174, "right")  # E15 USB
pin(1000, 1174, "left")  # PC USB
pin(976, 638, "right")   # E22 SMA
pin(230, 1150, "right")  # ground antenna
pin(290, 190, "right")   # pack -> offline charger link

# LED and button symbols
resistor_h(1524, 1566, 662, color=C_GPIO, label="330 Ω")
led_h(1590, 662, color=C_GPIO)
elems.append(text(1604, 646, "LED", size=8.2, fill=BODY, anchor="middle"))
button_h(1538, 1572, 836, color=C_GPIO)
elems.append(text(1555, 820, "KEY", size=8.2, fill=BODY, anchor="middle"))

# divider symbols
resistor_v(1796, 828, 856, color=C_PWR, label="20 kΩ")
resistor_v(1796, 888, 916, color=C_PWR, label="10 kΩ")
cap_v(1836, 906, color=C_GPIO)
elems.append(text(1848, 909, "100 nF", size=8.6, fill=BODY))

# ================================================================ NET TAGS
# net labels on power stage pins
elems.append(text(107, 281, "B+", size=8.2, fill=C_PWR))
elems.append(text(212, 281, "B−", size=8.2, fill=C_GND, anchor="end"))
elems.append(text(107, 380, "P+", size=8.2, fill=C_PWR))
elems.append(text(212, 380, "P−", size=8.2, fill=C_GND, anchor="end"))
elems.append(text(107, 416, "IN+", size=8.2, fill=C_PWR))
elems.append(text(212, 416, "IN−", size=8.2, fill=C_GND, anchor="end"))
elems.append(text(107, 500, "OUT+", size=8.2, fill=C_PWR))
elems.append(text(212, 500, "OUT−", size=8.2, fill=C_GND, anchor="end"))

# MCU left side
tag(850, 235, "SWD_NRST", C_GPIO, anchor="right")
tag(850, 257, "SWDIO", C_GPIO, anchor="right")
tag(850, 279, "SWCLK", C_GPIO, anchor="right")
tag(850, 300, "KEY_PA0", C_GPIO, anchor="right")
tag(850, 325, "ADC_BAT", C_GPIO, anchor="right")
# MCU right side
tag(1272, 217, "SPI2_CS", C_SPI)
tag(1272, 235, "SPI2_SCK", C_SPI)
tag(1272, 252, "SPI2_MISO", C_SPI)
tag(1272, 270, "SPI2_MOSI", C_SPI)
tag(1272, 287, "USART1_TX", C_U1)
tag(1272, 305, "USART1_RX", C_U1)
tag(1272, 322, "USART2_TX", C_U2)
tag(1272, 340, "USART2_RX", C_U2)
tag(1272, 357, "E22_M0", C_GPIO)
tag(1272, 375, "E22_M1", C_GPIO)
tag(1272, 392, "E22_AUX", C_GPIO)
tag(1272, 410, "PB0_LED", C_GPIO)
tag(1272, 427, "PB7_BZ", C_GPIO)
# ST-LINK right side
tag(790, 432, "SWDIO", C_GPIO)
tag(790, 450, "SWCLK", C_GPIO)
tag(790, 468, "SWD_NRST", C_GPIO)
# Sensors straps
tag(1702, 170, "3V3", C_3V3)
# INA219 right side
tag(346, 755, "3V3", C_3V3)
tag(346, 775, "I2C1_SCL", C_I2C)
tag(346, 795, "I2C1_SDA", C_I2C)
elems.append(text(420, 762, "2nd INA219 (opt)", size=8.4, fill=MUTED))
elems.append(text(420, 774, "0x41 · A0→3V3", size=8.4, fill=MUTED))
elems.append(text(420, 786, "same 5 V / I2C1", size=8.4, fill=MUTED))
# E22 left side
tag(640, 648, "5V", C_5V, anchor="right")
tag(640, 694, "USART2_TX", C_U2, anchor="right")
tag(640, 713, "USART2_RX", C_U2, anchor="right")
tag(640, 739, "E22_M0", C_GPIO, anchor="right")
tag(640, 758, "E22_M1", C_GPIO, anchor="right")
tag(640, 777, "E22_AUX", C_GPIO, anchor="right")
# microSD left side
tag(640, 862, "5V", C_5V, anchor="right")
tag(640, 900, "SPI2_CS", C_SPI, anchor="right")
tag(640, 918, "SPI2_SCK", C_SPI, anchor="right")
tag(640, 936, "SPI2_MISO", C_SPI, anchor="right")
tag(640, 954, "SPI2_MOSI", C_SPI, anchor="right")
# GPS left side
tag(994, 744, "5V", C_5V, anchor="right")
tag(994, 786, "USART1_RX", C_U1, anchor="right")
tag(994, 804, "USART1_TX", C_U1, anchor="right")
tag(994, 828, "PPS_NC", C_GPIO, anchor="right")
# User I/O
tag(1510, 662, "PB0_LED", C_GPIO, anchor="right")
tag(1510, 836, "KEY_PA0", C_GPIO, anchor="right")
tag(1866, 878, "ADC_BAT", C_GPIO)
tag(1754, 644, "3V3", C_3V3, anchor="right")
tag(1754, 674, "PB7_BZ", C_GPIO, anchor="right")
# Ground station
tag(586, 1126, "5V EXT 2A", C_5V)

# ================================================================ FOOTER
elems.append(text(28, 1316,
                  "Generated by hardware/make_schematic.py from docs/blueprint.canvas (38 nodes: 6 groups + 32 text cards; 26 edges), issue #48 pin map and issue #64 — do not hand-edit. "
                  "Perfboard build: separation servo deferred (#67); status LED PB0 + buzzer PB7 are IN the build.",
                  size=8.6, fill="#64748b"))

# ================================================================ ASSEMBLE
svg = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="svgTitle svgDesc">',
    '<title id="svgTitle">EE304 payload hardware schematic (perfboard build, issue #64)</title>',
    '<desc id="svgDesc">Schematic of the EE304 payload: 2S 18650 pack, 2S BMS, DC131 DPST switch, L7805 5 V regulator, INA219 high-side monitor, 5 V rail, BlackPill V3.1 onboard 3.3 V LDO, STM32F411CEU6, BMI088 IMU, MS5611 barometer, microSD, GY-NEO7MV GPS, E22-400T30D-V2 LoRa TX, status LED on PB0, buzzer on PB7, KEY on PA0, PA4 battery divider, ST-LINK SWD, and the separate ground station. Generated by hardware/make_schematic.py.</desc>',
    '<g id="panels">',
    *elems,
    '</g>',
    '<g id="wires">',
    *wires,
    '</g>',
    '<g id="symbols-and-tags">',
    *top,
    '</g>',
    '</svg>',
]

out = Path(__file__).resolve().parent / "schematic.svg"
out.write_text("\n".join(svg) + "\n", encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
