# Payload physical assembly — perfboard build (#74)

Companion to [assembly.svg](assembly.svg) (top view, 2500 × 1640, `viewBox="0 0 2500 1640"`).
All geometry comes from the constants and module rectangles in `hardware/make_assembly.py`;
nets, refs and the power tree come from [wiring.md](wiring.md), and colour classes match
[schematic.svg](schematic.svg).

**Regenerate** from the repo root (deterministic — no timestamps, so `git diff` shows real changes only):

```bash
python3 hardware/make_assembly.py     # writes hardware/assembly.svg; exits non-zero if the layout self-check fails
```

Before writing the SVG the script asserts that no two module boxes/appendages overlap (32 boxes, including the INA219 screw terminals and SMA-J bulkhead), every box is inside the board outline, every mounting hole clears every box by ≥ 2.1 mm, every non-stub GND wire segment connects to the star point at (96, 112), no wire segment passes through an INA219 terminal body, and no harness-schedule line overflows its column. Any failure exits non-zero without writing the SVG. Do not hand-edit the SVG.

## Board and grid

| Item | Value |
|---|---|
| Perfboard (assumed) | **180 × 120 mm** single-sided phenolic/FR-4 — enlarged from the nominal 138 × 100 mm to fit the modules without overlap; 2.54 mm pitch |
| Drawing scale | 6 px/mm; board 1080 × 720 px at (80, 260) px; grid step 15.24 px |
| Usable grid | ⌊180/2.54⌋ × ⌊120/2.54⌋ = 70 × 47 holes |
| Mounting holes (7, mm) | (75, 10) (140, 16) (48, 68) (88, 68) (88, 104) (166, 112) (170, 104) — M3 standoff rings (drawn Ø 3.67 mm outer / 2.07 mm hole) |
| Zones | A 2S pack + BMS + DC131 (left) · B MCU + microSD + GPS + E22 (top) · C sensors + 5 V + user I/O (right/bottom) |

## Module placement map (mm, top-left of body)

