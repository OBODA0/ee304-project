#ifndef LED_H
#define LED_H

#include <stdint.h>

/* Status LED on PB0, TIM3_CH3 PWM. duty: 0..1000 (0 = off, 1000 = full). */
void led_init(void);
void led_set(uint16_t duty);

#endif /* LED_H */
