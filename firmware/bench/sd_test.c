/* microSD bench test on SPI2 (PB12 CS, PB13 SCK, PB14 MISO, PB15 MOSI) (#59 bench).
 *
 * Runs the SD card identification sequence and stores the answers in RAM slots
 * that are read over SWD (bench/read_sd.py):
 *   g_sd_stage, g_sd_r1_cmd0, g_sd_r1_cmd8, g_sd_cmd8_val, g_sd_acmd41_tries,
 *   g_sd_r1_ready, g_sd_ocr, g_sd_ccs, g_sd_type, g_sd_cid[16], g_sd_csd[16],
 *   g_sd_errors, g_sd_reads (re-read every second)
 *
 * The card is powered from the module's 5 V pin (module must level-shift);
 * the SPI lines are 3.3 V from the MCU.
 *
 * Build:  make sdbench
 * Flash:  st-flash --reset write build/sd_test.bin 0x08000000
 */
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

/* CS = PB12, SCK = PB13, MISO = PB14, MOSI = PB15 (SPI2, AF5) */
#define SD_CS_LOW()   (GPIOB->BSRR = (1U << (12U + 16U)))
#define SD_CS_HIGH()  (GPIOB->BSRR = (1U << 12U))

static void delay_ms(uint32_t ms)
{
    uint32_t t = millis();

    while ((uint32_t)(millis() - t) < ms) {
    }
}

static uint8_t spi_xfer(uint8_t b)
{
    while ((SPI2->SR & SPI_SR_TXE) == 0U) {
    }
    *(volatile uint8_t *)&SPI2->DR = b;
    while ((SPI2->SR & SPI_SR_RXNE) == 0U) {
    }
    return *(volatile uint8_t *)&SPI2->DR;
}

static void spi2_init(uint32_t br)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;
    RCC->APB1ENR |= RCC_APB1ENR_SPI2EN;

    /* PB12 CS: output push-pull, idle high */
    GPIOB->MODER = (GPIOB->MODER & ~(3U << (12U * 2U))) | (1U << (12U * 2U));
    GPIOB->OTYPER &= ~(1U << 12U);
    GPIOB->OSPEEDR |= (3U << (12U * 2U));
    SD_CS_HIGH();

    /* PB13 SCK, PB14 MISO, PB15 MOSI: AF5, high speed, pull-up on MISO */
    for (uint32_t p = 13U; p <= 15U; p++) {
        GPIOB->MODER = (GPIOB->MODER & ~(3U << (p * 2U))) | (2U << (p * 2U));
        GPIOB->OSPEEDR |= (3U << (p * 2U));
        GPIOB->AFR[1] = (GPIOB->AFR[1] & ~(0xFU << ((p - 8U) * 4U))) | (5U << ((p - 8U) * 4U));
    }
    GPIOB->PUPDR = (GPIOB->PUPDR & ~(3U << (14U * 2U))) | (1U << (14U * 2U));

    SPI2->CR1 = 0U;
    SPI2->CR2 = 0U;
    SPI2->CR1 = SPI_CR1_MSTR | SPI_CR1_SSM | SPI_CR1_SSI
              | ((br & 7U) << SPI_CR1_BR_Pos) | SPI_CR1_SPE;
}

/* Send one command, wait for R1. Returns R1 (0xFF = no answer). */
static uint8_t sd_cmd(uint8_t idx, uint32_t arg, uint8_t crc)
{
    uint8_t r;

    SD_CS_LOW();
    spi_xfer((uint8_t)(0x40U | idx));
    spi_xfer((uint8_t)(arg >> 24));
    spi_xfer((uint8_t)(arg >> 16));
    spi_xfer((uint8_t)(arg >> 8));
    spi_xfer((uint8_t)arg);
    spi_xfer(crc);

    for (uint32_t i = 0U; i < 16U; i++) {
        r = spi_xfer(0xFFU);
        if ((r & 0x80U) == 0U) {
            return r;
        }
    }
    return 0xFFU;
}

