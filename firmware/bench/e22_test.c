/* E22-400T30D-V2 LoRa bench test (#59 bench / #61).
 *
 * Wiring: M0 PB4, M1 PB5, RXD PA2 (USART2 TX), TXD PA3 (USART2 RX), AUX PB6,
 *         VCC 5 V rail (C4 470 uF + C5 100 nF), GND. 3.3 V UART only.
 *         Antenna MUST be on the SMA connector before any transmission.
 *
 * The test enters configuration mode (M0=0, M1=1), reads the 9 config
 * registers (C1 00 09) and the firmware version (AT+FWCODE=?), then returns
 * to transmission mode (M0=0, M1=0).  Results are in RAM slots for
 * bench/read_e22.py.
 *
 * PB4 is NJTRST after reset -> SWJ is switched to SWD-only first.
 *
 * Build:  make e22bench
 * Flash:  st-flash --reset write build/e22_test.bin 0x08000000
 */
#include "stm32f4xx.h"
#include "board.h"
#include "clock.h"
#include "systick.h"

volatile uint32_t g_e22_stage;
volatile uint32_t g_e22_aux_idle;     /* 1 if AUX read high */
volatile uint32_t g_e22_aux_seen_low; /* 1 if AUX ever dropped during a mode change */
volatile uint32_t g_e22_aux_pd;        /* AUX with pull-down: 1 = driven high */
volatile uint32_t g_e22_aux_s0;        /* AUX samples after M1=1 */
volatile uint32_t g_e22_aux_s1;
volatile uint32_t g_e22_cfglen;       /* bytes received for C1 00 09 reply */
volatile uint8_t  g_e22_cfgraw[16];
volatile uint8_t  g_e22_cfg[9];
volatile uint32_t g_e22_cfg_ok;
volatile uint32_t g_e22_fwlen;
volatile char     g_e22_fw[48];
volatile uint32_t g_e22_ticks;

#define E22_M0_PIN 4U
#define E22_M1_PIN 5U
#define E22_AUX_PIN 6U

static void delay_ms(uint32_t ms)
{
    uint32_t t = millis();

    while ((uint32_t)(millis() - t) < ms) {
    }
}

static void set_mode(uint32_t m0, uint32_t m1)
{
    GPIOB->BSRR = m0 ? (1U << E22_M0_PIN) : (1U << (E22_M0_PIN + 16U));
    GPIOB->BSRR = m1 ? (1U << E22_M1_PIN) : (1U << (E22_M1_PIN + 16U));
}

static int aux_high(void)
{
    return (GPIOB->IDR & (1U << E22_AUX_PIN)) != 0U;
}

static int wait_aux_high(uint32_t timeout_ms)
{
    uint32_t t = millis();

    while ((uint32_t)(millis() - t) < timeout_ms) {
        if (aux_high()) {
            return 1;
        }
    }
    return 0;
}

static void usart2_init(uint32_t baud)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;

    /* PA2 = TX, PA3 = RX, AF7 */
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

static void usart2_flush(void)
{
    while ((USART2->SR & USART_SR_RXNE) != 0U) {
        (void)USART2->DR;
    }
}

/* read up to max bytes, timeout per byte */
static uint32_t usart2_read(uint8_t *buf, uint32_t max, uint32_t timeout_ms)
{
    uint32_t n = 0U;
    uint32_t t;

    while (n < max) {
        t = millis();
        while ((USART2->SR & USART_SR_RXNE) == 0U) {
            if ((uint32_t)(millis() - t) >= timeout_ms) {
                return n;
            }
        }
        buf[n++] = (uint8_t)(USART2->DR & 0xFFU);
    }
    return n;
}

