# 2026-12-03 — course platform and deadlines

Everything below was read on 2026-12-03 from the course's own material, and each fact names its
source so a reader can check it without trusting this file. Nothing here is a decision; the open
items are at the end.

Sources live in the vault at `/mnt/vault/MAIN/02-UNI/Sem_11/EE304 Embedded Systems/` (the Canvas
announcements mirrored as notes, and the lab folders handed out with the kits).

## Platform

| Fact | Value | Source |
|---|---|---|
| Board | EasyMx PRO v7 for STM32 | `Week 1 - Embedded Systems and ARM.md`, line 95 |
| MCU | STM32F107VC, Cortex-M3, 72 MHz | `LABs/LAB-1/01_Led_Blinking/PRELAB.md`, line 3 |
| Toolchain | Keil µVision 5, Arm Compiler 6 | same line |
| Flashing | ST-Link, with a test `.hex` supplied in the lab announcement | `Announcements/03 - 2026-10-09 - Labs.md` |
| Kit | distributed to the course groups on 2026-10-08 at EE LAB F0D09; groups are two people | `Announcements/02 - 2026-10-07 - STM Dev Kits.md` |

The board's pin map is already written for us: `LABs/LAB-5/common/lib/inc/board.h` puts the EasyTFT
(ILI9341, 8-bit 8080 bus, switch SW11) on GPIOE, the resistive touch panel (SW11) on GPIOB, the
navigation switch on PD4/PB5/PD2/PA6/PC13, the piezo buzzer on TIM1_CH4 (PE14), the LM35 on ADC
channel 10 (PC0, switch SW14.6), the DS1820 one-wire bus on PB10, and the 24C02 EEPROM on I2C1
(PB6/PB7, switch SW14). Some entries name the DIP switch that must be ON and some do not — the
navigation switch, the buzzer and the one-wire bus entries name none — so read the entries, not the
file's header. That file is where a pin map of ours starts.

**Not verified in this note:** flash and RAM size, how many USART/SPI/I2C the part has (read the
F107 datasheet), whether a kit may leave the lab, and whether our payload electronics may be built on
the board.

## Dates

| Date | What | Source |
|---|---|---|
| 2026-12-09, 23:59 | proposal due | `Announcements/21 - 2026-12-03 - Proposal Deadline.md` |
| 2026-12-10 | midterm, during lecture hours, on computer | `Announcements/20 - 2026-12-03 - Midterm.md` |
| not announced | final report, demo | — |

Lab sessions are now project work sessions: `Announcements/19 - 2026-12-01 - Lab sessions for
project.md`. Lab time is also where a kit that misbehaves can be swapped or checked against the
switch maps in `Announcements/07 - 2026-10-20 - Dev Kit errors and datasheets.md`.

## Still open

- **Build route** — lab dev board modular, perfboard, or a custom PCB. Not decided (issue #32,
  comment of 2026-12-03).
- **One extra measurement** the payload carries. Not chosen (issue #32).
- **TEKNOFEST framing** — whether it survives without the current şartname (issue #32).