static uint8_t sd_init(void)
{
    uint8_t r1;
    uint8_t r7[4];
    uint32_t ocr;

    g_sd_stage = 1U;
    spi2_init(7U);                 /* 50 MHz / 128 = 390 kHz for init */

    /* >= 74 clocks with CS high, MOSI high */
    SD_CS_HIGH();
    for (uint32_t i = 0U; i < 10U; i++) {
        spi_xfer(0xFFU);
    }

    g_sd_stage = 2U;
    r1 = sd_cmd(0U, 0U, 0x95U);    /* GO_IDLE_STATE */
    g_sd_r1_cmd0 = r1;
    SD_CS_HIGH();
    spi_xfer(0xFFU);
    if (r1 != 0x01U) {
        g_sd_errors++;
        return 1U;
    }

    g_sd_stage = 3U;
    r1 = sd_cmd(8U, 0x000001AAU, 0x87U);   /* SEND_IF_COND */
    g_sd_r1_cmd8 = r1;
    r7[0] = spi_xfer(0xFFU);
    r7[1] = spi_xfer(0xFFU);
    r7[2] = spi_xfer(0xFFU);
    r7[3] = spi_xfer(0xFFU);
    SD_CS_HIGH();
    spi_xfer(0xFFU);
    g_sd_cmd8_val = ((uint32_t)r7[0] << 24) | ((uint32_t)r7[1] << 16)
                  | ((uint32_t)r7[2] << 8) | r7[3];

    g_sd_stage = 4U;
    /* ACMD41 until the card leaves idle */
    for (uint32_t i = 0U; i < 1000U; i++) {
        g_sd_acmd41_tries = i + 1U;
        r1 = sd_cmd(55U, 0U, 0x01U);            /* CMD55 */
        SD_CS_HIGH();
        spi_xfer(0xFFU);
        if (r1 > 0x01U) {
            g_sd_errors++;
            break;
        }
        r1 = sd_cmd(41U, 0x40000000U, 0x01U);   /* ACMD41 with HCS */
        SD_CS_HIGH();
        spi_xfer(0xFFU);
        if (r1 == 0x00U) {
            break;
        }
        delay_ms(10U);
    }
    g_sd_r1_ready = r1;
    if (r1 != 0x00U) {
        g_sd_errors++;
        return 2U;
    }

    g_sd_stage = 5U;
    r1 = sd_cmd(58U, 0U, 0x01U);      /* READ_OCR */
    if (r1 != 0x00U) {
        g_sd_errors++;
        return 3U;
    }
    ocr = 0U;
    for (int i = 0; i < 4; i++) {
        ocr = (ocr << 8) | spi_xfer(0xFFU);
    }
    SD_CS_HIGH();
    spi_xfer(0xFFU);
    g_sd_ocr = ocr;
    g_sd_ccs = (ocr & 0x40000000U) ? 1U : 0U;
    g_sd_type = g_sd_ccs ? 2U : 1U;

    g_sd_stage = 6U;
    r1 = sd_cmd(10U, 0U, 0x01U);      /* SEND_CID */
    if (r1 != 0x00U) {
        g_sd_errors++;
        return 4U;
    }
    for (int i = 0; i < 16; i++) {
        g_sd_cid[i] = spi_xfer(0xFFU);
    }
    SD_CS_HIGH();
    spi_xfer(0xFFU);

    g_sd_stage = 7U;
    r1 = sd_cmd(9U, 0U, 0x01U);       /* SEND_CSD */
    if (r1 != 0x00U) {
        g_sd_errors++;
        return 5U;
    }
    for (int i = 0; i < 16; i++) {
        g_sd_csd[i] = spi_xfer(0xFFU);
    }
    SD_CS_HIGH();
    spi_xfer(0xFFU);

    g_sd_stage = 8U;
    spi2_init(2U);                    /* 50 MHz / 4 = 12.5 MHz for data */
    g_sd_init_ok = 1U;
    return 0U;
}

int main(void)
{
    (void)clock_init();
    (void)systick_init();
    led_init();
    led_set(500U);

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
            g_sd_reads++;
        }
    }
}
