#ifndef SYSTICK_H
#define SYSTICK_H

#include <stdint.h>

/* 1 ms SysTick interrupt; millis() returns the tick counter (wraps at 2^32). */
int systick_init(void);
uint32_t millis(void);

#endif /* SYSTICK_H */
