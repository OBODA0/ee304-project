# 2026-12-03 — course platform and deadlines

Everything below was read on 2026-12-03 from the course's own material, and each fact names its
source so a reader can check it without trusting this file. Nothing here is a decision; the open
items are at the end.

Sources live in the vault at `/mnt/vault/MAIN/02-UNI/Sem_11/EE304 Embedded Systems/` (the Canvas
announcements mirrored as notes, and the lab folders handed out with the kits).

## Platform

| Fact | Value | Source |
|---|---|---|
| Board | EasyMx PRO v7 for STM32 (MikroElektronika) | `Week 1 - Embedded Systems and ARM.md`, line 95 |
| MCU | STM32F107VC, Cortex-M3, 72 MHz | `LABs/LAB-1/01_Led_Blinking/PRELAB.md`, line 3 |
| Toolchain | Keil µVision 5, Arm Compiler 6 | same line |
| Flashing | ST-Link, from a supplied `.hex` | `Announcements/03 - 2026-10-09 - Labs.md` |
| Kit | one per 2-person group, handed out 2026-10-08 at EE LAB F0D09 | `Announcements/02 - 2026-10-07 - STM Dev Kits.md` |

The board's pin map is already written for us: `LABs/LAB-5/common/lib/inc/board.h` puts the EasyTFT
(ILI9341, 8-bit 8080 bus) on GPIOE, the resistive touch panel on GPIOB, the navigation switch on
PD4/PB5/PD2/PA6/PC13, the piezo buzzer on TIM1_CH4 (PE14), the LM35 on ADC channel 10 (PC0), the
DS1820 one-wire bus on PB10, and the 24C02 EEPROM on I2C1 — every entry naming the DIP switch that
must be ON. That file is where a pin map of ours starts, and it saves a week of reverse engineering.

**Not verified in this note:** flash and RAM size, how many USART/SPI/I2C the part has (read the
F107 datasheet), whether a kit may leave the lab, and whether the payload may be built on it.

## Dates

| Date | What | Source |
|---|---|---|
| 2026-12-09, 23:59 | proposal due | `Announcements/21 - 2026-12-03 - Proposal Deadline.md` |
| 2026-12-10 | midterm, on computer | `Announcements/20 - 2026-12-03 - Midterm.md` |
| not announced | final report, demo | — |

Lab sessions are now project work sessions: `Announcements/19 - 2026-12-01 - Lab sessions for
project.md`.

## Still open

- **Build route** — lab dev board modular, perfboard, or a custom PCB. Not decided (issue #32,
  comment of 2026-12-03).
- **One extra measurement** the payload carries. Not chosen (issue #32).
- **TEKNOFEST framing** — whether it survives without the current şartname (issue #32).
