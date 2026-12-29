# Payload physical assembly — perfboard build (#74)

Companion to [assembly.svg](assembly.svg) (top view, 2400 × 1600, `viewBox="0 0 2400 1600"`).
Geometry and all placement numbers come from `hardware/make_assembly.py`; electrical nets, refs and
the power tree come from [wiring.md](wiring.md). Colour classes match [schematic.svg](schematic.svg).

**Regenerate** (from the repo root, deterministic — no timestamps, so `git diff` shows real changes only):

```bash
python3 hardware/make_assembly.py     # writes hardware/assembly.svg (~216 KB)
```

Do not hand-edit the SVG.

## Board and grid

| Item | Value |
|---|---|
| Perfboard (assumed) | 138 × 100 mm single-sided phenolic/FR-4, 2.54 mm pitch |
| Drawing scale | 6 px/mm; board drawn 828 × 600 px at (120, 220); grid step 15.24 px |
| Usable grid | ⌊138/2.54⌋ × ⌊100/2.54⌋ = 54 × 39 holes, 6 px inset from each edge |
| Mounting holes (mm) | (8,10) (62,10) (116,10) (8,50) (116,50) (8,90) (62,90) (116,90) — 8× Ø3.2 mm for M3 standoffs |
| Zones | A power-in (left edge) · B MCU + E22 + RF (top edge) · C I/O + sense (right edge) |

## Module placement map (mm, top-left of module body)

| Ref | Module | Size (mm) | Origin (x, y) | Notes |
|---|---|---|---|---|
| J12 | 2S 18650 holder (2× SERTEC 1500 mAh 20 C) | 64 × 78 | (4, 4) | left 64 mm of board; cells vertical |
| J13 | 2S BMS (5–10 A, OV/UV/short) | 36 × 18 | (36, 70) | raised on holder cover, 4 mm stand-off |
| J14 | DC131 DPST arm switch | 36 × 14 | (4, 84) | panel-mounted at left edge, lever outboard |
| J15 | L7805 TO-220 + heatsink | 30 × 22 (heatsink) | (52, 72) | sink 48–78 × 68–90; TO-220 tab to sink |
| — | C1 0.33 µF / C3 0.1 µF / C2 100 µF | — | (84, 76) / (86, 72) / (86, 84) | at L7805 IN / OUT / OUT |
| J7 | INA219 (0x40, 5 V shunt) | 20 × 28 | (92, 72) | VIN+/VIN− screw terminals on left |
| J1 | BlackPill V3.1 STM32F411CEU6, 2×20 | 53 × 21 | (68, 4) | USB-C to the left; removable socket strips |
| J8 | ST-LINK V2 SWD header (1×5) | 28 × 12 | (68, 27) | off-board dupont; VAPP NC while powered |
| J3 | microSD module + card | 32 × 26 | (36, 24) | card taped in; verify 74LVC125A level shift |
| — | C6 100 µF / C7 100 nF | — | (69, 34) / (69, 39.5) | at microSD VCC |
| J4 | GY-NEO7MV GPS (USART1, 9600) | 32 × 16 | (36, 52) | patch antenna up/outward; MS621FE backup |
| — | C8 100 µF / C9 100 nF | — | (69, 56) / (69, 61.5) | at GPS VCC |
| J5 | BMI088 Shuttle 3.0 (0x19 / 0x69) | 24 × 26 | (105, 70) | P1 (1×7) left, P2 (1×9) right |
| J6 | MS5611 GY-63 (0x77) | 22 × 22 | (105, 34) | baro port faces open air, away from L7805 |
| J2 | E22-400T30D-V2 (433 MHz, 30 dBm) | 22 × 28 | (112, 4) | 1×7 header on bottom edge, SMA-K on right edge |
| — | C4 470 µF / C5 100 nF | — | (108, 34) / (108, 41) | at E22 VCC |
| — | SMA-J bulkhead | — | (136, 18) | board edge; pigtail to E22 SMA-K |
| J10 | D1 status LED + 330 Ω | — | LED (109, 56), R at +44 px | PB0, ~4.5 mA |
| J9 | KEY button | 24 × 24 px | (118, 72) | PA0, EXTI0, to GND |
| J11 | Active buzzer module | 16 × 14 | (112, 82) | PB7, TIM4 PWM, 3.3 V VCC |
| — | R1 20 kΩ / R2 10 kΩ / C10 100 nF | — | (101, 90) / (101, 98) / (106, 97) | PA4 divider after DC131 (0–2.80 V max) |
| — | 433 MHz 3 dBi antenna | 13.5 cm | off top-right edge | SMA male → bulkhead; clear of metal |

