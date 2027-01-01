/* microSD bench test with bus scan (#59 bench). */
#include "stm32f4xx.h"
#include "board.h"
#include "clock.h"
#include "systick.h"
#include "led.h"

volatile uint32_t g_sd_stage;
volatile uint32_t g_sd_r1_cmd0;
volatile uint32_t g_sd_r1_cmd8;
volatile uint32_t g_sd_cmd8_val;
volatile uint32_t g_sd_acmd41_tries;
volatile uint32_t g_sd_r1_ready;
volatile uint32_t g_sd_ocr;
volatile uint32_t g_sd_ccs;
volatile uint32_t g_sd_type;
volatile uint8_t  g_sd_cid[16];
volatile uint8_t  g_sd_csd[16];
volatile uint32_t g_sd_errors;
volatile uint32_t g_sd_reads;
volatile uint32_t g_sd_init_ok;

/* scan results: index = (bus*2 + mode)
 * 0 SPI2 PB12-15 mode0, 1 SPI2 PB12-15 mode3
 * 2 SPI1 PA4/PA5-7 mode0, 3 SPI1 PA4/PA5-7 mode3
 * 4 SPI1 PA15 CS, mode0, 5 SPI1 PA15 CS mode3 */
volatile uint32_t g_sd_scan[8];
volatile uint32_t g_sd_idle_pb;   /* GPIOB IDR bits 12-15 */
volatile uint32_t g_sd_idle_pa;   /* GPIOA IDR bits 4-7 */

static void delay_ms(uint32_t ms)
{
    uint32_t t = millis();
    while ((uint32_t)(millis() - t) < ms) {
    }
}

static void sd_pins_idle(void)
{
    g_sd_idle_pb = (GPIOB->IDR >> 12) & 0xFU;
    g_sd_idle_pa = (GPIOA->IDR >> 4) & 0xFU;
}

static uint8_t xfer_spi(SPI_TypeDef *spi, uint8_t b)
{
    while ((spi->SR & SPI_SR_TXE) == 0U) {
    }
    *(volatile uint8_t *)&spi->DR = b;
    while ((spi->SR & SPI_SR_RXNE) == 0U) {
    }
    return *(volatile uint8_t *)&spi->DR;
}

/* configure one bus; returns SPI pointer and CS port/pin via globals */
static SPI_TypeDef *g_spi;
static volatile uint32_t *g_cs_bsrr;
static uint32_t g_cs_bit;

static void cs_low(void)  { *g_cs_bsrr = (1U << (g_cs_bit + 16U)); }
static void cs_high(void) { *g_cs_bsrr = (1U << g_cs_bit); }

static void gpio_af(GPIO_TypeDef *port, uint32_t pin, uint32_t af)
{
    uint32_t idx = (pin < 8U) ? 0U : 1U;
    uint32_t sh = (pin - idx * 8U) * 4U;

    port->MODER = (port->MODER & ~(3U << (pin * 2U))) | (2U << (pin * 2U));
    port->OSPEEDR |= (3U << (pin * 2U));
    port->AFR[idx] = (port->AFR[idx] & ~(0xFU << sh)) | (af << sh);
}

static void gpio_out(GPIO_TypeDef *port, uint32_t pin)
{
    port->MODER = (port->MODER & ~(3U << (pin * 2U))) | (1U << (pin * 2U));
    port->OSPEEDR |= (3U << (pin * 2U));
    port->OTYPER &= ~(1U << pin);
}

