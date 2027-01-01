#include "stm32f4xx.h"
#include "board.h"
#include "i2c.h"

#define I2C_TIMEOUT 200000U

static int wait_flag(uint32_t mask)
{
    uint32_t timeout = I2C_TIMEOUT;

    while ((I2C1->SR1 & mask) == 0U) {
        if (--timeout == 0U) {
            return -1;
        }
    }
    return 0;
}

static void wait_bus_free(void)
{
    uint32_t timeout = I2C_TIMEOUT;

    while ((I2C1->SR2 & I2C_SR2_BUSY) != 0U) {
        if (--timeout == 0U) {
            break;
        }
    }
}

static void i2c1_pins_af(void)
{
    GPIOB->MODER = (GPIOB->MODER
                    & ~((3U << (I2C1_SCL_PIN * 2)) | (3U << (I2C1_SDA_PIN * 2))))
                 | (2U << (I2C1_SCL_PIN * 2)) | (2U << (I2C1_SDA_PIN * 2));
    GPIOB->OTYPER |= (1U << I2C1_SCL_PIN) | (1U << I2C1_SDA_PIN);
    GPIOB->OSPEEDR |= (3U << (I2C1_SCL_PIN * 2)) | (3U << (I2C1_SDA_PIN * 2));
    GPIOB->PUPDR = (GPIOB->PUPDR
                    & ~((3U << (I2C1_SCL_PIN * 2)) | (3U << (I2C1_SDA_PIN * 2))))
                 | (1U << (I2C1_SCL_PIN * 2)) | (1U << (I2C1_SDA_PIN * 2));
    GPIOB->AFR[1] = (GPIOB->AFR[1]
                     & ~((0xFU << ((I2C1_SCL_PIN - 8U) * 4U)) | (0xFU << ((I2C1_SDA_PIN - 8U) * 4U))))
                  | (4U << ((I2C1_SCL_PIN - 8U) * 4U)) | (4U << ((I2C1_SDA_PIN - 8U) * 4U));
}

void i2c1_init(void)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;
    RCC->APB1ENR |= RCC_APB1ENR_I2C1EN;
    i2c1_pins_af();

    I2C1->CR1 = I2C_CR1_SWRST;
    I2C1->CR1 = 0U;
    I2C1->CR2 = APB1_HZ / 1000000U;            /* 50 MHz */
    I2C1->CCR = APB1_HZ / (2U * 100000U);      /* 100 kHz standard mode */
    I2C1->TRISE = (APB1_HZ / 1000000U) + 1U;   /* 51 */
    I2C1->CR1 = I2C_CR1_PE;
}

int i2c1_probe(uint8_t addr)
{
    uint32_t timeout = I2C_TIMEOUT;

    while ((I2C1->SR2 & I2C_SR2_BUSY) != 0U) {
        if (--timeout == 0U) {
            return -1;
        }
    }

    I2C1->CR1 |= I2C_CR1_START;
    if (wait_flag(I2C_SR1_SB) != 0) {
        I2C1->CR1 |= I2C_CR1_STOP;
        return -1;
    }
    (void)I2C1->SR1;                                /* clear SB: read SR1, then write DR */
    I2C1->DR = (uint32_t)((uint32_t)addr << 1);     /* write direction */

    timeout = I2C_TIMEOUT;
    for (;;) {
        uint32_t sr1 = I2C1->SR1;

        if ((sr1 & I2C_SR1_ADDR) != 0U) {
            (void)I2C1->SR2;                        /* clear ADDR */
            I2C1->CR1 |= I2C_CR1_STOP;
            wait_bus_free();
            return 1;
        }
        if ((sr1 & I2C_SR1_AF) != 0U) {
            I2C1->SR1 &= ~I2C_SR1_AF;               /* clear NACK */
            I2C1->CR1 |= I2C_CR1_STOP;
            wait_bus_free();
            return 0;
        }
        if (--timeout == 0U) {
            I2C1->CR1 |= I2C_CR1_STOP;
            return -1;
        }
    }
}

void i2c1_recover(void)
{
    /* Clock SCL 9 times with SDA released, then re-init the peripheral. */
    I2C1->CR1 &= ~I2C_CR1_PE;
    GPIOB->MODER = (GPIOB->MODER
                    & ~((3U << (I2C1_SCL_PIN * 2)) | (3U << (I2C1_SDA_PIN * 2))))
                 | (1U << (I2C1_SCL_PIN * 2)) | (1U << (I2C1_SDA_PIN * 2));
    GPIOB->OTYPER |= (1U << I2C1_SCL_PIN) | (1U << I2C1_SDA_PIN);
    GPIOB->BSRR = (1U << I2C1_SDA_PIN);             /* release SDA */
    for (int i = 0; i < 9; i++) {
        GPIOB->BSRR = (1U << (I2C1_SCL_PIN + 16U)); /* SCL low */
        for (volatile int d = 0; d < 200; d++) {
        }
        GPIOB->BSRR = (1U << I2C1_SCL_PIN);         /* SCL high */
        for (volatile int d = 0; d < 200; d++) {
        }
    }
    i2c1_init();
}
