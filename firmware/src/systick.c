#include "stm32f4xx.h"
#include "system_stm32f4xx.h"
#include "systick.h"

volatile uint32_t g_ms = 0U;

void SysTick_Handler(void)
{
    g_ms++;
}

int systick_init(void)
{
    g_ms = 0U;
    return (int)SysTick_Config(SystemCoreClock / 1000U);
}

uint32_t millis(void)
{
    return g_ms;
}