static void bus_init(uint32_t which, uint32_t mode)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIOBEN;

    if (which == 0U) {
        /* SPI2: CS PB12, SCK PB13, MISO PB14, MOSI PB15 (AF5) */
        RCC->APB1ENR |= RCC_APB1ENR_SPI2EN;
        gpio_out(GPIOB, 12U);
        g_cs_bsrr = &GPIOB->BSRR; g_cs_bit = 12U;
        gpio_af(GPIOB, 13U, 5U);
        gpio_af(GPIOB, 14U, 5U);
        gpio_af(GPIOB, 15U, 5U);
        GPIOB->PUPDR = (GPIOB->PUPDR & ~(3U << (14U * 2U))) | (1U << (14U * 2U));
        g_spi = SPI2;
    } else {
        /* SPI1: CS PA4 (or PA15), SCK PA5, MISO PA6, MOSI PA7 (AF5) */
        RCC->APB2ENR |= RCC_APB2ENR_SPI1EN;
        if (which == 1U) {
            gpio_out(GPIOA, 4U);
            g_cs_bsrr = &GPIOA->BSRR; g_cs_bit = 4U;
        } else {
            gpio_out(GPIOA, 15U);
            g_cs_bsrr = &GPIOA->BSRR; g_cs_bit = 15U;
        }
        gpio_af(GPIOA, 5U, 5U);
        gpio_af(GPIOA, 6U, 5U);
        gpio_af(GPIOA, 7U, 5U);
        GPIOA->PUPDR = (GPIOA->PUPDR & ~(3U << (6U * 2U))) | (1U << (6U * 2U));
        g_spi = SPI1;
    }

    g_spi->CR1 = 0U;
    g_spi->CR2 = 0U;
    g_spi->CR1 = SPI_CR1_MSTR | SPI_CR1_SSM | SPI_CR1_SSI
               | (7U << SPI_CR1_BR_Pos)
               | (mode ? (SPI_CR1_CPOL | SPI_CR1_CPHA) : 0U)
               | SPI_CR1_SPE;
    cs_high();
}

static uint8_t sd_cmd(uint8_t idx, uint32_t arg, uint8_t crc, uint32_t *tries)
{
    uint8_t r;

    cs_low();
    xfer_spi(g_spi, (uint8_t)(0x40U | idx));
    xfer_spi(g_spi, (uint8_t)(arg >> 24));
    xfer_spi(g_spi, (uint8_t)(arg >> 16));
    xfer_spi(g_spi, (uint8_t)(arg >> 8));
    xfer_spi(g_spi, (uint8_t)arg);
    xfer_spi(g_spi, crc);

    for (uint32_t i = 0U; i < 255U; i++) {
        r = xfer_spi(g_spi, 0xFFU);
        if ((r & 0x80U) == 0U) {
            if (tries) {
                *tries = i + 1U;
            }
            return r;
        }
    }
    if (tries) {
        *tries = 255U;
    }
    return 0xFFU;
}

static uint32_t probe_bus(uint32_t which, uint32_t mode)
{
    uint32_t tries = 0U;
    uint8_t r1;

    bus_init(which, mode);
    delay_ms(10U);
    cs_high();
    for (uint32_t i = 0U; i < 12U; i++) {
        xfer_spi(g_spi, 0xFFU);
    }
    r1 = sd_cmd(0U, 0U, 0x95U, &tries);
    cs_high();
    xfer_spi(g_spi, 0xFFU);
    return (uint32_t)r1 | (tries << 8);
}

