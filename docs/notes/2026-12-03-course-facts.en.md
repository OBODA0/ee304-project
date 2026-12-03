# 2026-12-03 — course platform and deadlines

Everything below was read on 2026-12-03 from the course's own material, and each fact names its
source so a reader can check it without trusting this file. Nothing here is a decision; the open
items are at the end.

Sources live in the vault at `/mnt/vault/MAIN/02-UNI/Sem_11/EE304 Embedded Systems/` (the Canvas
announcements mirrored as notes, and the lab files published in Canvas under Files → LABs, as
announcement 04 states).

## Platform

| Fact | Value | Source |
|---|---|---|
| Board | EasyMx PRO v7 for STM32 | `Week 1 - Embedded Systems and ARM.md`, line 95 |
| MCU | STM32F107VC, Cortex-M3, 72 MHz | `LABs/LAB-1/01_Led_Blinking/PRELAB.md`, line 3 |
| Toolchain | Keil µVision 5, Arm Compiler 6 | same line |
| Flashing | ST-Link, with a test `.hex` supplied in the lab announcement | `Announcements/03 - 2026-10-09 - Labs.md` |
| Kit | hand-out announced for 2026-10-08 at EE LAB F0D09, two people per group; later announcements speak of "your kit" | `Announcements/02 - 2026-10-07 - STM Dev Kits.md`, `Announcements/07 - 2026-10-20 - Dev Kit errors and datasheets.md` |

The board's pin map is already written for us: `LABs/LAB-5/common/lib/inc/board.h` maps the EasyTFT
(ILI9341, 8-bit 8080 bus; switch SW11) to GPIOE, the resistive touch panel (SW11) to GPIOB, the
navigation switch to PD4/PB5/PD2/PA6/PC13, the piezo buzzer to TIM1_CH4 (PE14), the LM35 to ADC
channel 10 (PC0; SW14.6), the DS1820 one-wire bus to PB10, the 24C02 EEPROM to I2C1 (PB6/PB7; SW14
EEPROM), a USB-UART to USART1 (PA9/PA10; SW12.1-2) and another to USART2 remapped (PD5/PD6;
SW12.3-4), SPI3 to PC10/PC11/PC12 (SW13.1-3) with a serial-flash chip select (SW13.8) and a microSD
chip select (SW14.3-4), a VS1053 codec (SW13.1-7), a 128x64 GLCD that shares GPIOE with the TFT, and
a potentiometer on ADC channel 3 (J8/J9).

The navigation switch, the buzzer, the one-wire bus, the GLCD and the potentiometer entries name no
DIP switch, although the file's header claims every entry does — so read the entries, not the
header. 
The board manual is the other reference: `Announcements/07 - 2026-10-20 - Dev Kit errors and
datasheets.md` links it, mentions that it ships with the kit, and points at page 15 for the switch
configuration groups.

**Not verified in this note:** flash and RAM size, how many USART/SPI/I2C the part has (read the
F107 datasheet), whether a kit may leave the lab, and whether our payload electronics may be built on
the board.

## Dates

| Date | What | Source |
|---|---|---|
| 2026-12-09, 23:59 | proposal due | `Announcements/21 - 2026-12-03 - Proposal Deadline.md` |
| 2026-12-10 | midterm, during lecture hours, on computer | `Announcements/20 - 2026-12-03 - Midterm.md` |
| not in the mirrored announcements | final report, demo | — |

Lab sessions are now project work sessions: `Announcements/19 - 2026-12-01 - Lab sessions for
project.md`.

## Still open

- **Build target and route** — the lab board is known (above), but not whether the payload is built on
  it, transplanted to perfboard, or put on a custom PCB. Not decided (issue #32, comment of
  2026-12-03).
- **One extra measurement** the payload carries. Not chosen (issue #32).
- **TEKNOFEST framing** — whether it survives without the current şartname (issue #32).
