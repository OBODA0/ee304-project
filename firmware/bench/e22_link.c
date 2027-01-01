/* E22 LoRa air-link bench test — payload side (#61 / #59 bench).
 *
 * USART2 (PA2 TX, PA3 RX) at 9600 to the E22-400T30D-V2; M0 PB4 = 0,
 * M1 PB5 = 0 -> transmission (transparent) mode. Once a second it sends
 * "PING <n>\r\n" and it counts everything received from the air.
 *
 * Slots for bench/read_link.py over SWD:
 *   g_link_tx, g_link_rx, g_link_rxlen, g_link_rxbuf[64], g_link_lasttx[32],
 *   g_link_aux_high, g_link_ticks
 *
 * Build:  make linkbench
 * Flash:  st-flash --reset write build/e22_link.bin 0x08000000
 */
#include "stm32f4xx.h"
#include "board.h"
#include "clock.h"
#include "systick.h"
#include "i2c.h"
#include "ina219.h"

volatile uint32_t g_link_tx;
volatile uint32_t g_link_rx;
volatile uint32_t g_link_rxlen;
volatile char     g_link_rxbuf[64];
volatile char     g_link_lasttx[32];
volatile uint32_t g_link_aux_high;
volatile uint32_t g_link_aux_low;
volatile uint32_t g_link_ticks;
volatile int32_t  g_link_ina_mv;
volatile int32_t  g_link_ina_ma;
volatile int32_t  g_link_ina_mv_min;
volatile int32_t  g_link_ina_ma_max;
volatile uint32_t g_link_ina_reads;

static int32_t w_mv_min;
static int32_t w_ma_max;

static void usart2_init(uint32_t baud)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;

    GPIOA->MODER = (GPIOA->MODER & ~((3U << (2U * 2U)) | (3U << (3U * 2U))))
                 | (2U << (2U * 2U)) | (2U << (3U * 2U));
    GPIOA->OSPEEDR |= (3U << (2U * 2U)) | (3U << (3U * 2U));
    GPIOA->AFR[0] = (GPIOA->AFR[0] & ~((0xFU << (2U * 4U)) | (0xFU << (3U * 4U))))
                  | (7U << (2U * 4U)) | (7U << (3U * 4U));

    USART2->CR1 = 0U;
    USART2->CR2 = 0U;
    USART2->CR3 = 0U;
    USART2->BRR = (APB1_HZ + baud / 2U) / baud;
    USART2->CR1 = USART_CR1_UE | USART_CR1_TE | USART_CR1_RE;
}

static void usart2_putc(uint8_t b)
{
    while ((USART2->SR & USART_SR_TXE) == 0U) {
    }
    USART2->DR = (uint32_t)b;
}

static void send_line(uint32_t n)
{
    int i = 0;
    const char *pm = "PING ";

    while (pm[i] != '\0') {
        usart2_putc((uint8_t)pm[i]);
        i++;
    }
    char num[12];
    int j = 0;
    uint32_t v = n;
    if (v == 0U) {
        num[j++] = '0';
    }
    while (v > 0U && j < 11) {
        num[j++] = (char)('0' + (v % 10U));
        v /= 10U;
    }
    while (j > 0) {
        usart2_putc((uint8_t)num[--j]);
    }
    usart2_putc('\r');
    usart2_putc('\n');

    int k = 0;
    int m = 0;
    while (pm[m] != '\0' && k < 31) {
        g_link_lasttx[k++] = pm[m++];
    }
    for (int q = 0; q < j && k < 31; q++) {
        g_link_lasttx[k++] = num[j - 1 - q];
    }
    g_link_lasttx[k] = '\0';
}

int main(void)
{
    (void)clock_init();
    (void)systick_init();
    i2c1_init();
    (void)ina219_init();
    w_mv_min = 99999;
    w_ma_max = -1;

    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN | RCC_AHB1ENR_GPIOCEN;
    /* M0 = PB4, M1 = PB5: outputs, low (transmission mode) */
    GPIOB->MODER = (GPIOB->MODER & ~((3U << (4U * 2U)) | (3U << (5U * 2U))))
                 | (1U << (4U * 2U)) | (1U << (5U * 2U));
    GPIOB->BSRR = (1U << (4U + 16U)) | (1U << (5U + 16U));
    /* AUX = PB6 input pull-up */
    GPIOB->MODER &= ~(3U << (6U * 2U));
    GPIOB->PUPDR = (GPIOB->PUPDR & ~(3U << (6U * 2U))) | (1U << (6U * 2U));
    /* PC13 onboard LED */
    GPIOC->MODER = (GPIOC->MODER & ~(3U << (13U * 2U))) | (1U << (13U * 2U));

    usart2_init(9600U);

    uint32_t last_tx = millis();
    uint32_t last_blink = millis();
    uint32_t last_ina = millis();
    uint32_t n = 0U;
    uint32_t on = 0U;
    uint8_t rxpos = 0U;

    for (;;) {
        uint32_t now = millis();

        /* drain RX */
        while ((USART2->SR & USART_SR_RXNE) != 0U) {
            uint8_t c = (uint8_t)(USART2->DR & 0xFFU);
            g_link_rx++;
            if (c == '\n') {
                g_link_rxbuf[rxpos] = '\0';
                g_link_rxlen = rxpos;
                rxpos = 0U;
            } else if (c != '\r') {
                if (rxpos < 62U) {
                    g_link_rxbuf[rxpos++] = (char)c;
                }
            }
        }

        g_link_aux_high = (GPIOB->IDR & (1U << 6U)) ? 1U : 0U;
        if (!g_link_aux_high) {
            g_link_aux_low++;
        }

        if ((uint32_t)(now - last_ina) >= 20U) {
            int32_t mv = 0;
            int32_t ma = 0;
            last_ina = now;
            if (ina219_read(&mv, &ma) == 0) {
                g_link_ina_mv = mv;
                g_link_ina_ma = ma;
                if (mv < w_mv_min) { w_mv_min = mv; }
                if (ma > w_ma_max) { w_ma_max = ma; }
                g_link_ina_reads++;
            }
        }

        if ((uint32_t)(now - last_tx) >= 1000U) {
            last_tx = now;
            g_link_ina_mv_min = w_mv_min;
            g_link_ina_ma_max = w_ma_max;
            w_mv_min = 99999;
            w_ma_max = -1;
            n++;
            send_line(n);
            g_link_tx++;
        }

        if ((uint32_t)(now - last_blink) >= 500U) {
            last_blink = now;
            on = !on;
            GPIOC->BSRR = on ? (1U << 13U) : (1U << (13U + 16U));
            g_link_ticks++;
        }
    }
}
