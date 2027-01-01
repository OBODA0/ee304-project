# Firmware — EE304 payload (STM32F411CEU6, BlackPill V3.1)

Bare-metal C on CMSIS, no HAL. Toolchain: `arm-none-eabi-gcc` + `arm-none-eabi-newlib`
(Arch: `sudo pacman -S arm-none-eabi-gcc arm-none-eabi-newlib`).

## Layout

| Path | Contents |
|---|---|
| `src/main.c` | bring-up entry (#59): clock, SysTick, USART1 banner, I2C1 scan, LED PWM |
| `src/clock.c` | 25 MHz HSE -> PLL -> 100 MHz SYSCLK; APB1 50 MHz, APB2 100 MHz |
| `src/systick.c` | 1 ms SysTick interrupt and `millis()` |
| `src/usart.c` | USART1 (PA9 TX / PA10 RX) 115200 8N1 output helpers |
| `src/led.c` | TIM3_CH3 PWM on PB0 (1 kHz) |
| `src/i2c.c` | I2C1 (PB8 SCL / PB9 SDA) 100 kHz standard mode, address probe, bus recovery |
| `inc/` | board pin map (`board.h`) and driver headers |
| `ld/stm32f411xe.ld` | 512 KB flash / 128 KB RAM linker script |
| `third_party/cmsis/` | vendored CMSIS core headers (ARM-software/CMSIS_5) and ST device headers, GCC startup and `system_stm32f4xx.c` (STMicroelectronics/cmsis_device_f4) |

The pin map in `inc/board.h` follows `hardware/wiring.md`.

## Build

    cd firmware
    make          # build/firmware.elf, .bin, .hex
    make size
    make flash    # st-flash write build/firmware.bin 0x08000000

Bench procedure for the first flash: `docs/bench/59-mcu-bringup.md`.
