#ifndef CLOCK_H
#define CLOCK_H

/* 25 MHz HSE -> PLL -> 100 MHz SYSCLK (APB1 50 MHz, APB2 100 MHz).
 * Returns 0 on success, -1 when HSE or PLL never becomes ready (stays on HSI). */
int clock_init(void);

#endif /* CLOCK_H */