| Ref | Module | Size (mm) | Origin (x, y) | Pads / notes |
|---|---|---|---|---|
| J3 | microSD module + card | 32 × 24 | (4, 4) | bottom edge y = 28: VCC 17, CS 20, SCK 23, MISO 26, MOSI 29, GND 32; card taped in; verify 74LVC125A |
| J4 | GY-NEO7MV GPS (USART1, 9600) | 32 × 14 | (40, 4) | bottom edge y = 18: VCC 44, GND 49, TXD 54, RXD 59, PPS 64 (PPS → PA1, #80) |
| J8 | ST-LINK V2 SWD header — 3-pin (#80) | 18 × 10 | (42, 40) | bottom edge y = 50: SWDIO 44, SWCLK 49, GND 54 — no NRST, no 3.3 V VAPP |
| J14 | DC131 DPST arm switch | 36 × 14 | (4, 34) | bottom edge y = 48: OUT− 10, IN− 18, IN+ 26, OUT+ 34 (IN−/IN+ aligned to BMS P−/P+) |
| J13 | 2S BMS (5–10 A, OV/UV/short) | 36 × 18 | (4, 52) | top edge y = 52: P− 18, P+ 26; bottom edge y = 70: B− 10, B1 18, B+ 26 |
| J12 | 2S 18650 holder (2× SERTEC 1500 mAh 20 C) | 78 × 40 | (4, 74) | horizontal cells; top edge y = 74 pads B− 10, B1 18, B+ 26 |
| J1 | BlackPill V3.1 STM32F411CEU6, 2×20 @ 2.54 mm | 21 × 53 | (78, 4) | vertical headers along left/right edges, y = 7 + i·2.54 mm; USB-C at top |
| J2 | E22-400T30D-V2 (433 MHz, 30 dBm) | 22 × 28 | (104, 4) | left edge x = 104: M0 10, M1 12.54, RXD 15.08, TXD 17.62, AUX 20.16, VCC 22.7, GND 25.24; SMA-K at right edge (126, 20) |
| J5 | BMI088 Shuttle 3.0 (0x19 accel / 0x69 gyro) | 24 × 26 | (131, 30) | P2 (1×9) left edge x = 131, y = 32 + i·2.54; P1 (1×7) right edge x = 155, y = 34 + i·2.54 |
| J6 | MS5611 GY-63 (0x77) | 22 × 22 | (156, 4) | bottom edge y = 26: VCC 159, GND 162, SCL 165, SDA 168, CSB 171, SDO 174 (NC), PS 177 |
| J7 | INA219 (0x40, 5 V shunt) | 20 × 28 | (131, 66) | header top edge y = 66: VCC 134, GND 137, SCL 140, SDA 143, A0 146, A1 149; screw-terminal bodies at (129.4, 87.4, 1.5×2.2) VIN+ and (129.4, 90.8, 1.5×2.2) VIN−, overhanging 1.6 mm left of the INA219 body (to x = 129.4) |
| J15 | L7805 TO-220 + heatsink | 30 × 22 | (98, 64) | TO-220 inside; pins bottom edge y = 86: IN 105, GND 108, OUT 112 |
| — | C1 0.33 µF (IN) | 4 × 4 | (99, 89) | below L7805; connected IN pin → C1 top, C1 bottom → GND |
| — | C2 100 µF (OUT) | 4 × 4 | (110, 89) | below L7805; OUT pin → C2 top, C2 bottom → GND |
| — | C3 0.1 µF (OUT) | 3 × 3 | (117, 89) | beside C2; OUT pin → C3 top, C3 bottom → GND |
| — | C4 470 µF / C5 100 nF (E22 VCC) | 4 × 4 each | (108, 36.5) / (114, 36.5) | below E22; top leads to 5 V rail y = 35.5, bottom to GND rail y = 41.5 |
| — | C6 100 µF / C7 100 nF (microSD VCC) | 3.5 × 3.5 each | (5, 29) / (10, 29) | below microSD; top to 5 V rail y = 28.8, bottom to GND y = 33.2 |
| — | C8 100 µF / C9 100 nF (GPS VCC) | 3.5 × 3.5 each | (45, 19) / (50, 19) | below GPS; top to 5 V rail y = 18.8, bottom to GND y = 23.2 |
| — | C10 100 nF (PA4 node) | 3 × 3 | (132, 110) | top wired to PA4 divider node (126.5, 105.5); bottom to GND bus |
| J9 | D1 status LED1 (PB0) | Ø 3.3 | centre (158, 82) | ~4.5 mA; cathode → GND tag, anode ← 330 Ω |
| — | R330 330 Ω | 5 × 2 | (162, 84) | PB0 tag → R330 right end → R330 left → D1 LED |
| J10 | D2 status LED2 (PB1, #80) | Ø 3.3 | centre (161, 94) | ~4.5 mA; cathode → GND tag, anode ← 330 Ω |
| — | R330_2 330 Ω | 5 × 2 | (165, 95) | PB1 tag → R330_2 right end → R330_2 left → D2 LED |
| J11 | Active buzzer module | 16 × 14 | (136, 98) | top edge y = 98: VCC 139, I/O 143, GND 147; VCC → 3V3, I/O ← PB7 (PB7 label inside body) |
| — | R1 20 kΩ / R2 10 kΩ (PA4 divider) | 3 × 8 each | (125, 96) / (125, 107) | R1 top from switched 2S; node (126.5, 105.5); R2 bottom → GND |
| — | SMA-J bulkhead | 4 × 3.6 | (176, 0) top edge | coax from E22 SMA-K via x = 128 and top margin y = 2.5; 433 MHz whip off-board |

**Not on the board / not in the build:** separation servo (deferred to #67; no servo wiring, power or
header — **PA5 free**), TP4056 ×3 (offline only), the KEY button (#80: the onboard BlackPill button on
PA0 is used, so no KEY part and no PA0 net on the perfboard). The ground station is a separate side
box.

## Wire colour classes

| Colour | Net class |
|---|---|
| Red `#dc2626` | 2S positive: holder B1/B+, BMS B1/B+/P+, DC131 IN+ and switched OUT+, R1 top |
| Orange `#ea580c` | 5 V rail (L7805 OUT → C2/C3 → INA219 VIN+ → VIN− → 5 V bus → BlackPill 5V, E22 VCC + C4/C5, microSD VCC + C6/C7, GPS VCC + C8/C9) |
| Grey `#64748b` (negative returns) | 2S negative returns before the switch: holder B−, BMS B−/P−, DC131 IN− (separate from star GND; the switch breaks both poles) |
| Blue `#1d4ed8` | 3.3 V rail (BlackPill 3V3 → BMI088 VDD/VDDIO/SDO + CS/GPIO5 I2C-mode straps, MS5611 VCC/PS, INA219 VCC, buzzer VCC) |
| Grey `#64748b` (star GND) | DC131 OUT− and all module GND/returns — star at L7805 GND / BMS P− (96, 112); bottom bus y = 116.5; left spine x = 2.5; GND lane y = 58.8 tied to spine x = 96 at y = 58.8→87.2 |
| Purple `#7c3aed` | I2C1 (PB8 SCL / PB9 SDA → BMI088 P2 SCK/SDI, MS5611, INA219) on lanes y = 57.3 / 58.0 |
| Teal `#0e7490` | SPI2 (PB12–PB15 → microSD CS/SCK/MISO/MOSI) on lanes y = 30.2–32.6 and verticals x = 70.0–72.4 |
| Green `#059669` | USART1 GPS (PA9 TX → GPS RXD, GPS TXD → PA10 RX) |
| Olive `#4d7c0f` | USART2 E22 (PA2 TX → E22 RXD, E22 TXD → PA3 RX) |
| Slate `#334155` | GPIO / control / SWD: E22 M0/M1/AUX (PB4/PB5/PB6), PB0 LED1, PB1 LED2, PB7 buzzer, PA4 divider, GPS PPS → PA1, IMU INT1/INT2 stubs (PA8/PB3), SWD (PA13/PA14, 3-pin J8, no NRST) |
| Pink `#db2777` | RF 433 MHz (E22 SMA-K → bulkhead → antenna; ground-station coax) |
| Amber dashed `#b45309` | Offline / NC: TP4056 ×3 offline block in the notes (not wired) — the J8 3V3 VAPP stub and the GPS `PPS NC` label are gone in #80 (PPS is now wired to PA1) |

Crossings use the halo rule: the run drawn on top carries a board-coloured halo so a crossing reads as a hop.
Payload wiring nets are either drawn as routes or listed in harness schedule **H1–H13** below the board.
This includes `BMI088_CS/GPIO5` (CS + GPIO5 pads tied to the 3V3 lane via x = 127.6, listed in H5);
control/user-I/O nets (H10) are short labelled stubs (PB0, PB1, PB7 tags) and the BMI088 interrupts
(H13) are labelled stubs at both ends (INT1/INT2 tags), with the schedule naming both ends. `GPS_PPS`
is drawn as a route from the GPS PPS pad (64, 18) to PA1 (H7). PA0 has **no net**: the KEY button is
onboard the BlackPill (#80). TP4056 ×3 is drawn only as the dashed offline block in the notes.
`SD_CARD` is the microSD card slot drawn inside the J3 body (no wire), not an H-row net. The
ground-station nets `RF_433_GND`, `EXT_5V_2A`, `GND_GS`, `GS_UART_TX`, `GS_UART_RX`, `GS_USB` and `GS_AIR`
are drawn in the separate side box at right, not in H1–H13.

## Routing and bundling

- **2S power chain:** holder top pads → BMS bottom pads (straight 4 mm); BMS P−/P+ → DC131 IN−/IN+ (straight 4 mm; B−/P−/IN− are the pre-switch negative returns, not star GND). DC131 OUT+ (pad x = 34) exits down to y = 50.2, runs right to x = 42 and down/right at y = 72 to x = 84, then to y = 95.5 and the R1 top (126.5, 96) while tapping L7805 IN at (84, 88). DC131 OUT− (pad x = 10) runs left at y = 48 to the left GND spine at (2.5, 48).
- **5 V:** L7805 OUT → C2/C3 → y = 86.6 → (130.15, 86.6) → down into the top of the INA219 VIN+ terminal at (130.15, 87.4); VIN− exits the left edge of its terminal at (129.4, 91.9) → x = 129.05 (clear of the terminal bodies x = 129.4–130.9 and the heatsink x ≤ 128) → bus lane y = 61.5 (x = 103.3–129.05) → BlackPill 5V (right pin i19, x = 103.3) and E22 VCC (x = 122 → y = 35.5 → C4/C5). The BlackPill left 5V pin (i0) feeds the top rail y = 1.4 across to x = 1.2 and down the left margin to y = 28.8, feeding C6/C7 and microSD VCC; a branch at x = 37.3 drops to y = 18.8 for GPS VCC and C8/C9.
- **3.3 V:** BlackPill 3V3 (right pin i18, y = 52.72) → x = 102.5 → lane y = 60 (x = 102.5–177) → BMI088 VDD/VDDIO and its CS/GPIO5 straps (pads x = 131 tied at x = 127.6), MS5611 VCC/PS, INA219 VCC, buzzer VCC (via x = 153 and y = 95.7).
- **GND:** single star at (96, 112). Bottom bus y = 116.5 from x = 2.5 to x = 170; left spine x = 2.5 up to top lane y = 2.6 (feeds microSD/GPS/C6–C9 ground rails at x = 38.9); GND lane y = 58.8 from x = 54 (J8 GND) to x = 171 (MS GND/CSB) connects spine x = 96 via the vertical (96, 58.8)→(96, 87.2), BlackPill GND, E22 GND (via x = 123), BMI088, INA219 GND/A0/A1. The generator checks that every non-stub GND segment reaches the star.
- **I2C1:** PB8/PB9 exit right to x = 100.3 / 101.0 and run on lanes y = 57.3 / 58.0 with junction dots at BMI088 (x = 128.4/129.2), INA219 (x = 140/143) and MS5611 (x = 165/168).
- **SPI2:** PB12–PB15 (left pins i8–i11) → x = 70.0–72.4 verticals → lanes y = 30.2–32.6 → microSD pads CS/SCK/MISO/MOSI.
- **USART/E22:** PA9/PA10 left pins route via x = 73.2/74.0 to GPS RXD/TXD; PA2/PA3/PB4/PB5/PB6 right pins route in the x = 100.6–103.6 corridor to E22 RXD/TXD/M0/M1/AUX.
- **GPS PPS (#80):** GPS PPS pad (64, 18) drops to y = 19.7 and runs right to PA1 (left pin i5); it stays above the PA9/PA10 verticals (x = 73.2/74.0) and the SWD verticals (x = 76.0/76.8).
- **SWD (#80):** J8 is a 3-pin header — PA13 SWDIO → pad (44, 50), PA14 SWCLK → pad (49, 50), GND → pad (54, 50) → down x = 54 to the GND lane y = 58.8. No NRST wire and no 3V3 VAPP stub.
- **IMU interrupts (#80):** BMI088 P1 pads GPIO2/INT1 (155, 46.7) and GPIO3/INT2 (155, 49.24) end in short labelled stubs (INT1/INT2 tags at x = 160.6); PA8 (right pin i16, y = 47.64) and PB3 (right pin i13, y = 40.02) carry the matching INT1/INT2 stubs at x = 102.9. Not routed as wires — the band between BMI088 and the I2C/3V3 lanes is full.
- **PA4 divider:** DC131 OUT+ (switched 2S) is already at R1 top y = 95.5; R1 bottom joins R2 top at node (126.5, 105.5); PA4 (right pin i14, y = 42.56) routes x = 105.5 → y = 63 → x = 94.5 → y = 94.4 → x = 123.5 → node; C10 top connects to the node at y = 105.5 and C10/R2 bottoms return to the GND bus.
- **Bundling:** twist each power pair (2S, 5 V, GND); keep I2C/SPI/UART flat or as twisted triplets clear of the L7805 heatsink and the RF coax. RF coax is a short direct pigtail from E22 SMA-K along x = 128 / y = 2.5 to the top-edge SMA-J bulkhead; never bundle it with power or switching wires.
- **Decoupling at the pins:** C1/C2/C3 at L7805; C4/C5 at E22 VCC; C6 (x = 6.75) and C7 (x = 11.75) share the continuous GND rail y = 33.2; C8/C9 at GPS; C10 across R2 at PA4.

## Clearance / conflict checks

- Generator self-check (runs before writing the SVG): 32 boxes (including INA219 VIN+/VIN− terminal bodies and the SMA-J bulkhead), 0 overlaps, all inside 180 × 120 mm, 7 holes clear by ≥ 2.1 mm, all non-stub GND segments connected to the star at (96, 112), no wire segment inside an INA219 terminal body, and no schedule line wider than its column. Any violation exits non-zero without writing the SVG.
- 2S holder is the largest body (4–82, 74–114); DC131 (4–40, 34–48), BMS (4–40, 52–70) and microSD/GPS/J8 sit above it with ≥ 2 mm gaps.
- L7805 heatsink (98–128, 64–86) clears BMS (x ≤ 40), holder (x ≤ 82) and the INA219 body (x = 131) by 3 mm; the INA219 screw-terminal bodies overhang to x = 129.4, still leaving 1.4 mm to the heatsink right edge (included in the 31-box self-check). TO-220 body and pins stay inside the heatsink/board outline. C1–C3 are below the heatsink (y ≥ 89).
- BlackPill (78–99, 4–57) and E22 (104–126, 4–32) are separated by 5 mm; MS5611 (156–178, 4–26) clears BMI088 (131–155, 30–56) and the right margin.
- BMI088 P2/P1, MS5611, INA219, buzzer, D1/R330, D2/R330_2, divider and C10 all have distinct boxes; the onboard KEY button sits inside the BlackPill body, so it has no box of its own; no connector/pad overhangs the board edge (SMA-J bulkhead and antenna sit on/off the top edge by design).
- E22 SMA-K coax runs in the top margin (y = 2.5) to the SMA-J bulkhead at (176, 0), which is 4 × 3.6 mm and clears the MS5611 top edge by 0.4 mm (included in the self-check); antenna whip is off-board, clear of metal. Keep the antenna away from the 2S pack and ≥ 1 m from the ground-station antenna.
- Module pin order is illustrative (pin counts follow wiring.md); verify silkscreen before soldering.

## Grounding / TP4056 offline note

- **Single star ground** at the L7805 GND pin / BMS P− junction; every module GND returns there via the GND lane, spine and bottom bus. No ground loops through the MCU bay.
- **TP4056 ×3 are offline only**: bench cell chargers (5 V USB in, one cell each, unattended on a non-flammable surface). No TP4056 input, output or ground is wired to the 2S pack, BMS, DC131, L7805 or the board ground.
- **PA5 is free** — no servo header, no servo power, no servo wiring in this build.

## Ground station (separate side box — not on the payload perfboard)

Drawn at right (x ≥ 1328 px) as a separate assembly that shares **no ground wire** with the payload; the link is RF only.

- Ground antenna (3 dBi, 433 MHz omni) → second E22-400T30D-V2 (same channel, 9.6 kbps) → E15-USB-T2 → PC (USB serial 115200, 5 Hz view, CSV log).
- Ground E22 powered from an **external 5 V 2 A supply** (TX 515 mA exceeds USB 500 mA); E15 takes PC USB 5 V; ground E22 and E15 share GND_GS only.
- Ground E22 M0/M1 strapped at bench to match payload air rate; no TP4056, cells or payload modules in this box.

## Measure before drilling or soldering

1. **Board**: actual perfboard outline (the 180 × 120 mm size is assumed/illustrative), 2.54 mm hole pitch, and real copper pad positions — confirm the 7 mounting-hole coordinates (75,10) (140,16) (48,68) (88,68) (88,104) (166,112) (170,104) clear real pads; drill Ø3.2 mm for M3.
2. **2S holder, BMS and DC131**: holder footprint (drawn 78 × 40 mm with horizontal cells), cell orientation, terminal positions; DC131 body/lever clearance; BMS mounting and pad positions.
3. **L7805 heatsink and TO-220**: fin envelope 30 × 22 mm, tab/pin positions; then verify thermals under 515 mA E22 TX (≈ 2.5 W peak) and 5 V rail sag at 6.0–6.4 V pack (≈ 2 V dropout).
4. **Module footprints and pin order**: BlackPill 2×20 (drawn 21 × 53 mm vertical), E22 22 × 28 mm + SMA-K offset + mounting holes, microSD 32 × 24 mm (verify 74LVC125A level shifting), GPS 32 × 14 mm, BMI088 P1/P2 (verify SDO strap → 0x69, CS/GPIO5 straps), MS5611 22 × 22 mm, INA219 20 × 28 mm, buzzer 16 × 14 mm; the KEY button is the onboard BlackPill button — no separate body to place.
5. **Connector positions**: BlackPill USB-C overhang at the top edge, DC131 lever swing, SMA-J bulkhead hole at the top edge (176, 0), antenna bend radius.
6. **Wire fit**: 22–26 AWG solid or 24 AWG stranded; confirm the x = 72–78 mm and x = 100–104 mm corridors and the y = 57.3–61.5 mm bus lanes clear every real pad row.
