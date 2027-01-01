/* Simple bench test for the STM32F411 BlackPill (#59 bench).
 *
 *  - Onboard LED (PC13) toggles every 500 ms -> the MCU is running.
 *  - PA5 (free pin on the 2x20 header, nothing attached) repeats a
 *    6 s cycle for a multimeter check:
 *      0-2 s  low   -> 0.00 V
 *      2-4 s  high  -> 3.30 V
 *      4-6 s  PWM   -> 1 kHz, 50 % duty (TIM2_CH1) -> ~1.65 V DC average
 *
 * Runs on the reset-default 16 MHz HSI clock: no drivers, no wiring needed.
 * Build:  make bench
 * Flash:  st-flash --reset write build/led_test.bin 0x08000000
 */
#include "stm32f4xx.h"

static void systick_init_1ms(void)
{
    SysTick->LOAD = (16000000U / 1000U) - 1U;
    SysTick->VAL = 0U;
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | SysTick_CTRL_ENABLE_Msk;
}

static void delay_ms(uint32_t ms)
{
    for (uint32_t i = 0U; i < ms; i++) {
        while ((SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk) == 0U) {
        }
    }
}

int main(void)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOCEN | RCC_AHB1ENR_GPIOAEN;

    /* PC13: onboard user LED, push-pull output */
    GPIOC->MODER = (GPIOC->MODER & ~(3U << (13U * 2U))) | (1U << (13U * 2U));
    GPIOC->OTYPER &= ~(1U << 13U);

    /* PA5 starts as a plain GPIO output, low */
    GPIOA->MODER = (GPIOA->MODER & ~(3U << (5U * 2U))) | (1U << (5U * 2U));
    GPIOA->ODR &= ~(1U << 5U);

    /* TIM2_CH1 on PA5 (AF1): 16 MHz / 16 = 1 MHz tick, ARR 999 -> 1 kHz PWM */
    RCC->APB1ENR |= RCC_APB1ENR_TIM2EN;
    TIM2->PSC = 16U - 1U;
    TIM2->ARR = 1000U - 1U;
    TIM2->CCR1 = 500U;
    TIM2->CCMR1 = (TIM2->CCMR1 & ~(TIM_CCMR1_OC1M | TIM_CCMR1_OC1PE))
                | (6U << TIM_CCMR1_OC1M_Pos) | TIM_CCMR1_OC1PE;
    TIM2->CCER |= TIM_CCER_CC1E;

    systick_init_1ms();

    int led_on = 0;
    uint32_t phase = 0U;
    uint32_t now = 0U;
    uint32_t last_blink = 0U;
    uint32_t last_phase = 0U;

    for (;;) {
        delay_ms(1U);
        now++;

        if ((now - last_blink) >= 500U) {
            last_blink = now;
            led_on = !led_on;
            if (led_on) {
                GPIOC->BSRR = (1U << (13U + 16U));   /* PC13 low = LED on */
            } else {
                GPIOC->BSRR = (1U << 13U);
            }
        }

        if ((now - last_phase) >= 2000U) {
            last_phase = now;
            phase = (phase + 1U) % 3U;

            if (phase == 0U) {
                TIM2->CR1 &= ~TIM_CR1_CEN;
                GPIOA->MODER = (GPIOA->MODER & ~(3U << (5U * 2U))) | (1U << (5U * 2U));
                GPIOA->ODR &= ~(1U << 5U);           /* 0 V */
            } else if (phase == 1U) {
                TIM2->CR1 &= ~TIM_CR1_CEN;
                GPIOA->MODER = (GPIOA->MODER & ~(3U << (5U * 2U))) | (1U << (5U * 2U));
                GPIOA->ODR |= (1U << 5U);            /* 3.3 V */
            } else {
                GPIOA->AFR[0] = (GPIOA->AFR[0] & ~(0xFU << (5U * 4U))) | (1U << (5U * 4U));
                GPIOA->MODER = (GPIOA->MODER & ~(3U << (5U * 2U))) | (2U << (5U * 2U));
                TIM2->CR1 |= TIM_CR1_CEN;            /* 50 % PWM */
            }
        }
    }
}