int main(void)
{
    (void)clock_init();
    (void)systick_init();

    /* STM32F4 has no AFIO/SWJ_CFG: PB4 (NJTRST) is freed simply by setting its
     * MODER to GPIO below; SWD on PA13/PA14 stays active. */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;
    /* PB4 M0, PB5 M1 outputs, idle low */
    GPIOB->MODER = (GPIOB->MODER
                    & ~((3U << (E22_M0_PIN * 2U)) | (3U << (E22_M1_PIN * 2U))))
                 | (1U << (E22_M0_PIN * 2U)) | (1U << (E22_M1_PIN * 2U));
    GPIOB->OTYPER &= ~((1U << E22_M0_PIN) | (1U << E22_M1_PIN));
    /* PB6 AUX input, pull-up */
    GPIOB->MODER &= ~(3U << (E22_AUX_PIN * 2U));
    GPIOB->PUPDR = (GPIOB->PUPDR & ~(3U << (E22_AUX_PIN * 2U))) | (1U << (E22_AUX_PIN * 2U));

    usart2_init(9600U);
    set_mode(0U, 0U);            /* transmission mode */
    delay_ms(100U);
    g_e22_aux_idle = aux_high() ? 1U : 0U;

    /* AUX line-drive check: pull PB6 down. A powered module drives AUX
     * push-pull (reads 1); a disconnected/floating pin reads 0. */
    GPIOB->PUPDR = (GPIOB->PUPDR & ~(3U << (E22_AUX_PIN * 2U))) | (2U << (E22_AUX_PIN * 2U));
    delay_ms(2U);
    g_e22_aux_pd = aux_high() ? 1U : 0U;
    GPIOB->PUPDR = (GPIOB->PUPDR & ~(3U << (E22_AUX_PIN * 2U))) | (1U << (E22_AUX_PIN * 2U));

    /* ---------- configuration mode ---------- */
    g_e22_stage = 1U;
    set_mode(0U, 1U);            /* M1 = 1, M0 = 0 -> configuration, 9600 8N1 */
    delay_ms(1U);
    g_e22_aux_s0 = aux_high() ? 1U : 0U;
    delay_ms(5U);
    g_e22_aux_s1 = aux_high() ? 1U : 0U;
    delay_ms(25U);
    if (!aux_high()) {
        g_e22_aux_seen_low = 1U;
    }
    (void)wait_aux_high(200U);
    usart2_flush();

    g_e22_stage = 2U;
    uint8_t raw[16];
    for (int i = 0; i < 16; i++) {
        raw[i] = 0U;
    }
    uint32_t n = 0U;
    for (uint32_t attempt = 0U; attempt < 3U && n < 12U; attempt++) {
        usart2_flush();
        usart2_putc(0xC1U);
        usart2_putc(0x00U);
        usart2_putc(0x09U);
        n = usart2_read(raw, 12U, 200U);
        if (n == 0U) {
            delay_ms(20U);
        }
    }
    g_e22_cfglen = n;
    for (uint32_t i = 0U; i < 16U; i++) {
        g_e22_cfgraw[i] = raw[i];
    }
    if (n >= 12U && raw[0] == 0xC1U && raw[1] == 0x00U && raw[2] == 0x09U) {
        for (uint32_t i = 0U; i < 9U; i++) {
            g_e22_cfg[i] = raw[3U + i];
        }
        g_e22_cfg_ok = 1U;
    }

    /* firmware version AT command (config mode) */
    g_e22_stage = 3U;
    usart2_flush();
    const char *cmd = "AT+FWCODE=?";
    for (uint32_t i = 0U; cmd[i] != '\0'; i++) {
        usart2_putc((uint8_t)cmd[i]);
    }
    uint8_t fw[48];
    uint32_t fn = usart2_read(fw, 40U, 300U);
    uint32_t flen = 0U;
    for (uint32_t i = 0U; i < fn && i < 46U; i++) {
        if (fw[i] == '\r' || fw[i] == '\n') {
            break;
        }
        g_e22_fw[flen++] = (char)fw[i];
    }
    g_e22_fw[flen] = '\0';
    g_e22_fwlen = flen;

    /* ---------- back to transmission mode ---------- */
    g_e22_stage = 4U;
    set_mode(0U, 0U);
    delay_ms(30U);
    (void)wait_aux_high(200U);
    g_e22_stage = 5U;

    /* blink PC13 so the MCU is visibly alive */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOCEN;
    GPIOC->MODER = (GPIOC->MODER & ~(3U << (13U * 2U))) | (1U << (13U * 2U));
    uint32_t last = millis();
    uint32_t on = 0U;
    for (;;) {
        uint32_t now = millis();
        if ((uint32_t)(now - last) >= 500U) {
            last = now;
            on = !on;
            GPIOC->BSRR = on ? (1U << 13U) : (1U << (13U + 16U));
            g_e22_ticks++;
        }
    }
}
