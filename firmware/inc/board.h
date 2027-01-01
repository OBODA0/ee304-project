#ifndef BOARD_H
#define BOARD_H

#include "stm32f4xx.h"

/* EE304 payload pin map — hardware/wiring.md (#48 pin map, #64 wiring table) */

/* Status LED: PB0, TIM3_CH3 PWM (AF2), 330 ohm to LED to GND */
#define LED_PORT          GPIOB
#define LED_PIN           0U

/* I2C1: PB8 = SCL, PB9 = SDA (AF4), module pull-ups, no extra resistors */
#define I2C1_SCL_PIN      8U
#define I2C1_SDA_PIN      9U

/* USART1 (GPS port, used as the bring-up console on PA9): PA9 = TX, PA10 = RX (AF7) */
#define USART1_TX_PIN     9U
#define USART1_RX_PIN     10U

/* I2C1 device addresses (hardware/wiring.md) */
#define BMI088_ACCEL_ADDR 0x19U   /* SDO high; 0x18 if SDO is low */
#define BMI088_GYRO_ADDR  0x69U   /* SDO high; 0x68 if SDO is low */
#define MS5611_ADDR       0x77U   /* PS = 3V3, CSB = GND */
#define INA219_ADDR       0x40U   /* A0 = A1 = GND; 0x41 if A0 = 3V3 */

/* Clocks (clock.c): 25 MHz HSE -> PLL -> SYSCLK 100 MHz */
#define SYSCLK_HZ         100000000U
#define APB1_HZ           50000000U   /* PPRE1 = /2 */
#define APB2_HZ           100000000U  /* PPRE2 = /1 */

#endif /* BOARD_H */