**Not on the board / not in the build:** separation servo (deferred to #67; no servo wiring, power or
header — **PA5 free**), TP4056 ×3 (offline only).

## Wire colour classes

| Colour | Net class |
|---|---|
| Red `#dc2626` | 2S pack / BMS P+/P− / DC131 switched input (protected 6.0–8.4 V) |
| Orange `#ea580c` | 5 V rail (L7805 OUT → INA219 VIN+ → bus → BlackPill/E22/microSD/GPS, C2–C9) |
| Blue `#1d4ed8` | 3.3 V / logic rail (BlackPill 3V3 → BMI088, MS5611, INA219, buzzer) |
| Grey `#64748b` | GND — star at L7805 GND / BMS P−; bottom bus along y ≈ 94 mm |
| Purple `#7c3aed` | I2C1 (PB8 SCL / PB9 SDA → BMI088, MS5611, INA219) |
| Teal `#0e7490` | SPI2 (PB12–PB15 → microSD CS/SCK/MISO/MOSI) |
| Green `#059669` | USART1 GPS (PA9/PB10 cross to GPS RXD/TXD) |
| Olive `#4d7c0f` | USART2 E22 (PA2/PA3 cross to RXD/TXD; M0/M1/AUX as GPIO) |
| Slate `#334155` | GPIO / control / SWD (PB0, PB7, PA0, PA4 divider, SWD) |
| Pink `#db2777` | RF 433 MHz (E22 SMA-K → bulkhead → antenna; ground station coax) |
| Amber dashed `#b45309` | Offline / not wired in pack (TP4056, J8 3V3 VAPP when powered) |

Crossings use the board-coloured halo rule: the run on top carries a halo, so a crossing reads as a hop.

## Routing and bundling

- **Power chain runs short and left-to-right**: holder → BMS pads → DC131 → L7805 → INA219 → 5 V bus (y ≈ 86 mm) → branches up to MCU bay, E22, microSD (x ≈ 33 mm riser) and GPS.
- **5 V bus** along y ≈ 86 mm from INA219 VIN− to x = 135 mm; taps at x ≈ 33 mm (microSD/GPS), x ≈ 66 mm (BlackPill 5V pin), right edge (E22 VCC).
- **3.3 V rail** along y ≈ 47 mm from BlackPill 3V3 to BMI088 / MS5611 / INA219 / buzzer; I2C trunks run at y ≈ 28–29 mm down x ≈ 123/124.6 mm.
- **GND**: single star at (60, 97) mm near L7805 GND; returns drop to the bottom bus y ≈ 94 mm. Do not daisy-chain module grounds.
- **SPI2** lanes at y ≈ 23–44 px steps under the MCU bay into microSD pads; **USART1** at y ≈ 49–51.5 mm; **USART2/E22 control** lanes at y ≈ 9.5 + 6.5·i mm to the E22 header.
- **Bundle**: twist each power pair (2S, 5 V, GND) as a pair; keep I2C/SPI/UART flat ribbon or twisted triplet away from the L7805 heatsink and the E22 antenna feed. RF coax is a short direct pigtail — never bundled with switching/power wires.
- **Decoupling at the pins**: C1/C2/C3 at L7805; C4/C5 at E22 VCC; C6/C7 at microSD; C8/C9 at GPS; C10 across R2 at PA4.

