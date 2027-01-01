#include "stm32f4xx.h"
#include "board.h"
#include "led.h"

void led_init(void)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;

    /* PB0 = TIM3_CH3 (AF2) */
    GPIOB->MODER = (GPIOB->MODER & ~(3U << (LED_PIN * 2))) | (2U << (LED_PIN * 2));
    GPIOB->OSPEEDR |= (3U << (LED_PIN * 2));
    GPIOB->AFR[0] = (GPIOB->AFR[0] & ~(0xFU << (LED_PIN * 4U))) | (2U << (LED_PIN * 4U));

    /* TIM3 sits on APB1: timer clock = 2 x 50 MHz = 100 MHz.
     * PSC = 99 -> 1 MHz tick, ARR = 999 -> 1 kHz PWM. */
    TIM3->PSC = 100U - 1U;
    TIM3->ARR = 1000U - 1U;
    TIM3->CCR3 = 0U;
    TIM3->CCMR2 = (TIM3->CCMR2 & ~(TIM_CCMR2_OC3M | TIM_CCMR2_OC3PE))
                | (6U << TIM_CCMR2_OC3M_Pos) | TIM_CCMR2_OC3PE;   /* PWM mode 1 */
    TIM3->CCER |= TIM_CCER_CC3E;
    TIM3->CR1 |= TIM_CR1_ARPE | TIM_CR1_CEN;
}

void led_set(uint16_t duty)
{
    if (duty > 1000U) {
        duty = 1000U;
    }
    TIM3->CCR3 = (uint32_t)duty;
}
