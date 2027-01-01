#ifndef INA219_H
#define INA219_H

#include <stdint.h>

/* INA219 current/voltage monitor on I2C1 (address 0x40, A0 = A1 = GND).
 * 0.1 ohm shunt on the breakout, 1 mA current LSB. */
int ina219_init(void);

/* Read bus voltage (mV) and current (mA, signed). Returns 0 on success. */
int ina219_read(int32_t *bus_mv, int32_t *current_ma);

#endif /* INA219_H */
