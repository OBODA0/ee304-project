#include "stm32f4xx.h"
#include "board.h"
#include "i2c.h"
#include "systick.h"
#include "ms5611.h"

#define MS5611_CMD_RESET      0x1EU
#define MS5611_CMD_CONV_D1    0x48U   /* D1 (pressure), OSR 4096 */
#define MS5611_CMD_CONV_D2    0x58U   /* D2 (temperature), OSR 4096 */
#define MS5611_CMD_ADC_READ   0x00U
#define MS5611_CMD_PROM_READ  0xA0U

#define MS_CHIP_UNKNOWN       0U
#define MS_CHIP_MS5611        1U
#define MS_CHIP_MS5607        2U

static uint16_t prom[7];             /* prom[1..6] = C1..C6 */
static int ready;
static uint32_t chip = MS_CHIP_UNKNOWN;

/* Diagnostic copies for bench readout over SWD */
volatile uint32_t g_ms_d1;
volatile uint32_t g_ms_d2;
volatile uint16_t g_ms_prom[8];
volatile uint32_t g_ms_chip;

static void delay_ms(uint32_t ms)
{
    uint32_t t = millis();

    while ((uint32_t)(millis() - t) < ms) {
    }
}

static void compute(uint32_t d1, uint32_t d2, int32_t *press_pa, int32_t *temp_c_x100)
{
    int64_t dt = (int64_t)d2 - ((int64_t)prom[5] << 8);
    int64_t temp = 2000 + (dt * (int64_t)prom[6]) / 8388608;   /* 2^23 */
    int64_t off, sens, p;

    if (chip == MS_CHIP_MS5607) {
        off = ((int64_t)prom[2] << 17) + ((int64_t)prom[4] * dt) / 64;
        sens = ((int64_t)prom[1] << 16) + ((int64_t)prom[3] * dt) / 128;
    } else {
        off = ((int64_t)prom[2] << 16) + ((int64_t)prom[4] * dt) / 128;
        sens = ((int64_t)prom[1] << 15) + ((int64_t)prom[3] * dt) / 256;
    }
    p = ((int64_t)d1 * sens / 2097152 - off) / 32768;          /* 2^21, 2^15 */

    /* Second-order compensation (TEMP < 20.00 C) */
    if (temp < 2000) {
        int64_t aux = (temp - 2000) * (temp - 2000);
        int64_t t2 = (dt * dt) / 2147483648;                   /* 2^31 */
        int64_t off2, sens2;

        if (chip == MS_CHIP_MS5607) {
            off2 = 61 * aux / 16;
            sens2 = 2 * aux;
            if (temp < -1500) {
                off2 += 15 * (temp + 1500) * (temp + 1500);
                sens2 += 8 * (temp + 1500) * (temp + 1500);
            }
        } else {
            off2 = 5 * aux / 2;
            sens2 = 5 * aux / 4;
            if (temp < -1500) {
                off2 += 7 * (temp + 1500) * (temp + 1500);
                sens2 += 11 * (temp + 1500) * (temp + 1500) / 2;
            }
        }
        temp -= t2;
        off -= off2;
        sens -= sens2;
        p = ((int64_t)d1 * sens / 2097152 - off) / 32768;
    }

    *press_pa = (int32_t)p;          /* 0.01 mbar = 1 Pa */
    *temp_c_x100 = (int32_t)temp;    /* 0.01 C */
}

int ms5611_init(void)
{
    uint8_t cmd = MS5611_CMD_RESET;

    ready = 0;
    chip = MS_CHIP_UNKNOWN;
    if (i2c1_write(MS5611_ADDR, &cmd, 1U) != 0) {
        return -1;
    }
    delay_ms(5U);                    /* reset time 2.8 ms max */

    for (uint8_t i = 0U; i <= 7U; i++) {
        uint8_t pcmd = (uint8_t)(MS5611_CMD_PROM_READ + (uint8_t)(i * 2U));
        uint8_t rx[2];

        if (i2c1_write(MS5611_ADDR, &pcmd, 1U) != 0) {
            return -1;
        }
        if (i2c1_read(MS5611_ADDR, rx, 2U) != 0) {
            return -1;
        }
        g_ms_prom[i] = (uint16_t)(((uint16_t)rx[0] << 8) | rx[1]);
        if (i >= 1U && i <= 6U) {
            prom[i] = g_ms_prom[i];
        }
    }
    for (uint8_t i = 1U; i <= 6U; i++) {
        if (prom[i] == 0U || prom[i] == 0xFFFFU) {
            return -2;               /* PROM not programmed / bad read */
        }
    }
    ready = 1;
    return 0;
}

int ms5611_read(int32_t *press_pa, int32_t *temp_c_x100)
{
    uint8_t cmd;
    uint8_t adc[3];
    uint32_t d1, d2;
    int32_t p, t;

    if (!ready) {
        return -1;
    }

    /* D1: pressure conversion */
    cmd = MS5611_CMD_CONV_D1;
    if (i2c1_write(MS5611_ADDR, &cmd, 1U) != 0) {
        return -1;
    }
    delay_ms(10U);
    cmd = MS5611_CMD_ADC_READ;
    if (i2c1_write(MS5611_ADDR, &cmd, 1U) != 0) {
        return -1;
    }
    if (i2c1_read(MS5611_ADDR, adc, 3U) != 0) {
        return -1;
    }
    d1 = ((uint32_t)adc[0] << 16) | ((uint32_t)adc[1] << 8) | adc[2];

    /* D2: temperature conversion */
    cmd = MS5611_CMD_CONV_D2;
    if (i2c1_write(MS5611_ADDR, &cmd, 1U) != 0) {
        return -1;
    }
    delay_ms(10U);
    cmd = MS5611_CMD_ADC_READ;
    if (i2c1_write(MS5611_ADDR, &cmd, 1U) != 0) {
        return -1;
    }
    if (i2c1_read(MS5611_ADDR, adc, 3U) != 0) {
        return -1;
    }
    d2 = ((uint32_t)adc[0] << 16) | ((uint32_t)adc[1] << 8) | adc[2];
    g_ms_d1 = d1;
    g_ms_d2 = d2;

    /* Auto-detect the chip: with MS5611 math a real MS5611 reads 900-1100 hPa;
     * an MS5607 reads ~half (~400-600 hPa) and needs the MS5607 scaling. */
    if (chip == MS_CHIP_UNKNOWN) {
        chip = MS_CHIP_MS5611;
        compute(d1, d2, &p, &t);
        if (p > 30000 && p < 70000) {
            chip = MS_CHIP_MS5607;
        }
        g_ms_chip = chip;
    }

    compute(d1, d2, &p, &t);
    *press_pa = p;
    *temp_c_x100 = t;
    return 0;
}
