#ifndef MS5611_H
#define MS5611_H

#include <stdint.h>

/* MS5611 / GY-63 barometer on I2C1 (address 0x77, PS = 3V3, CSB = GND).
 * Init reads the PROM calibration (needs systick_init() already running). */
int ms5611_init(void);

/* One measurement: D1 (pressure) then D2 (temperature), OSR 4096.
 * press_pa = pressure in Pa, temp_c_x100 = temperature in 0.01 °C.
 * Returns 0 on success, -1 on I2C error. */
int ms5611_read(int32_t *press_pa, int32_t *temp_c_x100);

#endif /* MS5611_H */