static uint8_t sd_init(void)
{
    uint8_t r1;
    uint8_t r7[4];
    uint32_t ocr;

    g_sd_stage = 1U;
    bus_init(0U, 0U);
    delay_ms(20U);

    cs_high();
    for (uint32_t i = 0U; i < 10U; i++) {
        xfer_spi(g_spi, 0xFFU);
    }

    g_sd_stage = 2U;
    r1 = sd_cmd(0U, 0U, 0x95U, 0U);
    g_sd_r1_cmd0 = r1;
    cs_high();
    xfer_spi(g_spi, 0xFFU);
    if (r1 != 0x01U) {
        g_sd_errors++;
        return 1U;
    }

    g_sd_stage = 3U;
    r1 = sd_cmd(8U, 0x000001AAU, 0x87U, 0U);
    g_sd_r1_cmd8 = r1;
    r7[0] = xfer_spi(g_spi, 0xFFU);
    r7[1] = xfer_spi(g_spi, 0xFFU);
    r7[2] = xfer_spi(g_spi, 0xFFU);
    r7[3] = xfer_spi(g_spi, 0xFFU);
    cs_high();
    xfer_spi(g_spi, 0xFFU);
    g_sd_cmd8_val = ((uint32_t)r7[0] << 24) | ((uint32_t)r7[1] << 16)
                  | ((uint32_t)r7[2] << 8) | r7[3];

    g_sd_stage = 4U;
    for (uint32_t i = 0U; i < 1000U; i++) {
        g_sd_acmd41_tries = i + 1U;
        r1 = sd_cmd(55U, 0U, 0x01U, 0U);
        cs_high(); xfer_spi(g_spi, 0xFFU);
        if (r1 > 0x01U) { g_sd_errors++; break; }
        r1 = sd_cmd(41U, 0x40000000U, 0x01U, 0U);
        cs_high(); xfer_spi(g_spi, 0xFFU);
        if (r1 == 0x00U) break;
        delay_ms(10U);
    }
    g_sd_r1_ready = r1;
    if (r1 != 0x00U) { g_sd_errors++; return 2U; }

    g_sd_stage = 5U;
    r1 = sd_cmd(58U, 0U, 0x01U, 0U);
    if (r1 != 0x00U) { g_sd_errors++; return 3U; }
    ocr = 0U;
    for (int i = 0; i < 4; i++) ocr = (ocr << 8) | xfer_spi(g_spi, 0xFFU);
    cs_high(); xfer_spi(g_spi, 0xFFU);
    g_sd_ocr = ocr;
    g_sd_ccs = (ocr & 0x40000000U) ? 1U : 0U;
    g_sd_type = g_sd_ccs ? 2U : 1U;

    g_sd_stage = 6U;
    r1 = sd_cmd(10U, 0U, 0x01U, 0U);
    if (r1 != 0x00U) { g_sd_errors++; return 4U; }
    for (int i = 0; i < 16; i++) g_sd_cid[i] = xfer_spi(g_spi, 0xFFU);
    cs_high(); xfer_spi(g_spi, 0xFFU);

    g_sd_stage = 7U;
    r1 = sd_cmd(9U, 0U, 0x01U, 0U);
    if (r1 != 0x00U) { g_sd_errors++; return 5U; }
    for (int i = 0; i < 16; i++) g_sd_csd[i] = xfer_spi(g_spi, 0xFFU);
    cs_high(); xfer_spi(g_spi, 0xFFU);

    g_sd_stage = 8U;
    g_sd_init_ok = 1U;
    return 0U;
}

int main(void)
{
    (void)clock_init();
    (void)systick_init();
    led_init();
    led_set(500U);

    /* scan all candidate buses */
    g_sd_scan[0] = probe_bus(0U, 0U);   /* SPI2 PB12-15 mode0 */
    g_sd_scan[1] = probe_bus(0U, 1U);   /* SPI2 mode3 */
    g_sd_scan[2] = probe_bus(1U, 0U);   /* SPI1 CS PA4 mode0 */
    g_sd_scan[3] = probe_bus(1U, 1U);
    g_sd_scan[4] = probe_bus(2U, 0U);   /* SPI1 CS PA15 mode0 */
    g_sd_scan[5] = probe_bus(2U, 1U);

    /* release SPI pins back to analog/input for idle reading */
    GPIOA->MODER |= 0xFFFFU << 0;   /* keep simple: leave as is */
    sd_pins_idle();

    g_sd_init_ok = 0U;
    (void)sd_init();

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
                if (duty >= 1000U) { duty = 1000U; dir = -1; }
            } else if (duty >= 10U) {
                duty = (uint16_t)(duty - 10U);
            } else { duty = 0U; dir = 1; }
            led_set(duty);
        }
        if ((uint32_t)(now - last_beat) >= 1000U) {
            last_beat = now;
            g_sd_reads++;
        }
    }
}
