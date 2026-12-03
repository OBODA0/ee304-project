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

The board's pin map is already written for us: `LABs/LAB-5/common/lib/inc/board.h` maps the
EasyTFT (ILI9341, 8-bit 8080 bus) to GPIOE, the resistive touch panel to GPIOB, the navigation switch
to PD4/PB5/PD2/PA6/PC13, the piezo buzzer to TIM1_CH4 (PE14), the LM35 to ADC channel 10 (PC0), the
DS1820 one-wire bus to PB10, the 24C02 EEPROM to I2C1 (PB6/PB7), a USB-UART to USART1 (PA9/PA10) and
another to USART2 remapped (PD5/PD6), SPI3 to PC10/PC11/PC12 with a serial-flash and a microSD chip
select, a VS1053 codec, a 128x64 GLCD that shares GPIOE with the TFT, and a potentiometer on ADC
channel 3 (J8/J9).

Most entries name the DIP switch that must be ON (SW11 for the TFT and touch, SW12 for the two
USB-UARTs, SW13 for SPI3, its serial-flash chip select and the codec, SW14 for the EEPROM and the
microSD chip select). The navigation switch, the buzzer, the one-wire bus, the GLCD and the potentiometer
entries name none, although the file's header claims every entry does — so read the entries, not the
header. That file is where a pin map of ours starts.

The board manual is the other reference: `Announcements/07 - 2026-10-20 - Dev Kit errors and
datasheets.md` links it and points at page 15 for the switch configuration groups.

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
