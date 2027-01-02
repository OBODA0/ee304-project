# 59 — MCU bring-up bench log

Issue: #59. Board: BlackPill V3.1 (STM32F411CEU6). Bench date: 2027-01-01.

Bring-up firmware: `firmware/` (see `firmware/README.md`). It prints a banner and an I2C1
scan on USART1 at 115200 8N1 and breathes the status LED on PB0 with TIM3 PWM.

## Wiring for this step

| Signal | BlackPill | Adapter / module | Note |
|---|---|---|---|
| SWDIO | PA13 | ST-LINK SWDIO | |
| SWCLK | PA14 | ST-LINK SWCLK | |
| NRST | NRST | ST-LINK NRST | |
| GND | GND | ST-LINK GND + USB-TTL GND | common ground |
| 5V | 5V pin | 5 V rail from the #58 power stage | do not also feed 3.3 V from ST-LINK |
| USART1 TX | PA9 | USB-TTL RXD | 115200 8N1; GPS not connected during bring-up |
| USART1 RX | PA10 | USB-TTL TXD | optional (bench output only needs TX) |
| I2C1 SCL | PB8 | BMI088 / MS5611 / INA219 SCL | module pull-ups only |
| I2C1 SDA | PB9 | BMI088 / MS5611 / INA219 SDA | module pull-ups only |

Do **not** connect ST-LINK 3.3 V while the board is powered from the 5 V rail.

## Flash

    cd firmware
    make
    make flash            # st-flash write build/firmware.bin 0x08000000

(openocd alternative: `openocd -f interface/stlink.cfg -f target/stm32f4x.cfg -c "program build/firmware.elf verify reset exit"`)

## Checks

| # | Check | Expected | Measured | Pass |
|---|---|---|---|---|
| 1 | 3.3 V rail with 5 V in | 3.30 V ± 0.15 V | | |
| 2 | Flash over SWD | `st-flash` write and verify ok | | |
| 3 | Banner on USART1 @115200 | `EE304 payload bring-up (#59)` then `clock: HSE 25 MHz -> PLL -> SYSCLK 100 MHz` | | |
| 4 | SysTick 1 s | `t=... ms` lines 1 s apart on a wall clock | | |
| 5 | LED PWM | PB0 breathes (TIM3_CH3, 1 kHz PWM) | | |
| 6 | I2C1 scan | `found 0x19`, `found 0x69`, `found 0x77`, `found 0x40`; `devices: 4` | | |
| 7 | Bus errors | no `bus error` lines during the scan | | |

If the banner says `clock: HSE/PLL timeout, running on HSI`, the 25 MHz crystal did not start —
check the crystal and HSE pins before continuing (USART output still works on the 16 MHz HSI fallback).

If the scan prints `bus error`, the firmware pulses SCL nine times and re-inits I2C1; a repeating
error means a module is holding SDA low (check its pull-ups and wiring).

## No serial adapter — read the scan over SWD

The firmware also stores the boot results in fixed RAM slots, readable with OpenOCD:

| Symbol | Address (this build) | Meaning |
|---|---|---|
| `g_scan_done` | `0x20000020` | 1 after the scan finished |
| `g_scan_errors` | `0x20000024` | bus-error count during the scan |
| `g_scan_count` | `0x20000028` | devices found |
| `g_scan_addrs` | `0x2000002c` | 8 × uint32: found addresses in scan order |
| `g_sysclk` | `0x2000004c` | SYSCLK recomputed from RCC (expect 100000000) |
| `g_clock_rc` | `0x20000050` | 0 = PLL locked |

    openocd -f interface/stlink.cfg -c "transport select hla_swd" -f target/stm32f4x.cfg \
      -c "adapter speed 1000" -c "init" -c "halt" -c "mdw 0x20000020 13" -c "resume"

The addresses belong to the current build — after any rebuild, re-read them with
`arm-none-eabi-nm build/firmware.elf | grep g_`. Reset the board (`st-flash --reset`) after changing
a module so the scan runs again.

## Simple LED / multimeter test (`make bench`)

Standalone firmware `firmware/bench/led_test.c` (16 MHz HSI, no drivers, no wiring needed):

- Onboard LED (PC13) toggles every 500 ms — proves the MCU is running.
- PA5 (free pin on the 2x20 header) repeats a 6 s cycle: 2 s 0 V → 2 s 3.3 V → 2 s 50 %
  PWM (1 kHz, TIM2_CH1). DC multimeter PA5 → GND reads 0.00 V, 3.30 V, ~1.65 V.

    make bench
    st-flash --reset write build/led_test.bin 0x08000000

## Result

(fill after the bench session: date, operator, measured values, deviations)

- 2027-01-01 — clock: HSE 25 MHz + PLL locked, SYSCLK 100 MHz (RCC register read over SWD);
  SysTick 1 ms; LED PWM (TIM3) running; flash/readback verified over SWD.
- I2C1 scan with INA219 + GY-63 MS5611 attached: found `0x40` and `0x77`, 0 bus errors.
- GY-63 read: PROM CRC ok; temperature 22.6 °C; **chip is an MS5607** (MS5611 math gives ~450 hPa,
  MS5607 math gives ~902 hPa) — firmware auto-detects by pressure plausibility.
