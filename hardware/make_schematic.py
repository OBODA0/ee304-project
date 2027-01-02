#!/usr/bin/env python3
"""Generate hardware/schematic.svg for the EE304 payload build.

Sources of truth:
  - docs/blueprint.canvas (38 nodes = 6 groups + 32 text cards, 26 edges)
  - issue #48 resolution (perfboard build + final pin map)
  - issue #64 acceptance criteria
  - issue #80: pin layout of hardware/easyeda/Payload_Carrier.sch is the reference pin map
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
                  "STM32F411CEU6 BlackPill V3.1 · perfboard (#48) · 2S 18650 → 2S BMS → DC131 → L7805 → INA219 → 5 V → onboard LDO 3.3 V · pin map rev 2027-01-01 (#80)",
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
      "LED1 PB0 + LED2 PB1 + buzzer in build · onboard KEY (PA0) · separation servo deferred (#67)")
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

# DC131
box(40, 424, 250, 84, "DC131 DPST — arm / master switch",
    ["6 A DPST · 0 µA cutoff when off", "protected 2S + in → switched 2S + out"],
    tfont=11.4, lstart=42, lstep=15, lsize=9.0)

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
     "VCC 3V3 · I2C1 0x40 (A0,A1→GND)", "optional 2nd INA219 0x41 (A0→3V3)",
     "1 mA max · shunt on breakout"],
    tfont=11.4, lstart=42, lstep=15, lsize=9.0)
for py, lab in [(755, "VCC"), (775, "SCL"), (795, "SDA"), (815, "A0"), (835, "GND"), (855, "A1")]:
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
    ["250 mA · 5 V → 3.3 V", "41.8 mA typ / 77.1 mA pk", "31 % incl. LED2 (#80)"],
    tfont=10.8, lstart=58, lstep=13, lsize=8.2)
elems.append(text(590, 340, "5 V", size=8.2, fill=C_5V))
elems.append(text(760, 340, "3.3 V", size=8.2, fill=C_3V3, anchor="end"))

# ST-LINK — 3-pin SWD header: SWDIO, SWCLK, GND only (no NRST, no 3.3 V VAPP) (#80)
box(580, 410, 190, 96, "ST-LINK V2 — SWD (3-pin)",
    ["PC USB", "no NRST · no 3.3 V VAPP"],
    tfont=10.8, tdy=20, lstart=38, lstep=14, lsize=8.4)
for py, lab in [(440, "SWDIO"), (462, "SWCLK")]:
    pinlabel(770, py, lab, "right", size=8.6)
elems.append(text(606, 486, "PA13 / PA14 · J8 GND to star GND", size=8.2, fill=MUTED))

# BlackPill
box(860, 132, 400, 340, "STM32F411CEU6 BlackPill V3.1", fill="#ffffff", stroke="#1e293b")
elems.append(text(874, 170, "100 MHz · 512 KB flash · 128 KB SRAM · 25 MHz HSE / 32 kHz LSE",
                  size=8.5, fill=MUTED))
elems.append(text(874, 440, "free: PA5–PA7 · PA15 · PB10 · PC13 · NRST not wired (#80)",
                  size=8.6, fill=MUTED))
elems.append(text(874, 453, "PA5 held for future servo (#67); no servo wiring now",
                  size=7.8, fill=MUTED))

bb_left = [(182, "5V"), (204, "GND"), (226, "PA13 · SWDIO"), (248, "PA14 · SWCLK"),
           (270, "PA0 · KEY (onboard)"), (292, "PA1 · PPS"), (314, "PA4 · ADC1_IN4"), (348, "3V3")]
for py, lab in bb_left:
    pinlabel(860, py, lab, "left", size=8.8)
bb_right_spec = [
    ("PB8 · SCL", "I2C1_SCL", C_I2C), ("PB9 · SDA", "I2C1_SDA", C_I2C),
    ("PB12 · CS", "SPI2_CS", C_SPI), ("PB13 · SCK", "SPI2_SCK", C_SPI),
    ("PB14 · MISO", "SPI2_MISO", C_SPI), ("PB15 · MOSI", "SPI2_MOSI", C_SPI),
    ("PA9 · TX", "USART1_TX", C_U1), ("PA10 · RX", "USART1_RX", C_U1),
    ("PA2 · TX", "USART2_TX", C_U2), ("PA3 · RX", "USART2_RX", C_U2),
    ("PB4 · M0", "E22_M0", C_GPIO), ("PB5 · M1", "E22_M1", C_GPIO),
    ("PB6 · AUX", "E22_AUX", C_GPIO), ("PB0 · LED1", "PB0_LED", C_GPIO),
    ("PB1 · LED2", "PB1_LED", C_GPIO), ("PB3 · INT2", "IMU_INT2", C_GPIO),
    ("PA8 · INT1", "IMU_INT1", C_GPIO), ("PB7 · BUZ", "PB7_BZ", C_GPIO),
]
bb_right = [(180 + i * 16, lab) for i, (lab, _tag, _c) in enumerate(bb_right_spec)]
for py, lab in bb_right:
    pinlabel(1260, py, lab, "right", size=8.8)

# ================================================================ SENSING PANEL
box(1404, 124, 260, 185, "BMI088 Shuttle 3.0 — IMU",
    ["accel ±24 g · 0x19", "gyro ±2000 dps · 0x69", "no magnetometer",
     "wake: 7C=00 · 7D=04 · 41=03", "SDO → 3V3 = 0x69 (low → 0x68)",
     "CS/GPIO5 straps: verify I2C", "INT1 → PA8 · INT2 → PB3 (#80)"],
    tfont=11.0, lstart=44, lstep=14.2, lsize=8.7, tx=1472)
for py, lab in [(166, "VCC"), (182, "SCL"), (200, "SDA")]:
    pinlabel(1404, py, lab, "left", size=8.8)
for py, lab in [(170, "SDO"), (196, "INT1"), (214, "INT2"), (260, "GND")]:
    pinlabel(1664, py, lab, "right", size=8.8)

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
     "PPS → PA1 (GPS_PPS, #80)", "100 µF + 100 nF at VCC"],
    tfont=11.2, lstart=44, lstep=14.6, lsize=8.8, tx=1064)
for py, lab in [(744, "VCC"), (762, "GND"), (786, "TXD"), (804, "RXD"), (828, "PPS")]:
    pinlabel(1000, py, lab, "left", size=8.6)

box(1000, 925, 400, 75, "5 V decoupling (draw at module VCC–GND)",
    ["E22: 470 µF 16 V + 100 nF · microSD: 100 µF + 100 nF",
     "GPS: 100 µF + 100 nF · L7805: 0.33 µF IN, 100 µF + 0.1 µF OUT"],
    tfont=9.8, tdy=20, lstart=38, lstep=13.5, lsize=8.4)

# ================================================================ USER I/O PANEL
box(1450, 600, 240, 190, "Status LEDs — LED1 PB0 · LED2 PB1",
    [], tfont=10.8, tdy=22, lstart=104, lstep=14, lsize=8.4)
elems.append(text(1464, 744, "3.3 V domain · ~4.5 mA each", size=8.4, fill=BODY))
elems.append(text(1464, 758, "LED1: PB0 TIM3_CH3 PWM · LED2: PB1 GPIO", size=8.4, fill=BODY))
elems.append(text(1464, 772, "330 Ω in series with each anode; cathode → GND", size=8.4, fill=BODY))

box(1760, 600, 200, 150, "Buzzer — PB7 · TIM4 PWM",
    ["3.3 V module", "< 1 mA trigger", "alarm tone", "recovery beacon"],
    tfont=10.6, lstart=44, lstep=14.2, lsize=8.6, tx=1804)
for py, lab in [(644, "VCC"), (674, "I/O"), (704, "GND")]:
    pinlabel(1760, py, lab, "left", size=8.6)

box(1450, 800, 240, 140, "KEY — onboard BlackPill button (PA0)",
    ["no external KEY net and no KEY header (#80)", "PA0 / EXTI0 or polling · debounced",
     "mode cycle to FSM", "polarity to verify: assumed active-high"],
    tfont=10.8, tdy=22, lstart=52, lstep=15, lsize=8.4)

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
wire([(820, 348), (820, 492), (1367, 492), (1367, 166)], C_3V3, 2.2)  # -> sensors bus
wire([(1367, 166), (1404, 166)], C_3V3, 2.0)       # BMI088 VCC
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
# LED1 circuit (y=662) and LED2 circuit (y=702) — PA0 KEY is onboard, no external circuit (#80)
for ly in (662, 702):
    wire([(1510, ly), (1524, ly)], C_GPIO, 1.9)
    wire([(1566, ly), (1590, ly)], C_GPIO, 1.9)
    wire([(1624, ly), (1650, ly)], C_GND, 1.9)
# divider (node x=1796, cap branch x=1836)
wire([(1796, 824), (1796, 828)], C_PWR, 1.9)
wire([(1796, 856), (1796, 878)], C_PWR, 1.9)
wire([(1796, 878), (1796, 888)], C_PWR, 1.9)
wire([(1796, 916), (1796, 942)], C_GND, 1.9)
wire([(1796, 878), (1836, 878), (1836, 892)], C_GPIO, 1.7)
wire([(1836, 920), (1836, 942), (1796, 942)], C_GND, 1.7)
wire([(1836, 878), (1866, 878)], C_GPIO, 1.7)

# ---- GND / pin-to-tag links
wire([(860, 204), (846, 204)], C_GND, 1.8)          # BlackPill GND pin -> symbol
wire([(660, 506), (660, 524)], C_GND, 1.8)          # ST-LINK GND pin -> symbol
wire([(1664, 260), (1678, 260)], C_GND, 1.8)        # BMI088 GND -> symbol
wire([(1684, 410), (1698, 410)], C_GND, 1.8)        # MS5611 GND -> symbol
wire([(646, 668), (628, 668)], C_GND, 1.8)          # E22 GND -> symbol
wire([(646, 880), (628, 880)], C_GND, 1.8)          # microSD GND -> symbol
wire([(1000, 762), (982, 762)], C_GND, 1.8)         # GPS GND -> symbol
wire([(1760, 704), (1740, 704)], C_GND, 1.8)        # buzzer GND -> symbol
# INA219 A0 + A1 tied to GND pin -> single ground symbol (address 0x40)
wire([(340, 815), (350, 815), (350, 855), (340, 855)], C_GND, 1.8)
wire([(340, 835), (350, 835)], C_GND, 1.8)
# INA219 right-side tags
wire([(340, 755), (346, 755)], C_3V3, 1.8)
wire([(340, 775), (346, 775)], C_I2C, 1.8)
wire([(340, 795), (346, 795)], C_I2C, 1.8)
# BMI088 SDO strap + interrupt lines to PA8 / PB3
wire([(1664, 170), (1682, 170)], C_3V3, 1.8)
wire([(1664, 196), (1682, 196)], C_GPIO, 1.8)
wire([(1664, 214), (1682, 214)], C_GPIO, 1.8)
# MCU left-side tags (PA13 SWDIO, PA14 SWCLK, PA1 PPS, PA4 battery ADC)
for py in [226, 248, 292, 314]:
    wire([(850, py), (860, py)], C_GPIO, 1.7)
# MCU right-side tags
for (tagtext, col), (py, _lab) in zip([(t, c) for _l, t, c in bb_right_spec], bb_right):
    wire([(1260, py), (1272, py)], col, 1.7)
# ST-LINK tags
for py in [440, 462]:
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
dot(350, 835, C_GND)

# ground symbols
gnd(220, 516)                # DC131 OUT- return
gnd(210, 692)                # L7805 GND
gnd(350, 855)                # INA219 A0 + A1 + GND (0x40)
gnd(846, 204)                # BlackPill GND pin
gnd(660, 524)                # ST-LINK GND
gnd(1678, 260)               # BMI088 GND
gnd(1698, 410)               # MS5611 GND
gnd(628, 668)                # E22 GND
gnd(982, 762)                # GPS GND
gnd(628, 880)                # microSD GND
gnd(1650, 662)               # LED1 cathode -> GND
gnd(1650, 702)               # LED2 cathode -> GND
gnd(1796, 942)               # divider bottom -> GND
gnd(1740, 704)               # buzzer GND

# pin circles on block edges (drawn after wires)
for px, py in [(100, 252), (220, 252), (100, 290), (220, 290), (100, 386), (220, 386),
               (100, 424), (220, 424), (100, 508), (220, 508), (100, 545), (120, 675),
               (210, 675), (120, 725), (120, 885), (340, 755), (340, 775), (340, 795),
               (340, 815), (340, 835), (340, 855), (552, 348), (552, 182)]:
    pin(px, py, "auto", C_PWR if px < 300 and py < 700 else BODY)
pin(580, 348, "left", C_5V)   # LDO IN
pin(770, 348, "right", C_3V3)  # LDO OUT
pin(660, 506, "bottom", C_GND)  # ST-LINK GND

for py in [182, 204, 226, 248, 270, 292, 314, 348]:
    pin(860, py, "left")
for py, _lab in bb_right:
    pin(1260, py, "right")
for py in [440, 462]:
    pin(770, py, "right")
for py in [166, 182, 200]:
    pin(1404, py, "left")
for py in [170, 196, 214, 260]:
    pin(1664, py, "right")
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
# BMI088 SDO / INT1 / INT2 / GND pins are drawn in the loop above
pin(930, 1174, "right")  # E15 USB
pin(1000, 1174, "left")  # PC USB
pin(976, 638, "right")   # E22 SMA
pin(230, 1150, "right")  # ground antenna
pin(290, 190, "right")   # pack -> offline charger link

# LED symbols: LED1 (PB0) and LED2 (PB1), 330 Ω each
for ly, lab in ((662, "LED1"), (702, "LED2")):
    resistor_h(1524, 1566, ly, color=C_GPIO, label="330 Ω")
    led_h(1590, ly, color=C_GPIO)
    elems.append(text(1604, ly - 16, lab, size=8.2, fill=BODY, anchor="middle"))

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

# MCU left side (PA0 KEY has no external net: onboard BlackPill button)
tag(850, 226, "SWDIO", C_GPIO, anchor="right")
tag(850, 248, "SWCLK", C_GPIO, anchor="right")
tag(850, 292, "GPS_PPS", C_GPIO, anchor="right")
tag(850, 314, "ADC_BAT", C_GPIO, anchor="right")
# MCU right side
for (tagtext, col), (py, _lab) in zip([(t, c) for _l, t, c in bb_right_spec], bb_right):
    tag(1272, py, tagtext, col)
# ST-LINK right side (3-pin header: no NRST)
tag(790, 440, "SWDIO", C_GPIO)
tag(790, 462, "SWCLK", C_GPIO)
# Sensors straps + IMU interrupts
tag(1682, 170, "3V3", C_3V3)
tag(1682, 196, "IMU_INT1", C_GPIO, size=8.0)
tag(1682, 214, "IMU_INT2", C_GPIO, size=8.0)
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
tag(994, 828, "GPS_PPS", C_GPIO, anchor="right")
# User I/O
tag(1510, 662, "PB0_LED", C_GPIO, anchor="right")
tag(1510, 702, "PB1_LED", C_GPIO, anchor="right")
tag(1866, 878, "ADC_BAT", C_GPIO)
tag(1754, 644, "3V3", C_3V3, anchor="right")
tag(1754, 674, "PB7_BZ", C_GPIO, anchor="right")
# Ground station
tag(586, 1126, "5V EXT 2A", C_5V)

# ================================================================ FOOTER
elems.append(text(28, 1316,
                  "Generated by hardware/make_schematic.py from docs/blueprint.canvas (38 nodes: 6 groups + 32 text cards; 26 edges), issue #48 pin map, issue #64 and issue #80 (EasyEDA carrier pin map) — do not hand-edit. "
                  "Perfboard build: separation servo deferred (#67); LED1 PB0 + LED2 PB1 + buzzer PB7 are IN the build; KEY is the onboard BlackPill button (no external net); SWD header has no NRST.",
                  size=8.6, fill="#64748b"))

# ================================================================ ASSEMBLE
svg = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="svgTitle svgDesc">',
    '<title id="svgTitle">EE304 payload hardware schematic (perfboard build, issue #64)</title>',
    '<desc id="svgDesc">Schematic of the EE304 payload: 2S 18650 pack, 2S BMS, DC131 DPST switch, L7805 5 V regulator, INA219 high-side monitor, 5 V rail, BlackPill V3.1 onboard 3.3 V LDO, STM32F411CEU6, BMI088 IMU with INT1 on PA8 and INT2 on PB3, MS5611 barometer, microSD, GY-NEO7MV GPS with PPS on PA1, E22-400T30D-V2 LoRa TX, status LEDs LED1 on PB0 and LED2 on PB1, buzzer on PB7, onboard BlackPill KEY on PA0 (no external net), PA4 battery divider, 3-pin ST-LINK SWD header (SWDIO, SWCLK, GND; no NRST), and the separate ground station. Pin map per issue #80. Generated by hardware/make_schematic.py.</desc>',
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