## Clearance / conflict checks

- 2S holder occupies the left 64 mm; BMS sits on the holder cover with a 4 mm stand-off so no BMS pad touches cell cans or the board.
- L7805 heatsink (48–78, 68–90) keeps ≥ 8 mm to the DC131 body at (4–40, 84–98); no wire run crosses the sink fins.
- DC131 lever protrudes at the left edge — no module or standoff within its swing.
- E22 SMA-K at (134, 18) and SMA-J bulkhead at (136, 18): coax leaves the board edge; antenna is off-board, clear of metal (mount ≥ 1 m from ground station antenna and away from the 2S pack).
- MS5611 at (105, 34) sits upwind of the L7805 heatsink; module pin order is illustrative — verify silkscreen.
- Mounting holes at 8/62/116 × 10/50/90 mm are clear of every module body and of the trace corridors (closest: E22 mounting holes and the L7805 heatsink corner).
- No module body overlaps another; all 115 connection points (J1–J15, 94 + 7 + 14) plus C1–C10 and the three resistors have a pad or terminal shown.

## Grounding / TP4056 offline note

- **Single star ground** at the L7805 GND pin / BMS P− junction; every module GND returns there via the bottom bus. No ground loops through the MCU bay.
- **TP4056 ×3 are offline only**: bench cell chargers (5 V USB in, one cell each, unattended on a non-flammable surface). No TP4056 input, output or ground is wired to the 2S pack, BMS, DC131, L7805 or the board ground. They never appear as a pack net.
- **PA5 is free** — no servo header, no servo power, no servo wiring in this build.

## Ground station (separate side box — not on the payload perfboard)

Drawn at right (x ≥ 1460 px) as a separate assembly that shares **no ground wire** with the payload; the link is RF only.

- Second 3 dBi antenna → second E22-400T30D-V2 (same channel, 9.6 kbps) → E15-USB-T2 → PC (USB serial 115200, 5 Hz view, CSV log).
- Ground E22 powered from an **external 5 V 2 A supply** (TX 515 mA exceeds USB 500 mA); E15 takes PC USB 5 V; ground E22 and E15 share GND_GS only.
- Ground E22 M0/M1 strapped at bench to match payload air rate; no TP4056, cells or payload modules in this box.

## Measure before drilling or soldering

1. **Board**: actual perfboard outline (may be 138 × 100 mm nominal ±1 mm), hole pitch (2.54 mm), and hole pattern — confirm mounting-hole coordinates (8/62/116 × 10/50/90 mm) clear of real copper pads; drill Ø3.2 mm.
2. **2S holder**: footprint, cell orientation and terminal positions; confirm BMS fits on the cover and the 4 mm stand-off clears the cells.
3. **L7805 heatsink**: fin envelope 30 × 22 mm and TO-220 tab position; then verify thermals under 515 mA E22 TX (≈ 2.5 W peak) and 5 V rail sag at 6.0–6.4 V pack (≈ 2 V dropout).
4. **Module footprints and pin order**: BlackPill 2×20 (53 × 21 mm), E22 22 × 28 mm + SMA-K offset + 4 mounting holes, microSD 32 × 26 mm (verify 74LVC125A level shift), GPS 32 × 16 mm, BMI088 P1/P2 (verify SDO strap → 0x69), MS5611 22 × 22 mm, INA219 20 × 28 mm, buzzer 16 × 14 mm, KEY body.
5. **Connector positions**: USB-C overhang at BlackPill left end, DC131 lever swing, SMA-J bulkhead hole at the board edge, antenna bend radius.
6. **Wire fit**: 22–26 AWG solid or 24 AWG stranded; check the 5 V bus and bottom GND bus clear every pad row and standoff.