- Stream: `python3 firmware/bench/stream_ms5611.py` (OpenOCD telnet, polls RAM over SWD at 1 Hz).
- INA219 (0x40) reads ~880 mV on `bus_mv` with VIN+/VIN− floating (no shunt in the rail yet),
  0 mA, 0 errors — confirmed alive on I2C1.
- GPS (GY-NEO7MV, USART1 9600, PA10/PA9): NMEA GGA/RMC received and parsed (547 GGA, 0 bad),
  but `fix=0, sats=0` — no satellites tracked. UBX queries added to the monitor:
  MON-VER → u-blox 7, SW 1.00 (59842), PROTVER 14.00, GNSS `GPS;SBAS;GLO;QZSS`;
  MON-HW → antenna status OK (2), antenna power on; NAV-SOL → gpsFix 0, numSV 0.
  Module and antenna supervisor OK ⇒ RF/sky-view issue, parked for an outdoor retry.
- microSD (SPI2, PB12–PB15): module wired and powered from 5 V; card slot empty at the bench,
  so CMD0 returns 0xFF (no device on the bus) — expected with no card inserted. Scan of
  SPI2/SPI1 in modes 0/3 confirms the MCU side clocks out and MISO stays high.
  Test: `python3 firmware/bench/read_sd.py` (needs a microSD card in the slot).
- User I/O (`firmware/bench/io_test.c`, `read_io.py`): LED1 PB0 PWM breathing, LED2 PB1 solid,
  KEY PA0 switch to GND debounced — press counter incremented 0 → 9 → 12 over SWD (works).
  Buzzer on PB7 wired later (delayed); firmware drives PB7 steady HIGH in the beep window.
- E22-400T30D-V2 (LoRa 1, payload): M0 PB4, M1 PB5, RXD PA2, TXD PA3, AUX PB6, VCC 5 V,
  GND — `firmware/bench/e22_test.c`, read with `python3 firmware/bench/read_e22.py` over SWD.
  AUX driven high by the module (pull-down check reads 1), AUX drops while switching to
  configuration mode, `C1 00 09` answers 12 bytes, `AT+FWCODE=?` → `FWCODE=7453-0-24`.
  Factory config: address 0x0000, netId 0, UART 9600 8N1, air rate 2.4 kbps, packet 240,
  TX power 30 dBm (level0), channel 23 → 433.125 MHz, config `000000620017030000`.
  LoRa 2 (ground station) and the air link test wait for the USB-TTL adapter and the 5 V rail.
- BMI088 not yet delivered — deferred.
- 2027-01-02 — E22 air link (`firmware/bench/e22_link.c`, `read_link.py`; 0d27409, e56e564):
  payload USART2 PA2/PA3 9600 8N1, M0 PB4 = 0, M1 PB5 = 0, sends `PING n\r\n` once a second;
  samples AUX and the INA219 every 20 ms.
  - PC -> ground -> air -> payload works: wrote `HELLO 1/2/3` at 9600 -> 27 bytes in the RX
    buffer (last line `HELLO 3`); later `HELLO5V` -> `last_rx HELLO5V`.
  - payload -> air -> ground -> PC: 0 bytes in 6-8 s listens at 9600 while the payload sent
    `PING` once a second. Payload AUX low every second; INA219: rail 4.77 V idle -> 3.86 V at
    the 540 mA TX pulse (470 uF cap fitted). With ST-LINK 5 V (battery removed): min 4.696 V,
    INA219 current 0 (current enters past the shunt).
  - PC serial echo: every write to /dev/ttyUSB0 returns on the same port ~20 ms later
    (16 B -> 16 B at 20.1 ms; 13 -> 13; 9 -> 9) with the module seated, no jumper wire.
  - Adapter header TXD<->RXD jumper loopback: 15/15 bytes (module seated or not not certain).
  - One burst of ~2975 bytes of binary junk landed in the payload RX slot (rx 27 -> 3002);
    last 62 B hex `000100000940...`, mostly 0x00. Circumstances not established.
  - Desktop review 2027-01-02 (issue #83): payload firmware clean; the echo is wire-speed
    (16 B at 9600 = 16.7 ms; an air round trip at 2.4 kbps is >= 150 ms) -> suspect a short
    between the adapter TXD and RXD nets (E15-USB-T2 socket pins 3-4, CH340X pins 8-9) or the
    ground module TXD path. Ground module config not read yet; mode jumpers (8-9 M1, 10-11 M0)
    must both be fitted for mode 0.
  - RESOLVED 2027-01-02 (tulinem, issue #83): the echo was a stray jumper cap left bridging the
    E15-USB-T2 TXD-RXD header pins. Cap removed -> socket pin 3 (RXD) to pin 4 (TXD) meters open;
    M0-GND and M1-GND jumper caps fitted (mode 0,0), power jumper on 5 V. Live check with
    e22_link.elf (openocd Verified OK, target 3.27 V) on the ground E15-USB-T2 CH340 @ 9600 8N1:
    `PING 13` .. `PING 18` received, 54 bytes in 6 s (6/6 packets, 0% loss). Both directions over
    the air now verified.
