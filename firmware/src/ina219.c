#include "stm32f4xx.h"
#include "board.h"
#include "i2c.h"
#include "ina219.h"

#define INA219_REG_CONFIG   0x00U
#define INA219_REG_BUS      0x02U
#define INA219_REG_CURRENT  0x04U
#define INA219_REG_CAL      0x05U

/* 32 V FSR, gain /8 (+/-320 mV), 12-bit shunt + bus, continuous */
#define INA219_CONFIG_VALUE 0x399FU
/* 0.1 ohm shunt -> 1 mA current LSB: Cal = 0.04096 / (1 mA * 0.1 ohm) = 409 */
#define INA219_CAL_VALUE    409U

static int write_reg(uint8_t reg, uint16_t val)
{
    uint8_t b[3];

    b[0] = reg;
    b[1] = (uint8_t)(val >> 8);
    b[2] = (uint8_t)(val & 0xFFU);
    return i2c1_write(INA219_ADDR, b, 3U);
}

static int read_reg(uint8_t reg, uint16_t *val)
{
    uint8_t b[2];

    if (i2c1_write(INA219_ADDR, &reg, 1U) != 0) {
        return -1;
    }
    if (i2c1_read(INA219_ADDR, b, 2U) != 0) {
        return -1;
    }
    *val = (uint16_t)(((uint16_t)b[0] << 8) | b[1]);
    return 0;
}

int ina219_init(void)
{
    if (write_reg(INA219_REG_CONFIG, INA219_CONFIG_VALUE) != 0) {
        return -1;
    }
    if (write_reg(INA219_REG_CAL, INA219_CAL_VALUE) != 0) {
        return -2;
    }
    return 0;
}

int ina219_read(int32_t *bus_mv, int32_t *current_ma)
{
    uint16_t v;
    uint16_t c;

    if (read_reg(INA219_REG_BUS, &v) != 0) {
        return -1;
    }
    if (read_reg(INA219_REG_CURRENT, &c) != 0) {
        return -2;
    }
    *bus_mv = (int32_t)(((uint32_t)v >> 3) * 4U);   /* LSB 4 mV */
    *current_ma = (int32_t)(int16_t)c;              /* 1 mA LSB, signed */
    return 0;
}
