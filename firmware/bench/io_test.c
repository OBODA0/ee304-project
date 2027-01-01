/* User I/O bench test: status LED (PB0), LED2 (PB1), buzzer (PB7), KEY (PA0),
 * onboard LED (PC13) (#59 bench).
 *
 * 8 s cycle:
 *   0-2 s  LED1 (PB0, TIM3_CH3 PWM) breathes 0..100 %
 *   2-4 s  LED2 (PB1) on solid
 *   4-5 s  buzzer (PB7, TIM4_CH2 PWM 2.7 kHz) beeps
 *   rest   all off
 * KEY (PA0, button to GND, internal pull-up) is debounced and counted.
 * PC13 blinks every 500 ms (MCU alive).
 *
 * Slots: g_io_stage (cycle phase 0..4), g_io_key_presses, g_io_key_down,
 *        g_io_ticks
 * Build: make iobench
 * Flash: st-flash --reset write build/io_test.bin 0x08000000
 */
#include "stm32f4xx.h"
#include "clock.h"
#include "systick.h"

volatile uint32_t g_io_stage;
volatile uint32_t g_io_key_presses;
volatile uint32_t g_io_key_down;
volatile uint32_t g_io_ticks;
volatile uint32_t g_io_key_raw;

int main(void)
{
    (void)clock_init();
    (void)systick_init();

    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIOBEN | RCC_AHB1ENR_GPIOCEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN | RCC_APB1ENR_TIM4EN;

    /* PB0 = TIM3_CH3 (AF2) LED1 PWM: 100 MHz timer clk, PSC 99 -> 1 MHz, ARR 999 */
    GPIOB->MODER = (GPIOB->MODER & ~(3U << (0U * 2U))) | (2U << (0U * 2U));
    GPIOB->AFR[0] = (GPIOB->AFR[0] & ~(0xFU << 0U)) | (2U << 0U);
    TIM3->PSC = 99U;
    TIM3->ARR = 999U;
    TIM3->CCR3 = 0U;
    TIM3->CCMR2 = (TIM3->CCMR2 & ~(TIM_CCMR2_OC3M | TIM_CCMR2_OC3PE))
                | (6U << TIM_CCMR2_OC3M_Pos) | TIM_CCMR2_OC3PE;
    TIM3->CCER |= TIM_CCER_CC3E;
    TIM3->CR1 |= TIM_CR1_ARPE | TIM_CR1_CEN;

    /* PB1 = GPIO output (LED2) */
    GPIOB->MODER = (GPIOB->MODER & ~(3U << (1U * 2U))) | (1U << (1U * 2U));
    GPIOB->OTYPER &= ~(1U << 1U);
    GPIOB->BSRR = (1U << (1U + 16U));   /* low */

    /* PB7 = TIM4_CH2 (AF2) buzzer: TIM4 PWM used as a steady-HIGH driver (CCR=ARR+1) */
    GPIOB->MODER = (GPIOB->MODER & ~(3U << (7U * 2U))) | (2U << (7U * 2U));
    GPIOB->AFR[0] = (GPIOB->AFR[0] & ~(0xFU << (7U * 4U))) | (2U << (7U * 4U));
    TIM4->PSC = 99U;
    TIM4->ARR = 369U;
    TIM4->CCR2 = 0U;
    TIM4->CCMR1 = (TIM4->CCMR1 & ~(TIM_CCMR1_OC2M | TIM_CCMR1_OC2PE))
                | (6U << TIM_CCMR1_OC2M_Pos) | TIM_CCMR1_OC2PE;
    TIM4->CCER |= TIM_CCER_CC2E;
    TIM4->CR1 |= TIM_CR1_ARPE | TIM_CR1_CEN;

    /* PA0 = KEY, input with pull-up (button to GND = pressed = 0) */
    GPIOA->MODER &= ~(3U << (0U * 2U));
    GPIOA->PUPDR = (GPIOA->PUPDR & ~(3U << (0U * 2U))) | (1U << (0U * 2U));

    /* PC13 = onboard LED, push-pull output */
    GPIOC->MODER = (GPIOC->MODER & ~(3U << (13U * 2U))) | (1U << (13U * 2U));
    GPIOC->OTYPER &= ~(1U << 13U);

    uint32_t t0 = millis();
    uint32_t last_blink = t0;
    uint32_t last_deb = t0;
    uint32_t blink_on = 0U;
    uint32_t key_stable = 1U;    /* 1 = released */
    uint32_t key_last = 1U;

    for (;;) {
        uint32_t now = millis();
        uint32_t el = (uint32_t)(now - t0) % 8000U;
        uint32_t stage;
        uint16_t duty = 0U;

        if (el < 2000U) {
            stage = 0U;
            /* triangle breathing */
            uint32_t p = el % 1000U;
            duty = (uint16_t)((p < 500U) ? p * 2U : (1000U - (p - 500U) * 2U));
        } else if (el < 4000U) {
            stage = 1U;
        } else if (el < 5000U) {
            stage = 2U;
        } else {
            stage = 3U;
        }

        TIM3->CCR3 = duty;
        TIM4->CCR2 = (stage == 2U) ? 370U : 0U;   /* steady high: active buzzer module */
        GPIOB->BSRR = (stage == 1U) ? (1U << 1U) : (1U << (1U + 16U));
        g_io_stage = stage;

        if ((uint32_t)(now - last_blink) >= 500U) {
            last_blink = now;
            blink_on = !blink_on;
            GPIOC->BSRR = blink_on ? (1U << 13U) : (1U << (13U + 16U));
            g_io_ticks++;
        }

        /* KEY debounce: sample every 10 ms, accept after 2 equal samples */
        if ((uint32_t)(now - last_deb) >= 10U) {
            last_deb = now;
            uint32_t raw = (GPIOA->IDR & 1U) ? 1U : 0U;
            g_io_key_raw = raw;
            if (raw == key_last) {
                if (raw != key_stable) {
                    key_stable = raw;
                    g_io_key_down = !key_stable;       /* 1 = pressed */
                    if (key_stable == 0U) {
                        g_io_key_presses++;
                    }
                }
            }
            key_last = raw;
        }
    }
}
