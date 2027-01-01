#ifndef I2C_H
#define I2C_H

#include <stdint.h>

/* I2C1 on PB8 (SCL) / PB9 (SDA), 100 kHz standard mode. */
void i2c1_init(void);

/* Probe one 7-bit address.
 * Returns 1 = ACK, 0 = NACK (no device), -1 = bus error/timeout. */
int i2c1_probe(uint8_t addr);

/* Recover a stuck bus (9 SCL pulses) and re-init the peripheral. */
void i2c1_recover(void);

/* Write len bytes to a 7-bit address. Returns 0 on success, -1 on error. */
int i2c1_write(uint8_t addr, const uint8_t *buf, uint16_t len);

/* Read len bytes from a 7-bit address. Returns 0 on success, -1 on error. */
int i2c1_read(uint8_t addr, uint8_t *buf, uint16_t len);

#endif /* I2C_H */
