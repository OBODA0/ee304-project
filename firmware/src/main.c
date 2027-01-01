#include "stm32f4xx.h"
#include "system_stm32f4xx.h"
#include "board.h"
#include "clock.h"
#include "systick.h"
#include "usart.h"
#include "led.h"
#include "i2c.h"

/* Diagnostic slots for bench testing without a serial console: read over SWD. */
volatile uint32_t g_clock_rc;
volatile uint32_t g_sysclk;
volatile uint32_t g_scan_addrs[8];
volatile uint32_t g_scan_count;
volatile uint32_t g_scan_errors;
volatile uint32_t g_scan_done;

int main(void)
{
    int clock_rc = clock_init();
    int found = 0;

    g_clock_rc = (uint32_t)clock_rc;

    (void)systick_init();
    usart1_init(115200U);

    usart1_puts("\nEE304 payload bring-up (#59)\n");
    if (clock_rc == 0) {
        usart1_puts("clock: HSE 25 MHz -> PLL -> SYSCLK 100 MHz\n");
    } else {
        usart1_puts("clock: HSE/PLL timeout, running on HSI\n");
    }

    /* Recompute SYSCLK from the RCC registers as a cross-check of the clock setup */
    SystemCoreClockUpdate();
    g_sysclk = SystemCoreClock;
    usart1_puts("sysclk from RCC registers: ");
    usart1_putu(SystemCoreClock);
    usart1_puts(" Hz\n");

    led_init();
    led_set(500U);
    i2c1_init();

    usart1_puts("i2c1 scan (100 kHz):\n");
    for (uint8_t addr = 0x08U; addr < 0x78U; addr++) {
        int rc = i2c1_probe(addr);

        if (rc == 1) {
            usart1_puts("  found 0x");
            usart1_puthex(addr);
            usart1_puts("\n");
            found++;
            if (found <= 8) {
                g_scan_addrs[found - 1] = addr;
            }
            g_scan_count++;
        } else if (rc < 0) {
            usart1_puts("  bus error at 0x");
            usart1_puthex(addr);
            usart1_puts(" - recovering\n");
            g_scan_errors++;
            i2c1_recover();
        }
    }
    g_scan_done = 1u;
    usart1_puts("devices: ");
    usart1_putu((uint32_t)found);
    usart1_puts(" (expect 0x19, 0x69, 0x77, 0x40)\n");

    uint32_t last_breath = millis();
    uint32_t last_beat = millis();
    uint16_t duty = 0U;
    int dir = 1;

    for (;;) {
        uint32_t now = millis();

        if ((uint32_t)(now - last_breath) >= 10U) {
            last_breath = now;
            if (dir > 0) {
                duty = (uint16_t)(duty + 10U);
                if (duty >= 1000U) {
                    duty = 1000U;
                    dir = -1;
                }
            } else if (duty >= 10U) {
                duty = (uint16_t)(duty - 10U);
            } else {
                duty = 0U;
                dir = 1;
            }
            led_set(duty);
        }

        if ((uint32_t)(now - last_beat) >= 1000U) {
            last_beat = now;
            usart1_puts("t=");
            usart1_putu(now);
            usart1_puts(" ms\n");
        }
    }
}
