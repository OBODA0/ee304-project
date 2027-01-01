#include "stm32f4xx.h"
#include "system_stm32f4xx.h"
#include "board.h"
#include "clock.h"
#include "systick.h"
#include "usart.h"
#include "led.h"
#include "i2c.h"
#include "ms5611.h"

/* Diagnostic slots for bench testing without a serial console: read over SWD. */
volatile uint32_t g_clock_rc;
volatile uint32_t g_sysclk;
volatile uint32_t g_scan_addrs[8];
volatile uint32_t g_scan_count;
volatile uint32_t g_scan_errors;
volatile uint32_t g_scan_done;
volatile uint32_t g_ms_status;
volatile int32_t  g_ms_press_pa;
volatile int32_t  g_ms_temp_c_x100;
volatile uint32_t g_ms_reads;
volatile uint32_t g_ms_errors;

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

    g_ms_status = (uint32_t)ms5611_init();
    usart1_puts("ms5611 init: ");
    usart1_putu(g_ms_status);
    usart1_puts("\n");

    uint32_t last_breath = millis();
    uint32_t last_beat = millis();
    uint32_t last_sensor = millis();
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

        if ((uint32_t)(now - last_sensor) >= 1000U) {
            int32_t p = 0;
            int32_t t = 0;
            int rc;

            last_sensor = now;
            rc = ms5611_read(&p, &t);
            if (rc == 0) {
                g_ms_press_pa = p;
                g_ms_temp_c_x100 = t;
                g_ms_reads++;
            } else {
                g_ms_errors++;
            }
        }
    }
}
